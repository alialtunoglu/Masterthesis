"""Preview and select external result packages before importing them."""

from __future__ import annotations

import hashlib
from pathlib import Path

import streamlit as st

from app.experiment_ui import STAGE_LABELS
from app.external_run_import import (
    ExternalRunImportError,
    import_external_bundle,
    inspect_external_bundle,
    scan_import_inbox,
)


def bundle_signature(root: Path, bundle: Path) -> tuple:
    paths = sorted(bundle.iterdir())
    receipt = root / "runs" / "imported" / f"{bundle.name}.json"
    if receipt.exists():
        paths.append(receipt)
    return tuple((str(path), path.lstat().st_size, path.lstat().st_mtime_ns) for path in paths)


def render_import(root: Path) -> None:
    st.subheader("Sonuç paketlerini içe aktar")
    st.caption(
        "Laboratuvar veya Colab/Kaggle sonuç paketlerini `runs/import_inbox/<bundle_id>/` "
        "altına koyun. Her klasörde bir ZIP ve manifestte varsa ona ait checkpoint bulunmalıdır."
    )
    bundles = scan_import_inbox(root)
    checks = st.session_state.setdefault("external_bundle_checks", {})
    signatures = {}
    for bundle in bundles:
        try:
            signatures[bundle.name] = bundle_signature(root, bundle)
        except OSError as error:
            checks[bundle.name] = {"status": "error", "detail": str(error)}
            continue
        if checks.get(bundle.name, {}).get("signature") != signatures[bundle.name]:
            checks[bundle.name] = {"status": "pending", "signature": signatures[bundle.name]}

    with st.expander("Beklenen paketleri kontrol et"):
        expected_text = st.text_area(
            "Beklenen paket klasörleri (isteğe bağlı)", key="external_expected_bundles",
            help="Her satıra bir tam bundle_id yazın. Run/job kimliği yerine paket klasöründeki kimliği kullanın.",
        )
        expected = {line.strip() for line in expected_text.splitlines() if line.strip()}
        if expected:
            present = {bundle.name for bundle in bundles}
            missing = sorted(expected - present)
            st.caption(f"{len(expected)} beklenen · {len(expected & present)} klasör mevcut · {len(missing)} eksik")
            if missing:
                st.warning("Eksik paket klasörleri: " + ", ".join(missing))
            else:
                st.success("Beklenen paket klasörlerinin tümü mevcut. İçerik doğrulaması ayrı yapılır.")
    if not bundles:
        st.info("İçe aktarma klasöründe paket yok.")
        return

    if st.button("Paketleri doğrula", key="external_validate_bundles"):
        with st.spinner("Paketlerin hash, veri bölmesi ve sınıf kimlikleri kontrol ediliyor..."):
            for bundle in bundles:
                try:
                    record = inspect_external_bundle(root, bundle)
                    record["signature"] = bundle_signature(root, bundle)
                except (ExternalRunImportError, OSError) as error:
                    record = {"status": "error", "detail": str(error),
                              "signature": signatures.get(bundle.name)}
                checks[bundle.name] = record

    status_labels = {"pending": "Doğrulama bekliyor", "ready": "Aktarıma hazır",
                     "imported": "Zaten aktarılmış", "error": "Doğrulama hatası"}
    rows = []
    for bundle in bundles:
        record = checks[bundle.name]
        rows.append({
            "Paket": bundle.name, "Durum": status_labels[record["status"]],
            "Veri seti": record.get("dataset", "—"), "Model": record.get("model", "—"),
            "Deney türü": STAGE_LABELS.get(record.get("stage"), "—"),
            "KD yöntemi": record.get("kd_type") or "—", "Seed": record.get("seed"),
            "Checkpoint": ("Var" if record["checkpoint_available"] else "Yok")
            if "checkpoint_available" in record else "—",
            "Açıklama": record.get("detail", ""),
        })
    st.dataframe(rows, hide_index=True, width="stretch")
    ready = {bundle.name: bundle for bundle in bundles if checks[bundle.name]["status"] == "ready"}
    previous = st.session_state.get("external_bundle_selection", [])
    if not isinstance(previous, list):
        previous = []
    st.session_state["external_bundle_selection"] = [name for name in previous if name in ready]
    selected = st.multiselect(
        "Aktarılacak paketler", list(ready), key="external_bundle_selection",
        format_func=lambda name: f"{checks[name]['model']} · {checks[name]['dataset']} · #{name}",
    )
    selection_key = hashlib.sha256(repr([(name, checks[name]["signature"]) for name in selected]).encode()).hexdigest()[:16]
    confirmed = st.checkbox(
        "Seçili paketler sonuçlara ve MLflow'a aktarılsın.",
        key=f"external_bundle_confirm_{selection_key}", disabled=not selected,
    )
    st.caption("Paketler ayrı ayrı aktarılır; bir paket başarısız olursa diğerlerinin sonucu korunur.")
    if st.button("Seçili paketleri içe aktar", type="primary", disabled=not selected or not confirmed):
        outcomes = []
        with st.spinner("Seçili paketler yeniden doğrulanıp içe aktarılıyor..."):
            for name in selected:
                try:
                    receipt = import_external_bundle(root, ready[name])
                    checks[name].update(status="imported", signature=bundle_signature(root, ready[name]))
                    outcomes.append({"Paket": name, "Durum": "Aktarıldı", "Açıklama": receipt["mlflow_run_id"]})
                except (ExternalRunImportError, OSError, ValueError, KeyError, TypeError, RuntimeError) as error:
                    checks[name].update(status="error", detail=str(error))
                    outcomes.append({"Paket": name, "Durum": "Başarısız", "Açıklama": str(error)})
        st.session_state["external_import_outcomes"] = outcomes
        st.cache_data.clear()
        st.rerun()
    if st.session_state.get("external_import_outcomes"):
        st.caption("Son aktarımın sonuçları")
        st.dataframe(st.session_state["external_import_outcomes"], hide_index=True, width="stretch")
