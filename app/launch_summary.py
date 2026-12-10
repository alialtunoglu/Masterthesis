"""Readable launch details derived from the current form values."""
from pathlib import PurePosixPath

import streamlit as st


def template_label(path):
    if not path:
        return "Varsayılan ayarlar"
    name = PurePosixPath(path).stem.replace("_", " ")
    return f"{name} · {'Genel şablon' if '/presets/' in path else 'Hazır ayarlar'}"


def experiment_summary(dataset, ref, model, training, seed, gpu, *, teachers=(), method=None,
                       physical_batch=False):
    identity = (f"sürüm {ref['revision'][:12]} · bölme {ref['split_id'][:12]}" if ref
                else "eski kayıt · sürüm/bölme kimliği yok")
    batch = int(training["batch_size"])
    accumulation = int(training.get("gradient_accumulation_steps", 1))
    batch_text = (f"Fiziksel batch {batch} · Etkin batch {batch * accumulation}"
                  if physical_batch or accumulation > 1 else f"Batch {batch}")
    target = "CPU" if gpu == "cpu" else "Otomatik" if gpu == "auto" else f"GPU {gpu}"
    lines = [f"Veri: {dataset} · {identity}", f"{'Öğrenci' if method else 'Model'}: {model}"]
    if method:
        selected = ", ".join(f"{item['model_name']} ({str(item.get('run_id') or '—')[:12]})" for item in teachers)
        lines.append(f"Öğretmen: {selected or 'Seçilmedi'} · KD: {method}")
    lines.append(f"Seed {seed} · Epoch {training['epochs']} · {batch_text} · Çalıştırma: {target}")
    return lines


def render_experiment_summary(*args, **kwargs):
    with st.container(border=True):
        st.markdown("**Deney özeti**")
        for line in experiment_summary(*args, **kwargs):
            st.write(line)
