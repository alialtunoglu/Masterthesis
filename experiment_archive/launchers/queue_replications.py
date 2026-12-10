"""Queue the agreed nine ShuffleNet replication runs; use from the lab repo root."""
import copy
import hashlib
import json
import os
from pathlib import Path
import sys


def build_plan(root):
    sources = {
        "baseline": "lab_state/00_shufflenet_ce_control__672cca2ea51a/config.json",
        "regnet_feature": "lab_state/02_shufflenet__regnet_y_8gf__feature_based__2869ed9ccbe6/config.json",
        "resnet_feature": "runs/configs/66345c378a45.json",
    }
    templates = {}
    dataset_ref = None
    for name, relative in sources.items():
        config = json.loads((root / relative).read_text(encoding="utf-8"))
        exp = config.get("experiment", config)
        training = config.get("training", config)
        baseline = name == "baseline"
        model = exp.get("model_name") if baseline else exp.get("student_model_name")
        if exp.get("dataset_name") != "plantpathology2021_clean" or model != "shufflenet_v2_x0_5":
            raise ValueError(f"Beklenmeyen dataset/student: {relative}")
        ref = exp.get("dataset_ref")
        if not ref or (dataset_ref is not None and ref != dataset_ref):
            raise ValueError("Dataset revision/split kimlikleri eksik veya farklı.")
        dataset_ref = ref
        for key, expected in {
            "image_size": 224, "batch_size": 32, "epochs": 30,
            "learning_rate": 0.0003, "weight_decay": 0.0001,
            "optimizer": "adamw", "scheduler": "cosine",
            "early_stopping_patience": 7, "monitor_metric": "val_macro_f1",
        }.items():
            if training.get(key) != expected:
                raise ValueError(f"Kaynak eğitim protokolü farklı: {relative}, {key}")
        if not baseline:
            teacher = "regnet_y_8gf" if name == "regnet_feature" else "resnet50"
            if exp.get("teacher_model_name") != teacher or exp.get("kd_type") != "feature_based":
                raise ValueError(f"Yanlış teacher/KD türü: {relative}")
            if config["distillation"].get("include_logit_distillation"):
                raise ValueError("Bu plan saf feature KD gerektiriyor.")
            checkpoint = (root / exp["teacher_checkpoint_path"]).resolve()
            if not checkpoint.is_relative_to(root.resolve()) or not checkpoint.is_file():
                raise ValueError(f"Teacher checkpoint bulunamadı: {checkpoint}")
            digest = hashlib.sha256()
            with checkpoint.open("rb") as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(block)
            if digest.hexdigest() != exp.get("teacher_checkpoint_sha256"):
                raise ValueError(f"Teacher checkpoint hash uyuşmuyor: {checkpoint}")
        templates[name] = config

    plan = []
    for seed in (42, 123, 2026):
        for name, template in templates.items():
            config = copy.deepcopy(template)
            exp = config.get("experiment", config)
            training = config.get("training", config)
            exp["seed"] = seed
            training.update({
                "num_workers": 0, "device": "cuda", "dry_run": False,
                "experiment_name": "MasterThesis-ShuffleNet-FeatureKD-Replication",
                "tracking_uri": "sqlite:///mlflow.db",
                "max_train_batches": None, "max_val_batches": None, "max_test_batches": None,
            })
            config["recovery"] = {"enabled": True, "resume_from": None, "backup_dir": None}
            baseline = name == "baseline"
            job_id = f"replfeat_{name}_s{seed}"
            metadata = {
                "job_id": job_id, "stage": "baseline" if baseline else "knowledge_distillation",
                "dataset": exp["dataset_name"], "model": "shufflenet_v2_x0_5", "seed": seed,
                "gpu_requested": "auto", "dry_run": False, "model_role": "student",
                "architecture_family": "cnn",
                "training_method": "baseline" if baseline else "single_teacher_kd",
            }
            if not baseline:
                metadata.update({"student_model": exp["student_model_name"],
                    "teacher_model": exp["teacher_model_name"],
                    "teacher_run_id": exp["teacher_run_id"], "kd_type": "feature_based"})
            script = "train_baseline.py" if baseline else "train_kd.py"
            plan.append((job_id, config, metadata, script))
    return plan


def submit_plan(root, runner, plan):
    own_ids = {item[0] for item in plan}
    jobs = runner.list_jobs()
    other = [job["job_id"] for job in jobs
             if job.get("status") in {"queued", "running", "stop_requested"}
             and job["job_id"] not in own_ids]
    if other:
        raise ValueError("Kuyrukta başka deneyler var; değiştirilmedi: " + ", ".join(other))
    config_dir = root / "runs/configs"
    for job_id, config, _, _ in plan:
        path = config_dir / f"{job_id}.json"
        if path.exists() and json.loads(path.read_text(encoding="utf-8")) != config:
            raise ValueError(f"Mevcut snapshot farklı; üzerine yazılmadı: {path}")
    status = runner.get_queue_worker_status()
    active = any(job.get("status") in {"running", "stop_requested"} for job in jobs)
    if status.get("process_alive") and not active:
        runner.stop_queue_worker()
        if runner.get_queue_worker_status().get("process_alive"):
            raise ValueError("Kuyruk işleyicisi durmadı; deney eklenmedi.")
    settings = {**runner.load_dashboard_settings(), "max_parallel_jobs": 2}
    temporary = runner.SETTINGS_PATH.with_suffix(".tmp")
    temporary.write_text(json.dumps(settings, indent=2), encoding="utf-8")
    temporary.replace(runner.SETTINGS_PATH)
    config_dir.mkdir(parents=True, exist_ok=True)
    for job_id, config, metadata, script in plan:
        if (root / "runs/jobs" / f"{job_id}.json").exists():
            print("ZATEN KAYITLI:", job_id, flush=True)
            continue
        path = config_dir / f"{job_id}.json"
        if not path.exists():
            with path.open("x", encoding="utf-8") as stream:
                json.dump(config, stream, ensure_ascii=False, indent=2)
        command = [sys.executable, "-u", f"src/training/{script}",
                   "--config", path.relative_to(root).as_posix()]
        runner.enqueue_job(command, metadata)
        print("KUYRUĞA EKLENDİ:", job_id, flush=True)
    print(runner.start_queue_worker().get("message", "İşleyici başlatma isteği gönderildi."))
    print("9 deney; GPU başına 1, toplam 2 eşzamanlı eğitim. Takip: Streamlit > Deneyler")


if __name__ == "__main__":
    root = Path.cwd().resolve()
    try:
        # Older lab checkouts still use top-level app/src imports.
        sys.path[:0] = [str(root), str(root / "src"), str(root / "app")]
        for variable in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
            os.environ[variable] = "1"
        plan = build_plan(root)
        from app import experiment_runner
        if len(experiment_runner.discover_gpus()) < 2:
            raise ValueError("Bu plan için iki NVIDIA GPU bulunmalı; CPU üzerinde başlatılmadı.")
        submit_plan(root, experiment_runner, plan)
    except (OSError, ValueError, KeyError) as error:
        raise SystemExit(f"Başlatılamadı: {error}")
