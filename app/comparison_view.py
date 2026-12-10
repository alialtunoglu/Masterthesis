"""Streamlit presentation for the read-only experiment comparison core."""

from __future__ import annotations

from pathlib import Path
import json

import pandas as pd
import streamlit as st

from src.evaluation.experiment_comparison import build_comparison, export_comparison, load_comparison_runs
from src.evaluation.experiment_comparison import _evaluation_compatibility, _resolve
from app.result_presentation import presentation_frame, run_label


def table_frames(report: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    return pd.DataFrame(report["rows"]), pd.DataFrame(report["class_rows"])


def report_downloads(report: dict) -> dict[str, bytes]:
    return {label: export_comparison(report, format_) for label, format_ in (("Markdown", "markdown"), ("CSV", "csv"), ("LaTeX", "latex"), ("JSON", "json"))}


def student_options(runs: list[dict]) -> list[str]:
    return sorted({str(run["student"]) for run in runs
                   if run.get("student") and run.get("role") in {"baseline", "single_kd", "multi_kd"}})


def target_selection(runs: list[dict], run_id: str) -> dict:
    """Prepare exact navigation context using the core's existing baseline policy."""
    target = next((run for run in runs if str(run["run_id"]) == run_id), None)
    if not target or target.get("role") not in {"baseline", "single_kd", "multi_kd"}:
        return {}
    report = build_comparison(runs, [run_id], None)
    baseline = report["provenance"]["baseline_id"]
    return {
        "comparison_dataset": str(target["dataset"]),
        "comparison_identity": json.dumps(target.get("dataset_ref"), sort_keys=True),
        "comparison_student": str(target["student"]),
        "comparison_seed": target["seed"],
        "comparison_kd_type": "Tümü",
        "comparison_runs": list(dict.fromkeys(value for value in (baseline, run_id) if value)),
        "comparison_baseline": baseline,
    }


def load_run_history(root: Path, run: dict) -> tuple[pd.DataFrame, str | None]:
    """Resolve only the selected summary row's artifacts, never a nearby run."""
    sources = run.get("source_files", [])
    if not sources:
        return pd.DataFrame(), "Eğitim geçmişinin kaynak kaydı bulunamadı."
    try:
        source = _resolve(root, sources[0]["path"])
        summary = pd.read_csv(source)
        if run.get("mlflow_run_id") and "mlflow_run_id" in summary:
            matches = summary[summary["mlflow_run_id"].astype(str) == str(run["mlflow_run_id"])]
        elif run.get("run_name") and "run_name" in summary:
            matches = summary[summary["run_name"].astype(str) == str(run["run_name"])]
        else:
            return pd.DataFrame(), "Eğitim geçmişi bu deneyle kesin olarak eşleştirilemedi."
        if len(matches) != 1:
            return pd.DataFrame(), "Eğitim geçmişinin özet kaydı eksik veya birden fazla kayıtla eşleşiyor."
        row = matches.iloc[0]
        path = _resolve(root, row.get("history_path"))
        if path is None:
            run_dir = _resolve(root, row.get("run_dir"))
            path = run_dir / "history.csv" if run_dir else None
        if path is None:
            return pd.DataFrame(), "Eski sonuç kaydında eğitim geçmişinin dosya yolu yok."
        history = pd.read_csv(path)
    except (OSError, ValueError, pd.errors.ParserError, pd.errors.EmptyDataError) as exc:
        return pd.DataFrame(), f"Eğitim geçmişi okunamadı: {exc}"
    if "epoch" not in history:
        return pd.DataFrame(), "Eğitim geçmişinde epoch sütunu yok."
    metrics = [name for name in ("val_macro_f1", "train_loss", "val_loss") if name in history]
    if not metrics:
        return pd.DataFrame(), "Eğitim geçmişinde validation Macro-F1 veya eğitim/doğrulama loss kaydı yok."
    history = history[["epoch", *metrics]].apply(pd.to_numeric, errors="coerce")
    history = history.dropna(subset=["epoch"]).dropna(subset=metrics, how="all")
    if history.empty:
        return history, "Eğitim geçmişinde sayısal öğrenme eğrisi ölçümü yok."
    missing = {"val_macro_f1", "train_loss", "val_loss"} - set(metrics)
    return history.sort_values("epoch", kind="stable"), ("Eğitim geçmişindeki eksik metrikler: " + ", ".join(sorted(missing)) if missing else None)


def render_learning_curves(root: Path, runs: list[dict], report: dict) -> None:
    st.subheader("Öğrenme eğrileri")
    ids = set(report["provenance"]["selected_ids"])
    baseline_id = report["provenance"]["baseline_id"]
    if baseline_id:
        ids.add(baseline_id)
    selected = [run for run in runs if run["run_id"] in ids]
    anchor = next((run for run in selected if run["run_id"] == baseline_id), selected[0] if selected else None)
    series = []
    for run in selected:
        compatible, _ = _evaluation_compatibility(anchor, run)
        if not compatible:
            st.info(f"{run_label(run)}: öğrenme eğrisi karşılaştırmaya alınmadı. Veri bölmesi veya değerlendirme protokolü uyuşmuyor ya da protokol kanıtı eksik.")
            continue
        history, warning = load_run_history(root, run)
        if warning:
            st.info(f"{run_label(run)}: {warning}")
        if not history.empty:
            series.append(history.assign(Deney=run_label(run), run_id=run["run_id"]))
    if not series:
        st.info("Seçili deneyler için karşılaştırılabilir eğitim geçmişi bulunamadı.")
        return
    history = pd.concat(series, ignore_index=True)
    if "val_macro_f1" in history:
        f1 = history.dropna(subset=["val_macro_f1"]).copy()
        f1["Validation Macro-F1 (%)"] = 100 * f1["val_macro_f1"]
        st.line_chart(f1, x="epoch", y="Validation Macro-F1 (%)", color="Deney", x_label="Epoch")
    losses = [name for name in ("train_loss", "val_loss") if name in history]
    if losses:
        loss = history.melt(id_vars=["epoch", "Deney"], value_vars=losses, var_name="Loss türü", value_name="Loss").dropna(subset=["Loss"])
        loss["Deney / loss"] = loss["Deney"] + " / " + loss["Loss türü"].map({"train_loss": "Eğitim", "val_loss": "Doğrulama"})
        st.line_chart(loss, x="epoch", y="Loss", color="Deney / loss", x_label="Epoch")
        st.caption("Baseline ve KD'nin eğitim hedefleri farklı olabilir; loss büyüklükleri doğrudan eşdeğer değildir.")


def render_comparison(root: Path, *, target_run_id: str | None = None) -> None:
    st.subheader("Karşılaştırma ve Rapor")
    runs = load_comparison_runs(root)
    if not runs:
        st.info("Karşılaştırılabilir tamamlanmış sonuç bulunamadı.")
        return
    if target_run_id is not None:
        context = target_selection(runs, target_run_id)
        if context:
            if context["comparison_seed"] is None:
                st.info("İstenen deneyin seed kaydı yok; karşılaştırma hazırlanamadı.")
                return
            st.session_state.update(context)
        else:
            st.warning("İstenen deney öğrenci karşılaştırmasına uygun değil veya artık bulunamıyor. Teacher sonuçları ilgili KD deneyi üzerinden karşılaştırılabilir.")
            return
    datasets = sorted({str(run["dataset"]) for run in runs})
    dataset = st.selectbox("Dataset", datasets, key="comparison_dataset")
    available = [run for run in runs if str(run["dataset"]) == dataset]
    identities = sorted({json.dumps(run.get("dataset_ref"), sort_keys=True) for run in available})
    if any(value != "null" for value in identities):
        identity = st.selectbox("Veri sürümü / bölme", identities, key="comparison_identity",
                                format_func=lambda value: "Legacy (byte hash yok)" if value == "null" else json.loads(value)["revision"][:12] + " / " + json.loads(value)["split_id"][:12])
        available = [run for run in available if json.dumps(run.get("dataset_ref"), sort_keys=True) == identity]
    filters = st.columns(3)
    students = student_options(available)
    if not students:
        st.info("Bu veri setinde karşılaştırılabilir student sonucu yok.")
        return
    student = filters[0].selectbox("Student", students, key="comparison_student")
    seeds = sorted({run["seed"] for run in available if run.get("student") == student and run.get("seed") is not None})
    if not seeds:
        st.info("Bu öğrenci modelinin sonuçlarında seed kaydı yok; karşılaştırma hazırlanamadı.")
        return
    if st.session_state.get("comparison_seed") not in seeds:
        st.session_state["comparison_seed"] = seeds[0]
    seed = filters[1].selectbox("Seed", seeds, key="comparison_seed")
    kd_types = sorted({str(run["kd_type"]) for run in available if run.get("kd_type")})
    kd_type = filters[2].selectbox("KD türü", ["Tümü", *kd_types], key="comparison_kd_type")
    available = [run for run in available if run.get("student") == student and run.get("seed") == seed]
    if kd_type != "Tümü":
        available = [run for run in available if run.get("role") == "baseline" or run.get("kd_type") == kd_type]
    labels = {run["run_id"]: run_label(run) for run in available}
    if "comparison_runs" in st.session_state:
        st.session_state["comparison_runs"] = [value for value in st.session_state["comparison_runs"] if value in labels]
    else:
        st.session_state["comparison_runs"] = list(labels)
    selected = st.multiselect("Deney seç", list(labels), format_func=labels.get, key="comparison_runs")
    baselines = [run["run_id"] for run in available if run["role"] == "baseline"]
    if st.session_state.get("comparison_baseline") not in baselines:
        st.session_state["comparison_baseline"] = None
    baseline = st.selectbox("Baseline", [None, *baselines], format_func=lambda value: "Otomatik (validation Macro-F1)" if value is None else labels[value], key="comparison_baseline")
    report = build_comparison(runs, selected, baseline)
    if any(run.get("compatibility") == "legacy_unknown" for run in available):
        st.info("Bazı eski kayıtların dataset/protokol fingerprint'i yok; bunlar otomatik kontrollü KD karşılaştırmasına alınmaz.")
    for warning in report["warnings"]:
        st.warning(warning)
    main, classes = table_frames(report)
    display_main = presentation_frame(main)
    if not main.empty:
        display_main.insert(0, "Deney", main.apply(lambda row: run_label(row.to_dict()), axis=1))
    st.dataframe(display_main, hide_index=True, width="stretch")
    st.subheader("Sınıf Bazlı Sonuçlar")
    display_classes = presentation_frame(classes)
    st.dataframe(display_classes, hide_index=True, width="stretch")
    if not main.empty and "test_macro_f1" in main:
        st.bar_chart(display_main, x="Deney", y="Test Macro-F1 (%)")
        if "params" in main:
            st.scatter_chart(display_main, x="params", y="Test Macro-F1 (%)", color="Deney")
    render_learning_curves(root, runs, report)
    for label, data in report_downloads(report).items():
        extension = {"Markdown": "md", "CSV": "csv", "LaTeX": "tex", "JSON": "json"}[label]
        st.download_button(f"{label} indir", data, f"experiment_comparison.{extension}", key=f"comparison_download_{extension}")
