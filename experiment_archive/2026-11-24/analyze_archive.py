"""Read result bundles without extracting archives or loading model checkpoints."""
import csv
import hashlib
import io
import json
import math
from pathlib import Path, PurePosixPath
import statistics as stats
import sys
import tarfile
import zipfile
from collections import defaultdict, Counter


def digest(stream):
    h = hashlib.sha256()
    for block in iter(lambda: stream.read(1024*1024), b''):
        h.update(block)
    return h.hexdigest()


def read_archive(path, cohort, expected_count):
    records = []
    with tarfile.open(path) as tar:
        members = tar.getmembers()
        assert len({m.name for m in members}) == len(members), 'Duplicate TAR members'
        for mem in members:
            pure = PurePosixPath(mem.name)
            assert not pure.is_absolute() and '..' not in pure.parts and not mem.issym() and not mem.islnk()
            assert mem.isdir() or (mem.isfile() and pure.suffix in {'.zip','.pt'})
        lookup = {m.name:m for m in members}
        for mem in members:
            if not mem.name.endswith('.zip'):
                continue
            with zipfile.ZipFile(io.BytesIO(tar.extractfile(mem).read())) as z:
                assert len(set(z.namelist())) == len(z.namelist())
                assert z.testzip() is None
                manifest = json.loads(z.read('manifest.json'))
                unsigned = {k:v for k,v in manifest.items() if k!='fingerprint'}
                assert hashlib.sha256(json.dumps(unsigned,sort_keys=True,separators=(',',':')).encode()).hexdigest()==manifest['fingerprint']
                files = {f['target']:f for f in manifest['files']}
                assert set(z.namelist()) == {'manifest.json',*(f['member'] for f in files.values())}
                for f in files.values():
                    raw = z.read(f['member'])
                    assert len(raw)==f['size'] and hashlib.sha256(raw).hexdigest()==f['sha256']
                cp = manifest['checkpoint']
                cp_member = lookup[(PurePosixPath(mem.name).parent/cp['filename']).as_posix()]
                assert cp_member.size==cp['size']
                assert digest(tar.extractfile(cp_member))==cp['sha256']
                row = manifest['result_row']
                def payload(key):return z.read(files[row[key]]['member'])
                def table(key):return list(csv.DictReader(io.StringIO(payload(key).decode('utf-8-sig'))))
                cfg = json.loads(payload('config_path'))
                meta = json.loads(payload('run_metadata_path'))
                history = table('history_path'); classes=table('per_class_metrics_path')
                assert meta['status']=='FINISHED'
                exp=cfg.get('experiment',cfg);training=cfg.get('training',cfg)
                assert not training['dry_run'] and all(training.get(k) is None for k in ('max_train_batches','max_val_batches','max_test_batches'))
                assert list(map(lambda r:int(r['epoch']),history))==list(range(1,len(history)+1))
                for h in history:
                    for k,v in h.items():
                        if v!='':assert math.isfinite(float(v)), (mem.name,k,v)
                assert abs(max(float(h['val_macro_f1']) for h in history)-row['best_val_macro_f1'])<1e-9
                best=next(h for h in history if int(h['epoch'])==row['best_epoch'])
                assert abs(float(best['val_macro_f1'])-row['best_val_macro_f1'])<1e-9
                assert abs(stats.mean(float(c['f1']) for c in classes)-row['test_macro_f1'])<1e-9
                assert [int(c['support']) for c in classes]==[237,477,694,178,276,724]
                assert [c['class_name'] for c in classes]==['complex','frog_eye_leaf_spot','healthy','powdery_mildew','rust','scab']
                assert len(history)==30 or len(history)-row['best_epoch']==7
                cm_files=[f for f in files.values() if f['target'].endswith('/confusion_matrix.csv')]
                if cm_files:
                    cm=list(csv.reader(io.StringIO(z.read(cm_files[0]['member']).decode('utf-8-sig'))))
                    values=[[int(v) for v in r[1:]] for r in cm[1:]]
                    assert sum(map(sum,values))==2586
                    assert abs(sum(values[i][i] for i in range(6))/2586-row['test_accuracy'])<1e-9
                student=row.get('student_model_name',row.get('model_name'))
                teachers=sorted(t['model_name'] for t in cfg['teachers']) if 'teachers' in cfg else ([exp['teacher_model_name']] if exp.get('teacher_model_name') else [])
                kind=exp.get('kd_type','baseline')
                if 'teachers' in cfg:
                    assert cfg['distillation']['aggregation']=='uniform'
                    assert all(abs(t['resolved_weight']-1/len(teachers))<1e-9 for t in cfg['teachers'])
                config_core={k:cfg[k] for k in ('experiment','student','teachers','training','distillation','recovery','teacher_inputs') if k in cfg}
                if 'experiment' not in cfg:config_core={'experiment':exp}
                records.append(dict(cohort=cohort,bundle_id=manifest['bundle_id'],member=mem.name,
                    source_mlflow_run_id=manifest['source_mlflow_run_id'],checkpoint_sha256=cp['sha256'],
                    student=student,teachers=teachers,kind=kind,seed=row['seed'],stage=row['stage'],
                    row=row,config_core=config_core,metadata={k:meta.get(k) for k in (
                        'source_commit','versions','precision','training_protocol','dataset_ref','split_fingerprint',
                        'hardware','teacher_hashes','class_mapping_hash','status')},
                    epochs=len(history),classes=classes))
    assert len(records)==expected_count,(path,len(records))
    assert len({r['source_mlflow_run_id'] for r in records})==expected_count
    with Path(path).open('rb') as f:sha=digest(f)
    return dict(path=str(path),bytes=Path(path).stat().st_size,sha256=sha,count=len(records)),records


