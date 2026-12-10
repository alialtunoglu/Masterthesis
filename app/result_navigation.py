"""Resolve result navigation using recorded run IDs and existing job links."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from app.experiment_removal import _text, find_jobs_for_run
from app.experiment_runner import list_jobs
from app.external_run_import import SUMMARY_PATHS
from app.result_loader import load_csv_if_exists


def resolve_result_target(root: Path, *, job_id: str = "", run_id: str = "") -> dict | None:
    """Return one exact raw summary row; reject ambiguous navigation requests."""
    job_id, run_id = _text(job_id), _text(run_id)
    if not run_id and not job_id:
        return None
    jobs = [] if run_id else [job for job in list_jobs() if _text(job.get("job_id")) == job_id]
    if not run_id and not jobs:
        return None
    matches = []
    for relative in dict.fromkeys(SUMMARY_PATHS.values()):
        try:
            frame = load_csv_if_exists(root / relative)
        except (OSError, pd.errors.ParserError):
            continue
        if frame is None or frame.empty:
            continue
        for index, row in frame.iterrows():
            local_id = _text(row.get("mlflow_run_id"))
            source_id = _text(row.get("source_mlflow_run_id"))
            if run_id:
                linked = run_id in {local_id, source_id}
            else:
                name = _text(row.get("run_name"))
                ids = list(dict.fromkeys(value for value in (local_id, source_id) if value))
                if ids:
                    linked = any(find_jobs_for_run(root, value, name, jobs=jobs) for value in ids)
                else:
                    # An empty ID would match every job lacking an ID in the linker.
                    named_jobs = [job for job in jobs if name and _text(job.get("run_name")) == name]
                    linked = bool(named_jobs and find_jobs_for_run(root, "", name, jobs=named_jobs))
            if linked:
                matches.append({"summary_path": relative, "run_id": local_id,
                                "row_index": index, "row": row.to_dict()})
    if len(matches) > 1:
        raise ValueError("İstenen deney birden fazla sonuç kaydıyla eşleşiyor; sonuç tablosundan kesin kaydı seçin.")
    return matches[0] if matches else None
