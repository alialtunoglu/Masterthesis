"""KTÜ/WSL launcher: 14 dry-run checks gate the approved 42 real experiments."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

PLAN_ID = 'kd42v1'
SEEDS = (42, 123, 2026)
SHUFFLE, MICRO, MOBILE = 'shufflenet_v2_x0_5', 'micronet_m0', 'mobilenet_v3_small'
RES, REG, DENSE = 'resnet50', 'regnet_y_8gf', 'densenet201'
COMMON = dict(image_size=224, batch_size=32, epochs=30, learning_rate=0.0003,
              weight_decay=0.0001, optimizer='adamw', optimizer_params={}, scheduler='cosine',
              scheduler_params={}, early_stopping_patience=7, monitor_metric='val_macro_f1',
              num_workers=0, device='cuda', dry_run=False, max_train_batches=None,
              max_val_batches=None, max_test_batches=None)


def build_plan(sources, layers):
    base = sources['baseline']
    ref = base.get('dataset_ref')
    if not ref or base.get('dataset_name') != 'plantpathology2021_clean':
        raise ValueError('Baseline dataset_ref eksik veya yanlış.')
    for name in (RES, REG, DENSE):
        exp = sources[name]['experiment']
        if exp.get('dataset_ref') != ref or exp.get('teacher_model_name') != name:
            raise ValueError('Kaynak teacher/dataset kimlikleri farklı: ' + name)
    specs = [(SHUFFLE, 'multi_rr', 'feature_based', (RES, REG)),
             (SHUFFLE, 'multi_rd', 'feature_based', (RES, DENSE)),
             (SHUFFLE, 'multi_gd', 'feature_based', (REG, DENSE)),
             (SHUFFLE, 'multi_rgd', 'feature_based', (RES, REG, DENSE)),
             (SHUFFLE, 'res_logit', 'logit_based', (RES,)),
             (SHUFFLE, 'res_relation', 'relation_based', (RES,))]
    for student in (MICRO, MOBILE):
        specs += [(student, 'baseline', None, ()),
                  (student, 'res_feature', 'feature_based', (RES,)),
                  (student, 'reg_feature', 'feature_based', (REG,)),
                  (student, 'multi_rr', 'feature_based', (RES, REG))]
    result = []
    aliases = {SHUFFLE:'shuffle', MICRO:'micro', MOBILE:'mobile'}
    for student, label, kind, names in specs:
        names = sorted(names)
        for seed in SEEDS:
            train = {**copy.deepcopy(COMMON), 'experiment_name':'MasterThesis-KD42-Controlled',
                     'tracking_uri':'sqlite:///mlflow.db'}
            exp = dict(stage='baseline' if not names else 'knowledge_distillation',
                       dataset_name='plantpathology2021_clean', dataset_ref=copy.deepcopy(ref), seed=seed)
            recovery = dict(enabled=True, resume_from=None, backup_dir=None)
            if not names:
                cfg = {**train, **exp, 'model_name':student, 'pretrained':True,
                       'use_augmentation':True, 'model_role':'student', 'architecture_family':'cnn',
                       'training_method':'baseline', 'recovery':recovery}
            else:
                train.update(student_pretrained=True, data_augmentation=True)
                inputs = [copy.deepcopy(entry) for name in names
                          for entry in sources[name].get('teacher_inputs', [])
                          if entry.get('model_name') == name]
                if len(names) == 1:
                    source = sources[names[0]]; old = source['experiment']
                    exp.update(student_model_name=student, teacher_model_name=names[0], kd_type=kind,
                               **{key:old[key] for key in ('teacher_run_id','teacher_checkpoint_path','teacher_checkpoint_sha256')})
                    kd = copy.deepcopy(source['distillation'])
                    kd.update(temperature=4, alpha=0.5, hard_label_loss_weight=1.0,
                              feature_loss='mse', feature_loss_weight=1.0, include_logit_distillation=False,
                              relation_type='distance_and_angle', distance_loss_weight=1.0,
                              angle_loss_weight=2.0, feature_normalization=True, pair_sampling='all',
                              student_layer=layers[student] if kind!='logit_based' else None,
                              teacher_layer=layers[names[0]] if kind!='logit_based' else None)
                    cfg = dict(experiment=exp, training=train, distillation=kd, recovery=recovery,
                               teacher_inputs=inputs)
                else:
                    exp.update(stage='multi_teacher_knowledge_distillation', kd_type='feature_based')
                    teachers = []
                    for name in names:
                        old = sources[name]['experiment']
                        teachers.append(dict(model_name=name, feature_layer=layers[name],
                            run_id=old['teacher_run_id'], checkpoint_path=old['teacher_checkpoint_path'],
                            checkpoint_sha256=old['teacher_checkpoint_sha256'], resolved_weight=1/len(names)))
                    cfg = dict(experiment=exp, student=dict(model_name=student, feature_layer=layers[student]),
                               teachers=teachers, training=train, recovery=recovery, teacher_inputs=inputs,
                               distillation=dict(aggregation='uniform', hard_label_loss_weight=1.0,
                                                 feature_loss='mse', feature_loss_weight=1.0))
                if inputs and len(inputs) != len(names):
                    raise ValueError('Teacher metadata eksik; kısmi teacher_inputs kullanılamaz.')
            result.append(dict(job_id=f'{PLAN_ID}_{aliases[student]}_{label}_s{seed}',
                               case=f'{aliases[student]}_{label}', config=cfg, seed=seed,
                               student=student, teachers=names, kd_type=kind, stage=exp['stage']))
    return result


def representatives(plan):
    checks = []
    for item in plan:
        if item['seed'] != 42:
            continue
        check = copy.deepcopy(item)
        check['job_id'] = f"{PLAN_ID}_check_{item['case']}"
        check['config'].get('training',check['config'])['dry_run'] = True
        checks.append(check)
    return checks


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')
    temporary.replace(path)


def enqueue_items(root, runner, items):
    # Validate every existing snapshot before creating any new jobs.
    for item in items:
        path = root/'runs/configs'/f"{item['job_id']}.json"
        if path.exists() and json.loads(path.read_text(encoding='utf-8')) != item['config']:
            raise ValueError(f'Mevcut config farklı; üzerine yazılmadı: {path}')
    scripts = {'baseline':'train_baseline.py','knowledge_distillation':'train_kd.py',
               'multi_teacher_knowledge_distillation':'train_multi_kd.py'}
    for item in items:
        job_id = item['job_id']
        if (root/'runs/jobs'/f'{job_id}.json').exists():
            continue
        path = root/'runs/configs'/f'{job_id}.json'
        path.parent.mkdir(parents=True,exist_ok=True)
        if not path.exists():
            with path.open('x',encoding='utf-8') as stream:
                json.dump(item['config'],stream,ensure_ascii=False,indent=2)
        command = [sys.executable,'-u',f"src/training/{scripts[item['stage']]}",
                   '--config',path.relative_to(root).as_posix()]
        dry = item['config'].get('training',item['config'])['dry_run']
        metadata = dict(job_id=job_id, plan_id=PLAN_ID, stage=item['stage'],
                        dataset='plantpathology2021_clean', model=item['student'],
                        seed=item['seed'], gpu_requested='auto', dry_run=dry,
                        model_role='student', architecture_family='cnn')
        if item['teachers']:
            metadata.update(student_model=item['student'], kd_type=item['kd_type'])
            cfg = item['config']
            if len(item['teachers']) == 1:
                metadata.update(training_method='single_teacher_kd', teacher_model=item['teachers'][0],
                                teacher_run_id=cfg['experiment']['teacher_run_id'])
            else:
                metadata.update(training_method='multi_teacher_kd',teacher_models=item['teachers'],
                                teacher_run_ids=[t['run_id'] for t in cfg['teachers']],
                                teacher_count=len(item['teachers']),aggregation='uniform',
                                resolved_teacher_weights=[t['resolved_weight'] for t in cfg['teachers']])
        else:
            metadata['training_method']='baseline'
        runner.enqueue_job(command,metadata)
        print('KUYRUK:',job_id,flush=True)


def preflight_passed(root, checks, jobs):
    by_id = {job['job_id']:job for job in jobs}
    waiting = False
    for check in checks:
        job = by_id.get(check['job_id'])
        if not job or job.get('status') in {'queued','running'}:
            waiting = True
            continue
        if job.get('status') != 'finished' or not job.get('dry_run'):
            raise ValueError('Ön kontrol başarısız/durduruldu: '+check['job_id'])
        log = (root/job['log_path']).read_text(encoding='utf-8',errors='replace').lower()
        if 'dry-run successful' not in log:
            raise ValueError('Dry-run başarı kaydı bulunamadı: '+check['job_id'])
    return not waiting


def sha256(path):
    value = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(1048576),b''):
            value.update(block)
    return value.hexdigest()


def load_and_validate(root):
    from src.training.kd_config import load_kd_config
    from src.training.multi_kd_config import load_multi_kd_config
    from src.training.kd_features import FEATURE_LAYER_REGISTRY
    from src.training.experiment_config import resolve_experiment_config
    from src.training.teacher_catalog import validate_teacher_selection
    paths = {'baseline':'runs/configs/replfeat_baseline_s42.json',
             REG:'runs/configs/replfeat_regnet_feature_s42.json',
             RES:'runs/configs/replfeat_resnet_feature_s42.json',
             DENSE:'runs/configs/8dc58cdad235.json'}
    sources = {name:json.loads((root/path).read_text(encoding='utf-8')) for name,path in paths.items()}
    provenance = {path:sha256(root/path) for path in paths.values()}
    for name in (REG,RES,DENSE):
        exp = sources[name]['experiment']
        checkpoint = (root/exp['teacher_checkpoint_path']).resolve()
        if not checkpoint.is_relative_to(root) or not checkpoint.is_file():
            raise ValueError('Teacher checkpoint eksik veya proje dışında: '+str(checkpoint))
        digest = sha256(checkpoint)
        if digest != exp['teacher_checkpoint_sha256']:
            raise ValueError('Teacher hash farklı: '+name)
        provenance[checkpoint.relative_to(root).as_posix()] = digest
    plan = build_plan(sources,FEATURE_LAYER_REGISTRY)
    # Shape-independent checks once per case; CLI checks the real tensor/backward path next.
    for item in plan:
        if item['seed'] != 42:
            continue
        cfg = item['config']
        if item['stage']=='knowledge_distillation':
            cfg = load_kd_config(cfg).to_dict()
        elif item['stage']=='multi_teacher_knowledge_distillation':
            cfg = load_multi_kd_config(cfg).to_dict()
        resolve_experiment_config(root,cfg)
        if item['teachers']:
            validate_teacher_selection(root,cfg)
    provenance['source_commit'] = subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()
    changes = subprocess.check_output(['git','diff','HEAD','--','src','app','pyproject.toml'],cwd=root)
    provenance['source_diff_sha256'] = hashlib.sha256(changes).hexdigest()
    provenance['launcher_sha256'] = sha256(Path(__file__).resolve())
    return plan,provenance


def supervise(root):
    import fcntl
    from app import experiment_runner as runner
    directory = root/'runs/plans'/PLAN_ID
    directory.mkdir(parents=True,exist_ok=True)
    with (directory/'supervisor.lock').open('a+b') as lock:
        try:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            print('Bu plan için başka bir başlatıcı zaten çalışıyor.',flush=True)
            return
        try:
            plan,provenance = load_and_validate(root)
            checks = representatives(plan)
            expected = dict(plan_id=PLAN_ID, provenance=provenance, experiments=plan)
            manifest = directory/'plan.json'
            if manifest.exists():
                if json.loads(manifest.read_text(encoding='utf-8')) != expected:
                    raise ValueError('Plan/kod/girdiler değişmiş; eski planın üzerine yazılmadı.')
            else:
                with manifest.open('x',encoding='utf-8') as stream:
                    json.dump(expected,stream,ensure_ascii=False,indent=2)
            own_ids = {i['job_id'] for i in [*plan,*checks]}
            jobs = runner.list_jobs()
            foreign = [j['job_id'] for j in jobs if j.get('status') in {'queued','running','stop_requested'}
                       and j['job_id'] not in own_ids]
            if foreign:
                raise ValueError('Başka aktif/bekleyen işler var; değiştirilmedi: '+', '.join(foreign))
            cards = runner.discover_gpus()
            if len(cards) != 2:
                raise ValueError('Bu KTÜ planı tam iki NVIDIA GPU bekliyor.')
            if runner.get_queue_worker_status().get('process_alive') and not any(j.get('status') in {'running','stop_requested'} for j in jobs):
                runner.stop_queue_worker()
                if runner.get_queue_worker_status().get('process_alive'):
                    raise ValueError('Kuyruk işleyicisi durmadı; yeni işler eklenmedi.')
            write_json(runner.SETTINGS_PATH,{**runner.load_dashboard_settings(),'max_parallel_jobs':2})
            write_json(directory/'state.json',dict(status='preflight',pid=os.getpid(),checks=14,experiments=42))
            enqueue_items(root,runner,checks)
            print(runner.start_queue_worker().get('message','İşleyici başlatıldı.'),flush=True)
            previous = None
            while True:
                jobs = runner.list_jobs()
                if preflight_passed(root,checks,jobs):
                    break
                progress = sum(j.get('status')=='finished' for j in jobs if j['job_id'] in {c['job_id'] for c in checks})
                if progress != previous:
                    print(f'ÖN KONTROL: {progress}/14',flush=True)
                    previous = progress
                status = runner.get_queue_worker_status()
                if not status.get('process_alive'):
                    raise ValueError('Kuyruk işleyicisi kapandı; gerçek eğitimler eklenmedi.')
                time.sleep(5)
            _,current = load_and_validate(root)
            if current != provenance:
                raise ValueError('Ön kontrol sırasında kaynak kod/girdiler değişti; eğitimler eklenmedi.')
            enqueue_items(root,runner,plan)
            write_json(directory/'state.json',dict(status='training_queued',pid=None,checks_passed=14,experiments=42))
            print('14 ÖN KONTROL BAŞARILI. 42 gerçek koşu kuyruğa alındı.',flush=True)
        except Exception as error:
            write_json(directory/'state.json',dict(status='blocked',pid=None,error=str(error)))
            print('DURDURULDU:',error,flush=True)
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--worker',action='store_true',help=argparse.SUPPRESS)
    args = parser.parse_args()
    if os.name == 'nt':
        raise SystemExit('Bu başlatıcıyı KTÜ WSL terminalinde çalıştırın.')
    root = Path.cwd().resolve()
    if not (root/'app/experiment_runner.py').is_file():
        raise SystemExit('Önce MasterThesis proje klasörüne girin.')
    sys.path[:0] = [str(root),str(root/'src'),str(root/'app')]
    os.environ['MASTERTHESIS_PROJECT_ROOT'] = str(root)
    for name in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):
        os.environ[name] = '1'
    if args.worker:
        supervise(root)
        return
    directory = root/'runs/plans'/PLAN_ID
    directory.mkdir(parents=True,exist_ok=True)
    log = directory/'launcher.log'
    with log.open('a',encoding='utf-8') as stream:
        process = subprocess.Popen([sys.executable,'-u',str(Path(__file__).resolve()),'--worker'],
            cwd=root,stdout=stream,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,start_new_session=True)
    print(f'Başlatıcı PID: {process.pid}\n14 ön kontrol → başarılıysa 42 eğitim.\nLog: {log}')
    print('GPU başına 1 eğitim. Streamlit ayrıca açılmalıdır. Windows/WSL kapanırsa süreçler durur.')


if __name__=='__main__':main()