def summarize(records):
    groups=defaultdict(list)
    for record in records:
        key=(record['student'],record['kind'],tuple(record['teachers']))
        groups[key].append(record)
    assert len(groups)==17
    result=[]
    for key,group in sorted(groups.items()):
        group.sort(key=lambda r:r['seed'])
        assert [r['seed'] for r in group]==[42,123,2026]
        student,kind,teachers=key
        baselines={r['seed']:r for r in groups[(student,'baseline',())]}
        entry=dict(student=student,kind=kind,teachers=list(teachers),runs=[],metrics={},class_means={})
        for metric in ('best_val_macro_f1','test_macro_f1','test_accuracy','training_time_seconds',
                       'ensemble_test_macro_f1','ensemble_test_accuracy'):
            if all(metric in r['row'] for r in group):
                vals=[r['row'][metric] for r in group]
                entry['metrics'][metric]=dict(mean=stats.mean(vals),sd=stats.stdev(vals))
        diffs=[];valdiffs=[]
        for r in group:
            row=r['row'];base=baselines[r['seed']]['row']
            diff=(row['test_macro_f1']-base['test_macro_f1'])*100
            valdiff=(row['best_val_macro_f1']-base['best_val_macro_f1'])*100
            diffs.append(diff);valdiffs.append(valdiff)
            entry['runs'].append(dict(seed=r['seed'],source_mlflow_run_id=r['source_mlflow_run_id'],
                val_f1=row['best_val_macro_f1'],test_f1=row['test_macro_f1'],test_accuracy=row['test_accuracy'],
                delta_test_pp=diff,delta_val_pp=valdiff,best_epoch=row['best_epoch'],epochs=r['epochs']))
        entry['delta_test_pp']=dict(mean=stats.mean(diffs),sd=stats.stdev(diffs),wins=sum(d>0 for d in diffs))
        entry['delta_val_pp']=dict(mean=stats.mean(valdiffs),sd=stats.stdev(valdiffs),wins=sum(d>0 for d in valdiffs))
        for i,c in enumerate(group[0]['classes']):
            entry['class_means'][c['class_name']]=stats.mean(float(r['classes'][i]['f1']) for r in group)
        row=group[0]['row']
        entry['student_params']=row.get('student_params',row.get('params'))
        entry['student_macs']=row.get('student_macs')
        entry['student_estimated_flops']=row.get('student_estimated_flops')
        entry['adapter_params']=row.get('adapter_params',0)
        result.append(entry)
    return result


if __name__=='__main__':
    latest,new=read_archive(sys.argv[1],'kd42',42)
    earlier,old=read_archive(sys.argv[2],'replication9',9)
    all_records=new+old
    assert len({r['source_mlflow_run_id'] for r in all_records})==51
    unique={}
    for field in ('source_commit','versions','precision','dataset_ref','split_fingerprint','class_mapping_hash'):
        unique[field]=[json.loads(v) for v in sorted({json.dumps(r['metadata'][field],sort_keys=True) for r in all_records})]
    protocols={json.dumps({k:v for k,v in r['metadata']['training_protocol'].items() if k!='seed'},sort_keys=True) for r in all_records}
    assert len(protocols)==1
    print(json.dumps(dict(archives=[latest,earlier],unique_metadata=unique,
        common_training_protocol=json.loads(next(iter(protocols))),stage_counts=dict(Counter(r['stage'] for r in new)),
        groups=summarize(all_records),records=all_records),ensure_ascii=False))
