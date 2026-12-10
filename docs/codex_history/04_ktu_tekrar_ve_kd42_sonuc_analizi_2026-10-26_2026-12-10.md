# Bölüm 4: KTÜ 10 Pilot + 9 Tekrar + 42 KD42 Koşuları, Arşivleme ve Sonuç Analizi (2026-10-26 – 2026-12-10)

> Bu dosya, MasterThesis projesi kapsamında Codex (ChatGPT) ile yürütülen geliştirme ve deney değerlendirme sohbetlerinin temizlenmiş dökümüdür. Hassas token/anahtar kalıpları maskelenmiştir.

### Kullanıcı — `2026-10-26 15:35:14`

Klasörü ekledim

---

### Codex — `2026-10-26 15:35:18`

Kopyaladığınız klasörü bulup paketleri kontrol edeceğim; ardından uygun içe aktarma adımını belirleyeceğim.

---

### Codex — `2026-10-26 15:35:43`

Klasörü WSL projesinde buldum: `~/projects/MasterThesis/KTU_sonuclar`.

Ancak şu an **8 KD deneyi var** (8 ZIP + 8 checkpoint). İki notebook deneyi eksik:

- Baseline: `lab_exports/00_shufflenet_ce_control/672cca2ea51a`
- RegNet feature KD: `lab_exports/02_shufflenet__regnet_y_8gf__feature_based/2869ed9ccbe6`

KTÜ bilgisayarındaki bu iki klasörü de **içerikleriyle birlikte `KTU_sonuclar` içine** kopyalayın. Böylece 1 baseline + 9 KD tamamlanacak; ardından topluca içe aktarabiliriz.

Henüz içe aktarma yapmadım veya mevcut sonuçları değiştirmedim. KTÜ’deki asılları silmeyin.

---

### Kullanıcı — `2026-10-28 13:27:18`

Bu sohbetin konumunu ver yani sohbet geçmişini

---

### Codex — `2026-10-28 13:27:23`

Bu sohbetin geçmişi Codex uygulamasında, sol kenar çubuğundaki mevcut sohbet içinde bulunuyor.

Diskteki sohbet kayıt dosyasının kesin yolunu henüz doğrulamadım. Proje klasörü olan `C:\Users\alial\Desktop\Projeler\MasterThesis`, sohbet geçmişinin konumu değildir.

---

### Kullanıcı — `2026-10-28 13:27:38`

codex içerisinde json dosyası oluyor ya o nerede

---

### Codex — `2026-10-28 13:27:51`

Evet, kayıtlar `.json` değil **`.jsonl`** biçiminde şu klasörde:

```text
C:\Users\alial\.codex\sessions\
```

Bu sohbetin güncel kayıt dosyası:

```text
C:\Users\alial\.codex\sessions\2026\10\26\rollout-2026-10-26T15-32-56-019f5f6e-a09d-7071-b3ef-a10269f96815_01a17833-17bc-7a62-90a2-2614b64aad6a.jsonl
```

Önceki parçaları da aynı sohbet kimliğiyle diğer tarih klasörlerinde mevcut. Dosyaları değiştirmedim; paylaşırken özel bilgiler içerebileceğini unutma.

---

### Kullanıcı — `2026-10-28 13:32:28`

Bu codexdeki scroll kaydırmasını hızlandır bir tık daha

---

### Codex — `2026-10-28 13:32:32`

Codex’in kaydırma hızını buradan doğrudan değiştiremiyorum. Windows’taki fare ayarından artırabiliriz; ancak bu **tüm uygulamaları etkiler**.

Yalnızca Codex için mi, yoksa Windows genelinde bir tık hızlandırmamı mı istiyorsun?

---

### Kullanıcı — `2026-10-28 13:34:57`

Bunun içinde arttırma ayarı yok mu emin misin ?

---

### Codex — `2026-10-28 13:35:03`

Codex’e özel bir kaydırma hızı ayarı olup olmadığını kontrol edeceğim.

---

### Codex — `2026-10-28 13:35:23`

Önceki yanıtım fazla kesindi. Resmî OpenAI belgelerini kontrol ettim: **Codex masaüstü uygulamasının sohbet kaydırma hızını değiştiren belgelenmiş bir ayar bulamadım.** [Ayarlar belgesi](https://developers.openai.com/codex/app/settings)

Terminal sürümündeki (`CLI/TUI`) kaydırma ayarları, masaüstü sohbet ekranıyla aynı şey değil.

Kurulu uygulamanın ayarlar ekranını henüz incelemedim; bu yüzden “kesinlikle yok” diyemem. Hiçbir ayarı değiştirmedim.

---

### Kullanıcı — `2026-10-28 14:47:16`

Masaüstü uygulamasında demedim ki zaten terminal uygulamasındaki için dedim

---

### Codex — `2026-10-28 14:47:20`

Haklısın, terminaldeki Codex’i kastetmişsin; ben yanlış anlamışım.

`C:\Users\alial\.codex\config.toml` dosyasındaki mevcut `[tui]` bölümüne şunu ekleyebilirsin:

```toml
[tui]
mouse_scroll_speed = 3.0
```

Zaten `[tui]` varsa ikinci kez oluşturma; yalnızca altına `mouse_scroll_speed` satırını ekle. Ardından Codex terminal uygulamasını kapatıp yeniden aç.

Dosyanı değiştirmedim. Bu ayarın kurulu CLI sürümünde desteklendiğini henüz doğrulamadım.

---

### Kullanıcı — `2026-10-28 15:06:18`

sen ekle

---

### Codex — `2026-10-28 15:06:22`

Mevcut ayarı kontrol edip terminaldeki kaydırma hızını artıracağım; diğer ayarlara dokunmayacağım.

---

### Codex — `2026-10-28 15:06:34`

Ekledim: `[tui]` altında `mouse_scroll_speed = 3.0`.

Codex terminalini kapatıp yeniden aç. Diğer ayarları değiştirmedim; kaydırma etkisini canlı olarak test etmedim.

---

### Kullanıcı — `2026-11-13 19:59:54`

Şuan biz uzak suncudan hangi belgeyi alacaktın nerede kaldıydık

---

### Codex — `2026-11-13 19:59:59`

Uzak KTÜ bilgisayarından belge değil, **tamamlanan deneylerin sonuç paketlerini** alıyorduk: metrikler, grafikler, eğitim ayarları ve model checkpointleri.

Son kontrolümüzde yerel WSL projesindeki `~/projects/MasterThesis/KTU_sonuclar` klasörüne **8 KD deneyi gelmişti**. Şu iki paket eksikti:

- **Student baseline:** `lab_exports/00_shufflenet_ce_control/672cca2ea51a`
- **RegNet → ShuffleNet feature-based KD:** `lab_exports/02_shufflenet__regnet_y_8gf__feature_based/2869ed9ccbe6`

Bu yollar KTÜ’deki `/home/windows/ali_altunoglu/MasterThesis/` klasörünün altında. İki klasörü de ZIP ve `.pt` dosyalarıyla birlikte `KTU_sonuclar` içine kopyalayacaktın.

Sonrasında **1 baseline + 9 KD deneyini topluca yerel sisteme aktaracak**, MLflow/arayüzde görünmelerini doğrulayıp karşılaştıracaktık.

Henüz içe aktarma yapmadık. Bu, son doğruladığımız durum; bugün klasörü yeniden kontrol etmedim.

---

### Kullanıcı — `2026-11-13 20:09:31`

Kopyaladım sonuçları

---

### Codex — `2026-11-13 20:09:33`

Klasördeki 10 paketin tamamlandığını kontrol edeceğim; mevcut sonuçları ezmeden içe aktarma için doğrulayacağım.

---

### Codex — `2026-11-13 20:09:41`

İki klasör de gelmiş, ancak **baseline paketinde ZIP dosyası eksik**. Şu anda yalnızca:

```text
00_shufflenet_ce_control/672cca2ea51a/2e3479299e5b461a99355aae578496a8.pt
```

bulunuyor. KTÜ’de aynı klasördeki şu dosyayı da kopyalayın:

```text
2e3479299e5b461a99355aae578496a8.zip
```

Diğer 9 deneyin ZIP ve checkpoint dosyaları mevcut.

Henüz içe aktarma yapmadım; mevcut sonuçlar değiştirilmedi.

---

### Kullanıcı — `2026-11-13 20:10:34`

## My request:

---

### Codex — `2026-11-13 20:10:38`

Bu ZIP adını checkpoint adından çıkarmıştım; KTÜ’de bulunduğunu doğrulamadan kesin söylemem hataydı. ZIP farklı adla bulunuyor olabilir veya yeniden hazırlanması gerekebilir.

KTÜ terminalinde şunu çalıştırıp çıktısını gönder:

```bash
cd "$HOME/ali_altunoglu/MasterThesis"
find lab_exports/00_shufflenet_ce_control runs/transfer \
  -type f -name '*.zip' -print
```

Baseline ZIP’i bulunamazsa mevcut eğitim sonuçlarından yeniden paketleriz; **eğitimi tekrar çalıştırmak gerekmez**.

Şimdilik hiçbir dosyayı silme; yerel sonuçlara da dokunmadım.

---

### Kullanıcı — `2026-11-13 20:12:59`

Yüklendi

---

### Codex — `2026-11-13 20:13:02`

Baseline ZIP’inin de geldiğini kontrol ediyorum. Önce paketlerin eksiksiz olduğunu doğrulayacağım.

---

### Codex — `2026-11-13 20:13:58`

Tamam, artık **10 paketin tamamı mevcut ve bütünlük kontrolleri başarılı**:

- 1 ShuffleNet baseline
- 3 teacher × 3 KD türü = 9 KD deneyi

ZIP içeriklerini ve checkpoint dosyalarının hash’lerini doğruladım.

Henüz MLflow/Streamlit’e içe aktarmadım; mevcut sonuçları değiştirmedim. KTÜ’deki asılları şimdilik koruyun.

---

### Kullanıcı — `2026-11-13 20:16:51`

Tamam bunları incele şimdi bundan sonra neler yapılacak sunucu şuan boş duruyor bir şeyler eğitecek miyiz ?

---

### Codex — `2026-11-13 20:16:55`

10 deneyin sonuçlarını baseline ile karşılaştıracağım. Özellikle validation Macro-F1’e göre hangi KD yönteminin fayda sağladığına bakıp sıradaki eğitimleri önereceğim; şu aşamada eğitim başlatmayacağım.

---

### Codex — `2026-11-13 20:17:30`

En belirgin kazanım feature-based KD’de: RegNet teacher ile test Macro-F1, %90,30’dan %92,41’e çıkmış. Ancak deneyler tek seed ile yapılmış; ayrıca baseline ile bazı KD koşularında veri yükleyici ayarı ve kaynak kod sürümü farklı. Yeni eğitimleri bu bulguyu kontrollü biçimde doğrulayacak şekilde seçmek daha doğru olacak.

---

### Codex — `2026-11-13 20:17:55`

**Evet, sıradaki eğitimlere geçebiliriz. Ancak şimdi yeni modeller eklemekten önce, feature-based KD’nin sağladığı kazanımı doğrulamamız daha değerli.**

Paketlerdeki sonuçları, epoch geçmişlerini ve sınıf bazlı metrikleri karşılaştırdım.

## 1. Sonuçlar ne söylüyor?

Tüm koşularda student: `shufflenet_v2_x0_5`, dataset: `plantpathology2021_clean`, seed: `42`.

| Teacher | Yöntem | Val Macro-F1 (%) | Test Accuracy (%) | Test Macro-F1 (%) | Baseline’a göre test farkı* |
|---|---|---:|---:|---:|---:|
| — | **Student baseline** | **91,47** | **92,07** | **90,30** | — |
| RegNet-Y-8GF | **Feature KD** | **92,46** | **93,89** | **92,41** | **+2,11** |
| ResNet50 | **Feature KD** | **92,12** | **93,54** | **92,35** | **+2,06** |
| ResNet50 | Logit KD | 91,80 | 92,46 | 90,65 | +0,35 |
| RegNet-Y-8GF | Relation KD | 91,49 | 91,69 | 90,27 | −0,03 |
| DenseNet201 | Feature KD | 91,41 | 92,46 | 91,21 | +0,91 |
| DenseNet201 | Logit KD | 91,37 | 92,30 | 90,37 | +0,07 |
| RegNet-Y-8GF | Logit KD | 91,32 | 91,96 | 90,08 | −0,22 |
| ResNet50 | Relation KD | 91,25 | 92,54 | 91,10 | +0,80 |
| DenseNet201 | Relation KD | 91,14 | 91,92 | 90,20 | −0,10 |

\* Farklar **yüzde puan**, göreli yüzde değil. Tablo validation Macro-F1’e göre sıralandı.

**Ana bulgu:** RegNet ve ResNet teacher’larla feature-based KD, hem validation hem test sonuçlarını artırmış. Dolayısıyla hocanızın “student tek başına eğitime göre iyileşiyor mu?” sorusuna bu iki koşu için **evet, tek koşuluk bulgular bunu gösteriyor** diyebiliyoruz.

DenseNet feature ve ResNet relation testte yükselse de validation’da baseline altında. **Bunları test sonucuna bakarak tercih etmemeliyiz.** Başarısız veya sınırlı kazanımlı deneyleri de raporda tutacağız.

## 2. Kazanım hangi sınıflarda?

RegNet feature KD, baseline’a göre testte altı sınıfın tamamında F1’i artırmış:

| Sınıf | Baseline F1 (%) | RegNet feature KD F1 (%) |
|---|---:|---:|
| `complex` | 73,73 | 78,80 |
| `frog_eye_leaf_spot` | 91,76 | 93,68 |
| `healthy` | 95,53 | 96,54 |
| `powdery_mildew` | 93,89 | 95,60 |
| `rust` | 93,01 | 94,45 |
| `scab` | 93,85 | 95,36 |

En büyük artış, zor sınıf olan `complex` üzerinde: **+5,07 yüzde puan**.

Student parametre sayısı **347.942** olarak kalıyor. Feature adapter eğitimde ek maliyet getiriyor; inference modeline katılmadığı sürece uç cihazdaki student büyümüyor.

## 3. Eğitimler düzgün tamamlanmış mı?

**Paketlerdeki kayıtlar normal tamamlanmayla tutarlı:**

- 10 koşunun metadata durumu `FINISHED`.
- Epoch numaraları kesintisiz.
- History’deki en yüksek validation Macro-F1, sonuç satırıyla eşleşiyor.
- Sınıf F1 ortalamaları, raporlanan test Macro-F1 ile eşleşiyor.
- Her koşunun sınıf destek toplamı **2.586 test görüntüsü**.
- 30 epoch öncesinde biten koşuların sonlanma noktaları, patience `7` ile uyumlu.

Bu, 30 epoch’tan önce bitenlerin yarıda kaldığı anlamına gelmediğini gösteriyor.

## 4. Sunucuda sırada ne eğitelim?

**Önerim ilk etapta 9 kontrollü koşu:**

| Deney | Seed’ler | Koşu sayısı |
|---|---|---:|
| ShuffleNet baseline — yalnızca CE | 42, 123, 2026 | 3 |
| RegNet → ShuffleNet — Feature KD | 42, 123, 2026 | 3 |
| ResNet50 → ShuffleNet — Feature KD | 42, 123, 2026 | 3 |
| **Toplam** | | **9** |

Seed’ler değişirken **veri bölmeleri sabit kalacak**. Her seed için baseline ve KD eşleştirilerek fark hesaplanacak; sonuçları ortalama ± standart sapmayla raporlayacağız.

Seed 42’yi yeniden dahil etme nedenim: mevcut baseline ve RegNet feature koşusunda `num_workers=4`, diğerlerinde `0` kullanılmış. Eğitim/model/veri kodu açısından kayıtlı iki commit arasında fark bulmadım; yine de yeni karşılaştırma grubunu **aynı sürüm ve çalışma ayarlarıyla** üretmek daha temiz olacak. Eski sonuçları silmeyeceğiz ve tekrarlar arasından en yüksek sonucu seçmeyeceğiz.

**Bu aşamadan sonra:** validation sonuçlarına göre, RegNet + ResNet50 ile **uniform ağırlıklı multi-teacher feature KD** denemesi yaparız. Böylece şu soruyu sınarız:

> İki teacher birlikte, güçlü single-teacher KD’den daha iyi bir student oluşturuyor mu?

Şimdilik tüm multi-teacher kombinasyonlarını, yeni studentları ve pruning’i aynı anda açmayı önermiyorum; önce mevcut kazanımı güvenilir biçimde göstermeliyiz.

**Önemli:** Sonuçlar henüz tek seed’e dayanıyor; istatistiksel olarak anlamlı üstünlük kanıtlanmış değil. Test sonuçları artık görüldüğü için sonraki model/ayar seçimlerini yalnızca validation üzerinden yapmalı, bu test setini hiç görülmemiş bağımsız doğrulama gibi sunmamalıyız.

Eğitim başlatmadım ve paketleri henüz MLflow’a aktarmadım. Sunucunun güncel boşluk/GPU durumunu uzaktan doğrulamadım.

---

### Kullanıcı — `2026-11-13 20:22:20`

## My request:

---

### Codex — `2026-11-13 20:22:24`

Olur. Mevcut toplu kuyruk aracını kontrol edip bu 9 koşuyu ekleyen ve GPU başına bir eğitim çalıştıran komutu hazırlayacağım. Komutu KTÜ bilgisayarında sen çalıştıracaksın; burada eğitim başlatmayacağım.

---

### Kullanıcı — `2026-11-13 20:22:44`

GPU BAŞINA 2 EĞİTİM DAĞATABİLİYOR MUYUZ ŞUAN ?

---

### Codex — `2026-11-13 20:22:59`

**Şu an mevcut kuyruk sistemiyle GPU başına 2 eğitim çalıştıramıyoruz.** Kodu kontrol ettim:

- Her fiziksel GPU’ya yalnızca **bir eğitim** atanıyor.
- GPU kilidi, aynı kartta ikinci koşunun başlamasını engelliyor.
- Toplam paralellik sınırını `4` yapmak bu kilidi kaldırmıyor.

Yani şu an **2 GPU → aynı anda 2 eğitim**; kalanlar kuyrukta bekliyor.

**2 GPU → aynı anda 4 eğitim** desteklenebilir; fakat GPU başına iki slot olacak şekilde kuyruk ve kilit mekanizmasını düzenlememiz gerekir. Ardından iki KD koşusuyla bellek ve toplam hız ölçülmeli: dört koşu her zaman daha hızlı bitiş demek değil.

Henüz kodu değiştirmedim veya eğitim başlatmadım. KTÜ’deki kurulu sürümü doğrudan kontrol edemiyorum; bu bulgu yerel proje koduna ait.

---

### Kullanıcı — `2026-11-13 20:25:15`

KOMUTU VERMEDİN

---

### Codex — `2026-11-13 20:25:52`

Haklısın, komutu vermedim. **KTÜ bilgisayarındaki WSL terminaline aşağıdaki bloğun tamamını yapıştır.** Bu komut 9 deneyi kuyruğa alır ve işleyiciyi başlatır. **GPU başına 1, toplam 2 eğitim** eşzamanlı çalışır.

Mevcut deneyleri silmez; aynı komutu tekrar çalıştırırsan aynı 9 kaydı yeniden eklemez.

```bash
cd "$HOME/ali_altunoglu/MasterThesis" && \
OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
"$HOME/ali_altunoglu/miniforge3/envs/masterthesis/bin/python" -u - <<'PY'
import copy
import hashlib
import json
import os
import sys
from pathlib import Path

root = Path.cwd()
sys.path[:0] = [str(root), str(root / "src"), str(root / "app")]

from app import experiment_runner as runner

# Çalışan eğitimlere müdahale etme.
active = [
    job for job in runner.list_jobs()
    if job.get("status") in {"running", "stop_requested", "queued"}
]
if active:
    raise SystemExit(
        "Önce mevcut kuyruğu kontrol edin; çalışan veya bekleyen deneyler var: "
        + ", ".join(str(job["job_id"]) for job in active)
    )

sources = {
    "baseline": root / "lab_state/00_shufflenet_ce_control__672cca2ea51a/config.json",
    "regnet_feature": root / "lab_state/02_shufflenet__regnet_y_8gf__feature_based__2869ed9ccbe6/config.json",
    "resnet_feature": root / "runs/configs/66345c378a45.json",
}

missing = [str(path) for path in sources.values() if not path.is_file()]
if missing:
    raise SystemExit(
        "Kaynak config bulunamadı. Henüz deney eklenmedi:\n"
        + "\n".join(missing)
    )

prepared = []
for seed in (42, 123, 2026):
    for name, source in sources.items():
        config = copy.deepcopy(json.loads(source.read_text(encoding="utf-8")))
        experiment = config.get("experiment", config)
        training = config.get("training", config)

        assert experiment["dataset_name"] == "plantpathology2021_clean"
        assert experiment.get("dataset_ref"), "Sabit veri bölmesi kimliği eksik."
        experiment["seed"] = seed

        training.update({
            "num_workers": 0,
            "device": "cuda",
            "dry_run": False,
            "experiment_name": "MasterThesis-ShuffleNet-FeatureKD-Replication",
            "tracking_uri": "sqlite:///mlflow.db",
        })
        for key in ("max_train_batches", "max_val_batches", "max_test_batches"):
            training[key] = None
        config["recovery"] = {
            "enabled": True,
            "resume_from": None,
            "backup_dir": None,
        }

        baseline = name == "baseline"
        model = experiment.get("model_name") if baseline else experiment["student_model_name"]
        assert model == "shufflenet_v2_x0_5"

        if not baseline:
            assert experiment["kd_type"] == "feature_based"
            checkpoint = root / experiment["teacher_checkpoint_path"]
            assert checkpoint.is_file(), f"Teacher checkpoint eksik: {checkpoint}"
            expected = experiment.get("teacher_checkpoint_sha256")
            if expected:
                digest = hashlib.sha256()
                with checkpoint.open("rb") as stream:
                    for block in iter(lambda: stream.read(1024 * 1024), b""):
                        digest.update(block)
                assert digest.hexdigest() == expected, "Teacher checkpoint hash uyuşmuyor."

        job_id = "replfeat_" + name + "_s" + str(seed)
        metadata = {
            "job_id": job_id,
            "stage": "baseline" if baseline else "knowledge_distillation",
            "dataset": experiment["dataset_name"],
            "model": model,
            "seed": seed,
            "gpu_requested": "auto",
            "dry_run": False,
            "model_role": "student",
            "architecture_family": "cnn",
            "training_method": "baseline" if baseline else "single_teacher_kd",
        }
        if not baseline:
            metadata.update({
                "student_model": model,
                "teacher_model": experiment["teacher_model_name"],
                "teacher_run_id": experiment["teacher_run_id"],
                "kd_type": "feature_based",
            })

        script = "train_baseline.py" if baseline else "train_kd.py"
        prepared.append((job_id, config, metadata, script))

# Bütün kaynak kontrolleri bittikten sonra kuyruğu düzenle.
status = runner.get_queue_worker_status()
if status.get("process_alive"):
    runner.stop_queue_worker()
    if runner.get_queue_worker_status().get("process_alive"):
        raise SystemExit("Kuyruk işleyicisi durmadı; deney eklenmedi.")

settings_path = runner.SETTINGS_PATH
settings = runner.load_dashboard_settings()
settings["max_parallel_jobs"] = 2
temporary = settings_path.with_suffix(".tmp")
temporary.write_text(json.dumps(settings, indent=2), encoding="utf-8")
temporary.replace(settings_path)

for job_id, config, metadata, script in prepared:
    if (root / "runs/jobs" / f"{job_id}.json").exists():
        print("ZATEN KAYITLI:", job_id)
        continue
    snapshot = root / "runs/configs" / f"{job_id}.json"
    if snapshot.exists():
        assert json.loads(snapshot.read_text(encoding="utf-8")) == config, \
            f"Mevcut config farklı; üzerine yazılmadı: {snapshot}"
    else:
        runner.save_job_config_snapshot(config, job_id)
    command = [
        sys.executable, "-u", f"src/training/{script}",
        "--config", snapshot.relative_to(root).as_posix(),
    ]
    runner.enqueue_job(command, metadata)
    print("KUYRUĞA EKLENDİ:", job_id)

print(runner.start_queue_worker().get("message", "İşleyici başlatma isteği gönderildi."))
print("Plan: 9 deney; GPU başına 1, toplam 2 eşzamanlı eğitim.")
print("Loglar: runs/logs/ — Streamlit: Deneyler sayfası")
PY
```

Streamlit kapalıysa, **ayrı bir terminalde** aç:

```bash
cd "$HOME/ali_altunoglu/MasterThesis"
"$HOME/ali_altunoglu/miniforge3/envs/masterthesis/bin/python" \
  -m streamlit run app/streamlit_app.py
```

KTÜ’de komutu çalıştırmadım; kaynak dosyalar bulunamazsa eğitim eklemeden durur. Windows’un kapanması veya WSL’nin durması eğitimleri keser.

---

### Kullanıcı — `2026-11-13 20:26:33`

Neden bu kadar uzun komut verdin ben kısa bir komut girerek başlatabileyim

---

### Codex — `2026-11-13 20:26:59`

Haklısın; bu uzun blok projede bir script olmalıydı. Bir kez kopyalayıp sonrasında tek kısa komutla çalıştırabileceğin dosyayı hazırlayacağım. Eğitim başlatmayacağım.

---

### Codex — `2026-11-13 20:27:29`

Dosyada mevcut kuyruk işleyicisini kullanacağım. Test odaklı geliştirme yaklaşımıyla 9 koşunun hazırlanmasını, eksik dosyada durmasını ve tekrar çalıştırıldığında kopya deney oluşturmamasını kontrol edeceğim.

---

### Codex — `2026-11-13 20:29:28`

Haklısın. Artık dosyayı hazırladım: [queue_replications.py](C:/Users/alial/Desktop/Projeler/MasterThesis/reports/replication_launcher/queue_replications.py)

**Bir kez** bu dosyayı KTÜ’deki `~/ali_altunoglu/MasterThesis` klasörüne kopyala. Ardından proje klasöründe, `masterthesis` ortamı açıkken yalnızca:

```bash
python queue_replications.py
```

**9 deneyi kuyruğa alır; GPU başına 1 eğitim başlatır.** Takibini Streamlit’ten yapabilirsin. Tekrar çalıştırmak kopya deney oluşturmaz.

Üç otomatik test geçti; KTÜ’de gerçek eğitim başlatmadım. Dosya henüz GitHub’a gönderilmedi.

---

### Kullanıcı — `2026-11-13 20:32:44`

deneyleri nerede göreceğim

---

### Codex — `2026-11-13 20:32:47`

**KTÜ’de çalışan Streamlit uygulamasının “Deneyler” sayfasında** göreceksin.

- **Kuyrukta / Çalışıyor:** Deneyler sayfası
- **Tamamlanan metrikler ve grafikler:** Sonuçlar sayfası

Yeni kayıtların job ID’leri `replfeat_` ile başlayacak; örneğin `replfeat_regnet_feature_s42`.

Bunlar ancak `python queue_replications.py` komutunu çalıştırdıktan sonra oluşur. Kendi bilgisayarındaki Streamlit’e otomatik gelmez; tamamlandığında sonuçları yine taşıyacağız.

---

### Kullanıcı — `2026-11-13 20:33:05`

Streamlit arayüzünü çalıştırıyor mu bu script

---

### Codex — `2026-11-13 20:33:09`

Hayır. Script yalnızca **9 deneyi kuyruğa ekler ve kuyruk işleyicisini başlatır**; Streamlit’i açmaz.

Arayüz için KTÜ’de, proje klasöründe ve `masterthesis` ortamında ayrı terminalde çalıştır:

```bash
python -m streamlit run app/streamlit_app.py
```

Ardından tarayıcıdan `http://localhost:8501` adresini aç.

Streamlit kapansa da kuyruk işleyicisi ve eğitimler WSL çalıştığı sürece devam eder.

---

### Kullanıcı — `2026-11-17 00:13:38`

Galiba başlattığımız eğitimler bitti şimdi ne yapacağız ?

---

### Codex — `2026-11-17 00:13:43`

Şimdi önce **9 deneyin gerçekten tamamlandığını** doğrulayacağız. Sonra sonuçları topluca taşıyıp seed’ler arasında karşılaştıracağız.

KTÜ’de Streamlit → **Deneyler** sayfasında `replfeat_` ile başlayan kayıtları kontrol et. Ya da proje klasöründe şu komutu çalıştır:

```bash
python - <<'PY'
import json
from pathlib import Path

files = sorted(Path("runs/jobs").glob("replfeat_*.json"))
print(f"Bulunan deney: {len(files)}/9")
for path in files:
    job = json.loads(path.read_text())
    print(job["job_id"], "|", job["status"], "|", job.get("mlflow_run_id", ""))
PY
```

**Çıktıyı gönder.** Hepsi tamamlandıysa sıradaki işlem:

1. Dokuz sonucu tek seferde paketlemek ve buraya taşımak.
2. Baseline / RegNet feature KD / ResNet feature KD için **ortalama ± standart sapma** hesaplamak.
3. Her seed’de KD’nin baseline’a katkısını karşılaştırmak.
4. Validation bulgularına göre multi-teacher eğitimine geçmeye karar vermek.

Henüz yeni eğitim başlatmayalım. Sunucu durumunu doğrudan görmüyorum; şu anda tamamlandıklarını doğrulamadım.

---

### Kullanıcı — `2026-11-17 00:14:37`

replfeat_baseline_s123 | finished | e275625813154eb2ac14caca6b3e4cf1\
replfeat_baseline_s2026 | finished | dae58b2044964c988e473712d1218cf5\
replfeat_baseline_s42 | finished | 15e6bb2ef2ef47658e5333db05831553\
replfeat_regnet_feature_s123 | finished | 77f176b2338845728e3b8da0876d44e1\
replfeat_regnet_feature_s2026 | finished | de2519606f8247188d0232419ca11a9a\
replfeat_regnet_feature_s42 | finished | 870f35aa187f4525a587fb9211eee8ac\
replfeat_resnet_feature_s123 | finished | 6551ca9f1b26403ca4c0139ffeca548b\
replfeat_resnet_feature_s2026 | finished | e102f8a8b46c40eb96325ccfd0ed69c5\
replfeat_resnet_feature_s42 | finished | 986a3518dcb2469cb79f9634c161cb70\
(masterthesis) windows@DESKTOP-211C3QD:\~/ali_altunoglu/MasterThesis$

hepsi bitmiş. Şimdi ne yapacağız

---

### Codex — `2026-11-17 00:15:03`

Evet, kayıt durumlarına göre **9 deneyin tamamı bitmiş**. Şimdi hepsini **tek dosyada paketleyip buraya taşıyacağız**; ardından üç seed’in sonuçlarını karşılaştıracağım.

KTÜ’de mevcut terminaline bu bloğu yapıştır:

```bash
python - <<'PY'
import sys, json, tarfile
from pathlib import Path
from datetime import datetime

root = Path.cwd()
sys.path[:0] = [str(root), str(root / "src"), str(root / "app")]
from app.run_transfer import prepare_run_transfer

jobs = [
    json.loads((root / "runs/jobs" / f"replfeat_{kind}_s{seed}.json").read_text())
    for kind in ("baseline", "regnet_feature", "resnet_feature")
    for seed in (42, 123, 2026)
]
if any(job["status"] != "finished" or job.get("dry_run") for job in jobs):
    raise SystemExit("Tamamlanmamış veya dry-run kayıt var; işlem durduruldu.")

folders = [Path(prepare_run_transfer(root, job)["folder"]) for job in jobs]
output = root / "runs" / f"replication_results_{datetime.now():%Y%m%d_%H%M%S}.tar"
with tarfile.open(output, "x") as archive:
    for folder in folders:
        archive.add(folder, arcname=folder.name)

print("9 deney paketlendi. TAŞINACAK DOSYA:", output)
PY
```

Çıktıda gösterilen **tek `.tar` dosyasını** RustDesk üzerinden kendi bilgisayarına kopyala ve konumunu söyle.

Sonrasında baseline ile iki feature KD yönteminin **ortalama ± standart sapmasını ve her seed’deki kazanımını** çıkaracağız. Multi-teacher eğitimine bu analize göre karar vereceğiz.

Şimdilik KTÜ’deki sonuçları silme. `finished` durumlarını gördük; epoch ve metrik tutarlılığını paketler geldikten sonra ayrıca kontrol edeceğim.

---

### Kullanıcı — `2026-11-17 00:19:35`

# Files mentioned by the user:

## replication_results_20261117_001619.tar: C:/Users/alial/Desktop/replication_results_20261117_001619.tar

## My request:
Sonuçlar bu şekilde

---

### Codex — `2026-11-17 00:19:38`

Paketteki 9 deneyi kontrol edip baseline ile iki feature KD yöntemini seed bazında karşılaştıracağım. Dosyaları projeye aktarmadan, arşiv üzerinden okuyacağım.

---

### Codex — `2026-11-17 00:20:45`

**Sonuçlar olumlu: ResNet50 ile feature-based KD, üç seed’in tamamında student baseline’ı geçiyor.** RegNet de ortalamada katkı sağlıyor, ancak daha değişken.

[Gönderdiğin arşivdeki](C:/Users/alial/Desktop/replication_results_20261117_001619.tar) 9 koşuyu, eğitim geçmişlerini ve sınıf bazlı sonuçlarını kontrol ettim.

## Üç seed’in karşılaştırması

Değerler **ortalama ± örneklem standart sapması**, yüzde ölçeğinde:

| Eğitim | Validation Macro-F1 | Test Macro-F1 | Test Accuracy |
|---|---:|---:|---:|
| ShuffleNet baseline | 90,83 ± 0,44 | 90,71 ± 0,64 | 92,11 ± 0,28 |
| RegNet → ShuffleNet Feature KD | 91,81 ± 0,22 | 91,57 ± 0,54 | 93,01 ± 0,56 |
| **ResNet50 → ShuffleNet Feature KD** | **91,99 ± 0,38** | **92,26 ± 0,39** | **93,68 ± 0,31** |

**Validation ortalamasına göre öncelikli yöntem ResNet50 feature KD.** Test ortalaması da aynı yönde; seçimi test sonucuna dayanarak yapmamız gerekmiyor.

## Her seed’de iyileşme var mı?

| Seed | Baseline test F1 | RegNet KD test F1 | Kazanım* | ResNet KD test F1 | Kazanım* |
|---|---:|---:|---:|---:|---:|
| 42 | 90,72 | 92,19 | +1,47 | 92,35 | +1,64 |
| 123 | 91,34 | 91,19 | **−0,16** | 92,59 | +1,25 |
| 2026 | 90,06 | 91,34 | +1,28 | 91,82 | +1,76 |

\* Aynı seed’deki baseline’a göre yüzde puan farkı.

- **ResNet:** Testte 3/3 seed’de iyileşme; ortalama eşleştirilmiş kazanım **+1,55 ± 0,27 puan**.
- **RegNet:** Testte 2/3 seed’de iyileşme; ortalama kazanım **+0,86 ± 0,89 puan**.
- Validation’da iki KD yöntemi de **üç seed’in tamamında baseline üzerinde**.

Hocanızın istediği şekilde, **RegNet’in seed 123’teki negatif aktarımını açıkça raporlamalıyız**. Sonucu gizlemiyoruz; KD’nin her koşulda faydalı olmadığını gösteriyor.

## Uç cihaz hedefimiz açısından

Student tüm koşularda **347.942 parametre** olarak kalıyor. KD sonuçlarında öğrenci maliyeti yaklaşık **39,47 milyon MACs / 78,93 milyon tahmini FLOPs**.

ResNet KD’nin sınıf bazlı ortalama F1’i, altı sınıfın tamamında baseline’ın üzerinde. En zor sınıf `complex` için:

**%76,03 → %78,79: +2,76 yüzde puan.**

Yani bulgumuz şu: **Öğrenci mimarisini büyütmeden doğruluğu artırabiliyoruz.** Ancak gerçek uç cihaz hızı, bellek ve enerji avantajını henüz bu sonuçlarla ölçmüş değiliz.

## Koşular karşılaştırılabilir mi?

Bu yeni grupta doğruladığım noktalar:

- Aynı dataset revision, split fingerprint ve sınıf eşlemesi.
- Aynı kaynak commit’i ve kütüphane sürümleri.
- Seed dışında ortak eğitim protokolü aynı.
- Bütün koşularda `num_workers=0`, pretrained ve augmentation açık.
- Dokuz metadata kaydı `FINISHED`.
- ZIP/checkpoint bütünlük kontrolleri başarılı.
- Epoch geçmişleri, en iyi validation skorları ve test sınıf metrikleri tutarlı.
- Erken biten koşular patience `7` ile uyumlu.

**Bu grup, önceki tek-seed karşılaştırmasından daha temiz ve güçlü bir kanıt.** Yine de üç seed, “istatistiksel anlamlılık kesin kanıtlandı” demek için yeterli gerekçe değildir.

## Şimdi ne eğitelim?

**Sıradaki kontrollü adım: 3 multi-teacher feature KD koşusu.**

| Student | Teacher’lar | Ağırlıklandırma | Seed’ler |
|---|---|---|---|
| ShuffleNet-V2 ×0.5 | ResNet50 + RegNet-Y-8GF | Uniform: 0,5 / 0,5 | 42, 123, 2026 |

Split ve ortak eğitim ayarlarını değiştirmeden şu soruyu sınayacağız:

> İki teacher birlikte, validation’da öne çıkan ResNet50 single-teacher KD’den daha fazla katkı sağlıyor mu?

Şimdilik DenseNet’i, farklı aggregation yöntemlerini ve pruning’i bu deneye karıştırmayalım; böylece farkın **teacher sayısından** gelip gelmediğini değerlendirebiliriz.

Arşivi yalnızca okuyarak analiz ettim; MLflow’a aktarmadım veya yeni eğitim başlatmadım. Sonuçlar sabit bir split ve sabit teacher checkpointleri üzerindeki student seed değişkenliğini gösteriyor; farklı veri bölmelerine genellenebilirliği henüz doğrulamıyor.

---

### Kullanıcı — `2026-11-17 00:23:07`

Önceki sonuçların hepsini kaydediyoruz değil mi ? İleride nereden nereye geldik diye bakacağımız zaman elimizde veriler olsun proje klasöründe belli bir düzende tarihsel açıdanda saklansın. Şimdi ne eğitelim kısmında daha fazla modelde verebilirsin. Ekran kartı 5080 2 tane zaten ileride eğitilecekler varsa planlanan verelim hepsini

---

### Codex — `2026-11-17 00:23:16`

Önce eski ve yeni sonuçların nerede saklandığını kontrol edeceğim. Sonra kaynak paketleri değiştirmeden tarihli bir arşiv ve sonuç özeti oluşturacağım. Eğitim planını da iki GPU’yu kullanacak şekilde genişleteceğim; ama destek ve checkpoint kontrolleri yapılmadan yeni koşu başlatmayacağım.

---

### Codex — `2026-11-17 00:24:20`

Önemli bir ayrım var: Son 19 KTÜ deneyi elimizde, fakat bütün eski çalışmalar henüz tek bir tarihsel arşivde toplanmış değil. Eski Windows kopyasında da sonuç ve checkpointler var. Önce doğruladığımız 10 ilk koşuyu ve 9 tekrarı ayrı tarihsel gruplar olarak saklayacağım; eski çalışmaları bunlarla karıştırmadan işaretleyeceğim.

---

### Codex — `2026-11-17 00:27:18`

**Evet, düşük çıkanlar dahil bütün sonuçları koruyacağız.** Ama “hepsi zaten tek yerde düzenli arşivlenmişti” demem doğru olmaz. Bu düzeni şimdi oluşturmaya başladım.

## Sonuçları nasıl sakladım?

Yerel WSL projesinde şu arşivi oluşturdum:

```text
~/projects/MasterThesis/experiment_archive/
└── 2026-11-17/
    ├── pilot_10_runs/
    ├── replication_results_20261117_001619.tar
    ├── manifest.json
    ├── ANALYSIS.md
    └── NEXT_EXPERIMENTS_PROPOSED.md
```

- **İlk 10 koşu ve yeni 9 tekrar ayrı gruplarda saklanıyor.**
- Kaynak paketleri silmedim veya taşımadım; kopyaladım.
- **21 kaynak dosyanın SHA256 değerlerini doğruladım.**
- Kaynak MLflow kimlikleri, run adları, seed’ler ve sonuçlar manifestte kayıtlı.
- Yeni koşular eskilerin üzerine yazılmayacak.
- Arşiv tarihi ile eğitim tarihi ayrı tutuluyor.

[Arşiv açıklaması](//wsl.localhost/Ubuntu-26.04/home/alialtunoglu/projects/MasterThesis/experiment_archive/README.md) · [Sonuç analizi](//wsl.localhost/Ubuntu-26.04/home/alialtunoglu/projects/MasterThesis/experiment_archive/2026-11-17/ANALYSIS.md)

**Kapsam sınırı:** Eski Windows projesindeki diğer dataset/model çalışmalarının tamamı henüz bu arşivle birleştirilmedi. Onları değiştirmedim. Ayrıca bu student paketleri teacher ağırlıklarının bağımsız yedeği değil; KTÜ’deki teacher checkpointlerini de korumalıyız.

## Daha geniş eğitim planı

İki GPU varken yalnızca üç multi-teacher koşusuyla sınırlı kalmamız gerekmiyor. **42 yeni koşuluk, karşılaştırılabilir bir matris** öneriyorum:

| Aşama | Student | Yapılacak karşılaştırma | Yeni koşu |
|---|---|---|---:|
| A1 | ShuffleNet ×0.5 | ResNet50 + RegNet feature multi-KD | 3 |
| A2 | ShuffleNet ×0.5 | ResNet50 + DenseNet, RegNet + DenseNet, üç teacher birlikte feature multi-KD | 9 |
| B | ShuffleNet ×0.5 | ResNet50 ile logit KD ve relation KD | 6 |
| C1 | **MicroNet-M0** | Baseline, ResNet feature KD, RegNet feature KD, ResNet+RegNet feature multi-KD | 12 |
| C2 | **MobileNetV3-Small** | Baseline, ResNet feature KD, RegNet feature KD, ResNet+RegNet feature multi-KD | 12 |
| **Toplam** | | | **42** |

Her karşılaştırmada **42, 123 ve 2026 seed’leri** kullanılacak. Mevcut 9 kontrollü koşuyu yeniden çalıştırmayacağız.

### Bu matris bize ne kazandıracak?

- **Teacher sayısı:** İki veya üç teacher, single-teacher’dan daha iyi mi?
- **Teacher kombinasyonu:** Tek başına daha zayıf görünen DenseNet, diğer teacher’ları tamamlayabiliyor mu?
- **KD yöntemi:** Feature KD’nin avantajı üç seed’de logit/relation karşısında korunuyor mu?
- **Student mimarisi:** Kazanım sadece ShuffleNet’e özgü mü, MicroNet ve MobileNet’te de görülüyor mu?

MicroNet ve MobileNet’i “ShuffleNet’ten daha küçük” oldukları için seçmiyoruz:

| Student | Altı sınıflı modelde parametre |
|---|---:|
| ShuffleNet ×0.5 | 347.942 |
| MicroNet-M0 | yaklaşık 380.436 |
| MobileNetV3-Small | yaklaşık 1.524.006 |

Bunlar **farklı hafif mimari ve kapasite düzeylerinde KD’nin etkisini** incelememizi sağlayacak. Daha sonra pruning/quantization çalışmaları için de referans oluşturacak.

## Sunucuya nasıl vereceğiz?

**42 kaydı bir kerede kuyruğa verebiliriz; aynı anda 42 eğitim çalıştırmayacağız.** Mevcut sistem GPU başına bir, toplam iki koşu çalıştırır ve bitenlerin yerine sıradakini alır.

Önce yeni model/strateji çiftlerinin kısa dry-run kontrolleri yapılmalı. Özellikle üç teacher’lı feature KD’nin belleği ölçülmeden batch size’ı değiştirmeyeceğiz. Başlangıç sırası **A1 → A2 → B → C1/C2** olacak.

[42 koşuluk önerilen deney matrisi](//wsl.localhost/Ubuntu-26.04/home/alialtunoglu/projects/MasterThesis/experiment_archive/2026-11-17/NEXT_EXPERIMENTS_PROPOSED.md) dosyasına ayrıntıları kaydettim. **Bu kapsamı onaylarsan tek kısa komutla kuyruğa alınacak başlatıcıyı hazırlayalım.**

Henüz yeni eğitim veya kuyruk kaydı oluşturmadım. Arşiv aynı diskte olduğundan bağımsız yedek sayılmaz; KTÜ kopyalarını şimdilik silmeyelim.

---

### Kullanıcı — `2026-11-17 00:27:49`

Onaylıyorum

---

### Codex — `2026-11-17 00:27:51`

Onayladığın 42 koşuluk plan için tek komutluk başlatıcıyı hazırlıyorum. Önce model, feature ve kuyruk arayüzlerini kontrol edeceğim. Başlatıcı mevcut sonuçları koruyacak; gerekli ön kontroller geçmeden eğitimleri başlatmayacak.

---

### Codex — `2026-11-17 00:30:06`

İşleyiş şöyle olacak: Tek komut, 14 farklı model/strateji düzeni için dry-run kayıtlarını kuyruğa alacak. Hepsi başarılı olursa 42 gerçek koşuyu ekleyecek; bir ön kontrol başarısız olursa gerçek eğitimler başlamayacak. Ön kontroller Streamlit’te de görünecek. Bu başlatma akışını ve testlerini ayrı dosyalarda tutuyorum; mevcut eğitim koduna dokunmayacağım.

---

### Codex — `2026-11-17 00:34:33`

42 koşunun dağılımı ve 14 ön kontrol senaryosu testlerden geçti. Geçici test klasöründe, başarısız dry-run’ın gerçek koşuları engellediğini ve tekrar çağrının kopya kayıt oluşturmadığını da doğruladım. Şimdi planı gerçek paketlerdeki ayarlarla şema kontrolünden geçiriyorum; GPU eğitimi başlatmıyorum.

---

### Codex — `2026-11-17 00:38:19`

Doğrulamalar tamamlandı: WSL’de başlatıcıya ait 8 test ve mevcut projenin 313 testi geçti. Gerçek sonuç paketlerinden üretilen 42 config de şema kontrolünden geçti. KTÜ’deki GPU/bellek uyumu henüz denenmedi; bunun kontrolü, komutu çalıştırdığında yapılacak 14 dry-run’a bırakıldı.

---

### Codex — `2026-11-17 00:38:27`

Hazır: [start_kd42.py](C:/Users/alial/Desktop/Projeler/MasterThesis/reports/kd42_launcher/start_kd42.py)

Dosyayı KTÜ’de **`~/ali_altunoglu/MasterThesis/`** klasörüne kopyala. Proje klasöründe, `masterthesis` ortamı açıkken:

```bash
python start_kd42.py
```

Başlatıcı:

- Önce **14 dry-run** çalıştırır.
- Hepsi başarılıysa **42 gerçek eğitimi** kuyruğa ekler.
- GPU başına **1**, toplam **2 eğitim** çalıştırır.
- Eski sonuçları korur; tekrar çalıştırıldığında kopya deney eklemez.

Streamlit → **Deneyler** sayfasında `kd42v1_` kayıtlarını göreceksin. Streamlit’i ayrıca açmalısın.

Başlatıcıya ait 8 test ve projenin 313 testi geçti. KTÜ’de eğitim başlatmadım; gerçek GPU/bellek kontrolleri komutu çalıştırınca yapılacak.

---

### Kullanıcı — `2026-11-17 00:39:57`

(masterthesis) windows@DESKTOP-211C3QD:\~/ali_altunoglu/MasterThesis$ python start_kd42.py\
Başlatıcı PID: 82784\
14 ön kontrol → başarılıysa 42 eğitim.\
Log: /home/windows/ali_altunoglu/MasterThesis/runs/plans/kd42v1/launcher.log\
GPU başına 1 eğitim. Streamlit ayrıca açılmalıdır. Windows/WSL kapanırsa süreçler durur.\
(masterthesis) windows@DESKTOP-211C3QD:\~/ali_altunoglu/MasterThesis$

Bu şekilde çıktı verdi

---

### Codex — `2026-11-17 00:40:00`

Bu çıktı, **başlatıcının arka plana gönderildiğini** gösteriyor; ön kontrollerin başladığını veya geçtiğini henüz doğrulamıyor.

Şimdi şu kısa komutla ilerlemeyi izle:

```bash
tail -f runs/plans/kd42v1/launcher.log
```

14 ön kontrol geçerse logda şunu göreceksin:

```text
14 ÖN KONTROL BAŞARILI. 42 gerçek koşu kuyruğa alındı.
```

`DURDURULDU` veya hata çıkarsa çıktıyı gönder. `Ctrl+C` yalnızca log izlemeyi kapatır; eğitimleri durdurmaz.

Scripti tekrar çalıştırmana gerek yok; henüz gerçek koşuların başladığını doğrulamadık.

---

### Kullanıcı — `2026-11-24 22:58:24`

Koşular bitti ne yapacağım

---

### Codex — `2026-11-24 22:58:33`

Önce **42 gerçek koşunun tamamlandığını** doğrulayalım; 14 dry-run’ı sonuç sayısına katmayacağız.

KTÜ’de proje klasöründe çalıştır:

```bash
python - <<'PY'
import json
from pathlib import Path
from collections import Counter

jobs = [json.loads(p.read_text()) for p in Path("runs/jobs").glob("kd42v1_*.json")]
real = [j for j in jobs if not j.get("dry_run")]
print("Gerçek deney:", len(real), "/ 42")
print("Durumlar:", dict(Counter(j["status"] for j in real)))
for j in real:
    if j["status"] != "finished":
        print(j["job_id"], "|", j["status"])
if len(real) != 42:
    p = Path("runs/plans/kd42v1/state.json")
    print(p.read_text() if p.exists() else "Plan durum dosyası bulunamadı.")
PY
```

**Çıktıyı gönder.** Hepsi `finished` ise tek arşiv hazırlayıp buraya taşıyacağız. Ardından yeni studentları, KD türlerini ve multi-teacher kombinasyonlarını seed bazında karşılaştıracağım.

Şimdilik sonuçları silme veya yeni eğitim başlatma; sunucudaki tamamlanma durumunu henüz doğrulamadık.

---

### Kullanıcı — `2026-11-24 22:59:54`

Verilen çıktı:
'''Gerçek deney: 42 / 42\
Durumlar: {'finished': 42}
'''

---

### Codex — `2026-11-24 23:00:11`

**42 koşunun tamamı `finished` görünüyor.** Şimdi tek dosyada paketleyelim.

KTÜ’de aynı terminale yapıştır:

```bash
python - <<'PY'
import sys, json, tarfile
from pathlib import Path
from datetime import datetime

root = Path.cwd()
sys.path[:0] = [str(root), str(root/"src"), str(root/"app")]
from app.run_transfer import prepare_run_transfer

jobs = [json.loads(p.read_text()) for p in (root/"runs/jobs").glob("kd42v1_*.json")]
jobs = [j for j in jobs if not j.get("dry_run")]
if len(jobs) != 42 or any(j["status"] != "finished" for j in jobs):
    raise SystemExit("42 tamamlanmış gerçek deney bulunamadı; işlem durduruldu.")

folders = []
for i, job in enumerate(sorted(jobs, key=lambda j: j["job_id"]), 1):
    folders.append(Path(prepare_run_transfer(root, job)["folder"]))
    print(f"Paket doğrulandı: {i}/42", flush=True)

output = root/"runs"/f"kd42_results_{datetime.now():%Y%m%d_%H%M%S}.tar"
with tarfile.open(output, "x") as archive:
    for folder in folders:
        archive.add(folder, arcname=folder.name)
print("TAŞINACAK DOSYA:", output)
PY
```

Sonunda gösterilen **`kd42_results_....tar` dosyasını** kendi bilgisayarına kopyalayıp konumunu gönder. Baseline, single-KD ve multi-KD sonuçlarını karşılaştıracağız.

Bu işlem kaynak sonuçları silmez. `finished` durumları doğrulandı; metrik ve epoch tutarlılığını arşiv geldiğinde ayrıca inceleyeceğim.

---

### Kullanıcı — `2026-11-24 23:01:17`

TAŞINACAK DOSYA: /home/windows/ali_altunoglu/MasterThesis/runs/kd42_results_20261124_230051.tar

Çıktı bu şekilde canım

---

### Codex — `2026-11-24 23:01:20`

Tamam canım, paketleme tamamlanmış. Şimdi RustDesk üzerinden şu **tek dosyayı** kendi bilgisayarının masaüstüne kopyala:

```text
/home/windows/ali_altunoglu/MasterThesis/runs/kd42_results_20261124_230051.tar
```

KTÜ’de Windows Dosya Gezgini üzerinden ulaşmak için:

```text
\\wsl.localhost\Ubuntu\home\windows\ali_altunoglu\MasterThesis\runs
```

Dağıtım adı `Ubuntu` değilse soldaki **Linux** bölümünden açabilirsin.

Kopyalayınca buraya dosyayı ekle veya yerel konumunu söyle; 42 koşunun karşılaştırmalı analizine geçelim.

KTÜ’deki dosyaları henüz silme; yerel kopyanın bütünlüğünü ayrıca doğrulayacağım.

---

### Kullanıcı — `2026-11-24 23:19:41`

# Files mentioned by the user:

## kd42_results_20261124_230051.tar: C:/Users/alial/Desktop/kd42_results_20261124_230051.tar

## My request:
Dosya paylaştığım şekilde. Proje içerisine taşıyabilirsin. Sonuçları incele

---

### Codex — `2026-11-24 23:19:48`

Dosyayı proje içindeki tarihli arşive kopyalayıp bütünlüğünü doğrulayacağım. Ardından 42 koşuyu önceki ShuffleNet baseline ve single-teacher tekrarlarıyla karşılaştırıp sonuçları bir Markdown raporuna kaydedeceğim. Masaüstündeki aslı koruyacağım; eğitim başlatmayacağım.

---

### Codex — `2026-11-24 23:21:58`

Dosya tarihli arşive kopyalandı. Tablo analizi kılavuzuna bu oturumda erişilemiyor; CSV ve metadatayı Python’un standart araçlarıyla okuyorum. Metriklerin yanında dosya hash’lerini, epoch geçmişlerini ve aynı seed’deki baseline’a göre farkları da kontrol ediyorum.

---

### Codex — `2026-11-24 23:24:33`

İlk önemli bulgu: MobileNetV3-Small’da iki teacher’lı feature KD, üç seed’de de baseline’ın üzerinde. MicroNet’te ise ortalama test Macro-F1 artmıyor. ShuffleNet’te teacher sayısını artırmak da single-teacher sonucunu otomatik olarak geçirmemiş. Raporda bu farkları validation ve test sonuçlarını ayrı tutarak göstereceğim.

---

### Codex — `2026-11-24 23:27:43`

**Sonuçları WSL projesine arşivledim ve karşılaştırmalı raporu hazırladım.** En önemli bulgu: **MobileNetV3-Small’da multi-teacher KD faydalı; MicroNet’te aynı yaklaşım ortalama test başarısını artırmıyor.**

[Karşılaştırmalı sonuç raporunu aç](//wsl.localhost/Ubuntu-26.04/home/alialtunoglu/projects/MasterThesis/experiment_archive/2026-11-24/KD42_RESULTS_ANALYSIS.md)

Raporda 42 yeni koşu, önceki 9 kontrollü tekrarla birlikte incelendi: **17 deney düzeni × 3 seed = 51 koşu**. İlk 10 pilot, istatistiklere karıştırılmadan korunuyor.

## 1. MobileNetV3-Small: güçlü olumlu sonuç

Ortalama ± örneklem standart sapması:

| Yöntem | Validation Macro-F1 (%) | Test Macro-F1 (%) | Test Accuracy (%) |
|---|---:|---:|---:|
| Baseline | 93,11 ± 0,45 | 92,56 ± 1,25 | 93,95 ± 0,99 |
| ResNet50 feature KD | 94,25 ± 0,26 | 93,79 ± 0,28 | 95,13 ± 0,10 |
| RegNet feature KD | 94,47 ± 0,35 | 93,42 ± 0,52 | 94,92 ± 0,53 |
| **ResNet50 + RegNet feature KD** | **94,60 ± 0,02** | **94,19 ± 0,40** | **95,42 ± 0,19** |

Multi-teacher düzeni:

- Baseline’ı **üç seed’in tamamında** test Macro-F1 açısından geçiyor.
- Ortalama eşleştirilmiş kazanım **+1,63 yüzde puan**.
- Student **1.524.006 parametre** olarak kalıyor; inference sırasında teacher gerekmiyor.
- İncelenen düzenler arasında **validation ortalaması en yüksek seçenek**.

Ancak en iyi single-teacher validation ortalamasıyla fark yalnızca **0,14 puan**. Üç seed ile kesin üstünlük veya istatistiksel anlamlılık iddia etmiyoruz.

## 2. ShuffleNet: daha fazla teacher her zaman daha iyi değil

| Yöntem | Test Macro-F1 (%) |
|---|---:|
| Baseline | 90,71 ± 0,64 |
| **ResNet50 feature KD** | **92,26 ± 0,39** |
| ResNet50 + RegNet feature KD | 91,94 ± 0,86 |
| Üç teacher feature KD | 91,74 ± 0,14 |
| ResNet50 logit KD | 90,08 ± 0,50 |
| ResNet50 relation KD | 90,89 ± 0,81 |

Multi-teacher koşuları baseline üzerinde, fakat **test ortalamasında ResNet single-teacher sonucunu geçmiyor.**

Buradaki önemli ayrım: **validation ortalamasında üç teacher önde**, testte single ResNet daha yüksek. Test sonucuna bakarak seçim kuralını değiştirmemeliyiz.

Logit KD ise bu ayarlarla **üç seed’in tamamında test başarısını düşürmüş**.

## 3. MicroNet: negatif sonuçları özellikle raporlamalıyız

| Yöntem | Test Macro-F1 (%) |
|---|---:|
| **Baseline** | **87,59 ± 0,71** |
| ResNet50 feature KD | 86,91 ± 0,64 |
| RegNet feature KD | 86,51 ± 0,79 |
| ResNet50 + RegNet feature KD | 87,29 ± 0,74 |

Hiçbir KD düzeni ortalama test Macro-F1’de baseline’ı geçmiyor. Multi-teacher’da `complex` sınıfının ortalama F1’i **%74,31’den %69,66’ya düşmüş**.

Bu sonuçları silmiyoruz. Çalışmanın dürüst ve önemli bulgusu şu:

> KD’nin etkisi student mimarisine ve teacher kombinasyonuna bağlı; multi-teacher her zaman single-teacher’dan üstün değil.

## Arşiv ve doğrulama

Yeni paket şu konumda:

```text
~/projects/MasterThesis/experiment_archive/2026-11-24/
```

Kaynak/kopya SHA256 eşleşti. Paketlerin checkpoint/artifact hash’leri, epoch geçmişleri ve metrik tutarlılığı kontrolleri geçti. Tarihsel arşivde artık **61 ayrı run kaydı** korunuyor.

Masaüstündeki aslı silmedim. Henüz MLflow/Streamlit’e içe aktarma veya yeni eğitim yapmadım; gerçek uç cihaz hız/enerji ölçümleri de bu sonuçların kapsamında değil.

---

### Kullanıcı — `2026-11-24 23:28:41`

Peki şuan elde ettiğimiz sonuç nedir bundan sonra nasıl bir yol izleyeceğiz

---

### Codex — `2026-11-24 23:28:58`

**Şu an elde ettiğimiz sonuç: KD ile küçük bir modelin başarısını, inference modelini büyütmeden artırabildiğimizi gösterdik. Ancak bunun her öğrenci mimarisinde ve her KD yönteminde gerçekleşmediğini de gördük.**

## Elimizdeki ana sonuç

En güçlü adayımız **MobileNetV3-Small + ResNet50/RegNet multi-teacher feature KD**:

| Ölçüt | Student baseline | Student + multi-teacher KD |
|---|---:|---:|
| Test Macro-F1 | %92,56 ± 1,25 | **%94,19 ± 0,40** |
| Test Accuracy | %93,95 ± 0,99 | **%95,42 ± 0,19** |
| Student parametresi | 1.524.006 | **1.524.006 — değişmedi** |

Üç seed’in tamamında test Macro-F1 artmış. Validation ortalaması da yükseldiği için bu, yalnızca testte tesadüfen iyi görünen bir seçenek değil.

**Teacher’lar eğitim sırasında kullanılıyor; son kullanıcıya dağıtılacak model yalnızca student olacak.** Eğitim adapterlerini ve teacher’ları dağıtım modeline eklemeyeceğiz.

Diğer iki bulgumuz da önemli:

- **ShuffleNet:** ResNet50 feature KD başarılı; daha fazla teacher eklemek test sonucunu otomatik olarak iyileştirmiyor.
- **MicroNet:** Denediğimiz feature KD ayarları ortalama test Macro-F1’i artırmadı. Bu negatif sonucu açıkça raporlayacağız.

Dolayısıyla makalemizin iddiası “KD her modeli iyileştirir” değil:

> **Uygun teacher–student eşleşmesi ve distillation yöntemiyle, hafif bir student’ın başarımı artırılabilir; kazanım mimariye ve teacher kombinasyonuna bağlıdır.**

## Bundan sonra önerdiğim yol

### 1. Mevcut çalışmayı sabitleyelim

Önce tamamlanan sonuçları platforma içe aktarıp hocanıza sunulacak raporu güncelleyelim. Raporda:

- Teacher, student ve KD eşleşmeleri,
- Üç seed’in ortalama ve standart sapmaları,
- Baseline’a göre kazanımlar,
- Başarısız/negatif sonuçlar,
- Parametre ve hesaplama maliyetleri

birlikte yer almalı.

**Artık yeni modelleri gelişigüzel ekleyerek taramayı büyütmemizi önermiyorum.** Elimizde araştırma sorusunu tartışabileceğimiz kapsamlı bir deney matrisi var.

### 2. İki ana adayı daha güçlü doğrulayalım

İki farklı hedefi koruyalım:

| Hedef | Aday |
|---|---|
| Daha yüksek doğruluk | MobileNetV3-Small + iki teacher feature KD |
| Daha küçük model | ShuffleNet ×0.5 + ResNet50 feature KD |

Tekrar sayısını beşe çıkarmak istersek, önceden belirleyeceğimiz **iki yeni seed ile 12 ek koşu** yeterli:

- MobileNet: baseline, ResNet single, RegNet single, multi → **8 koşu**
- ShuffleNet: baseline, ResNet feature KD → **4 koşu**

Ayarları değiştirmeden çalıştırırız; yalnızca iyi çıkan seed’leri seçmeyiz. Bu, tekrar edilebilirlik kanıtını güçlendirir; **bağımsız dış veri doğrulamasının yerine geçmez.**

### 3. Asıl uç cihaz iddiasını ölçelim

Şu anda **doğruluk artışını gösterdik**, fakat “güçsüz cihazda hızlı ve verimli çalışıyor” kısmını henüz ölçmedik.

Sıradaki önemli mühendislik aşaması:

1. Student-only modeli dışa aktarmak.
2. Dışa aktarılan modelin tahminlerinin korunmasını doğrulamak.
3. Hedef cihazda gecikme, bellek ve model boyutunu ölçmek.
4. Sonrasında quantization; gerekiyorsa ayrı bir pruning aşaması uygulamak.

Böylece yalnızca “başarımı yükseldi” değil, **“şu cihazda şu maliyetle bu başarıma ulaştık”** diyebiliriz.

**Benim önerdiğim sıra: rapor ve platform kayıtları → kontrollü ek tekrarlar → gerçek cihaz ölçümü → quantization/pruning.** Henüz yeni eğitim başlatmadım; hangi uç cihazı hedeflediğimizi de belirlemedik.

---

### Kullanıcı — `2026-11-24 23:30:59`

Bence hemen cihazda çalıştırma aşamasına geçmeyelim ve şuan elde ettiğimiz sonuçlar nedir ? Hangi kombinasyonlarda başarı elde ettik nereden nereye geldi

---

### Codex — `2026-11-24 23:31:17`

**Cihaz aşamasına geçmiyoruz; şimdilik eğitim sonuçlarını netleştirelim.** Elimizdeki ana bulgu şu: **MobileNet ve ShuffleNet’te başarılı KD kombinasyonları bulduk. MicroNet’te ise denediğimiz ayarlar ortalama test Macro-F1’i yükseltmedi.**

Aşağıdaki değerler **42, 123 ve 2026 seed’lerinin ortalaması**. İlk tek-seed pilotlarını bu ortalamalara katmıyoruz. Farklar yüzde puan cinsinden.

## 1. MobileNetV3-Small: bütün KD kombinasyonlarında kazanım var

| Teacher / yöntem | Val Macro-F1 (%) | Test Macro-F1 (%) | Baseline’a göre test farkı |
|---|---:|---:|---:|
| **Baseline — KD yok** | **93,11** | **92,56** | — |
| ResNet50 — Feature KD | 94,25 | 93,79 | **+1,23** |
| RegNet-Y-8GF — Feature KD | 94,47 | 93,42 | **+0,86** |
| **ResNet50 + RegNet — Multi-teacher Feature KD** | **94,60** | **94,19** | **+1,63** |

**Nereden nereye geldik?**

- Test Macro-F1: **%92,56 → %94,19**
- Test Accuracy: **%93,95 → %95,42**
- Student parametresi: **1.524.006 → 1.524.006**, değişmedi.
- Üç KD kombinasyonu da **üç seed’in tamamında** test Macro-F1 açısından kendi baseline’ını geçti.

**Şu an en güçlü olumlu sonucumuz bu modelde.** Multi-teacher hem validation hem test ortalamasında önde. Ancak en iyi single-teacher’a göre validation farkı küçük: RegNet single ile arasında **0,14 puan** var; kesin üstünlük diye sunmamalıyız.

## 2. ShuffleNet ×0.5: feature KD başarılı, teacher sayısını artırmak her zaman avantajlı değil

| Teacher / yöntem | Val Macro-F1 (%) | Test Macro-F1 (%) | Baseline’a göre test farkı |
|---|---:|---:|---:|
| **Baseline — KD yok** | **90,83** | **90,71** | — |
| **ResNet50 — Feature KD** | **91,99** | **92,26** | **+1,55** |
| RegNet — Feature KD | 91,81 | 91,57 | **+0,86** |
| ResNet50 + RegNet — Multi Feature KD | 92,11 | 91,94 | **+1,23** |
| DenseNet201 + RegNet — Multi Feature KD | 92,19 | 91,86 | **+1,15** |
| Üç teacher — Multi Feature KD | **92,21** | 91,74 | **+1,04** |
| DenseNet201 + ResNet50 — Multi Feature KD | 91,64 | 91,65 | **+0,94** |
| ResNet50 — Relation KD | 91,13 | 90,89 | +0,19 |
| ResNet50 — Logit KD | 90,90 | 90,08 | **−0,63** |

**Nereden nereye geldik?**

ResNet50 feature KD ile:

- Test Macro-F1: **%90,71 → %92,26**
- Test Accuracy: **%92,11 → %93,68**
- Student parametresi: **347.942 → 347.942**, değişmedi.
- Test Macro-F1’de **üç seed’in tamamında** baseline üzerinde.

Dört multi-teacher kombinasyonu da testte **3/3 seed’de baseline’ı geçti**. Ancak **ortalama test sonucunda ResNet50 single-teacher feature KD’yi geçemediler.**

Burada seçim ayrımı önemli:

- **Validation ortalamasında:** Üç teacher’lı düzen en yüksek.
- **Test ortalamasında:** ResNet50 single feature KD en yüksek.

Dolayısıyla testte daha yüksek çıktı diye ResNet single’ı “validation kazananı” ilan etmiyoruz.

**Logit KD bu ayarlarla başarısız:** Üç seed’in tamamında test Macro-F1’i düşürdü. Relation KD’nin katkısı ise oldukça sınırlı.

## 3. MicroNet-M0: ortalama test başarısında kazanım elde edemedik

| Teacher / yöntem | Val Macro-F1 (%) | Test Macro-F1 (%) | Baseline’a göre test farkı |
|---|---:|---:|---:|
| **Baseline — KD yok** | **87,89** | **87,59** | — |
| ResNet50 — Feature KD | 88,21 | 86,91 | **−0,68** |
| RegNet — Feature KD | 87,87 | 86,51 | **−1,08** |
| ResNet50 + RegNet — Multi Feature KD | 88,43 | 87,29 | **−0,30** |

Multi-teacher validation’ı yükseltmiş olsa da bu artış test ortalamasına taşınmamış.

Özellikle `complex` sınıfında multi-teacher ile ortalama F1:

**%74,31 → %69,66**

Burada “KD başarılı oldu” diyemiyoruz. Hocanızın belirttiği gibi, **negatif sonucu açıkça vurgulayacağız.** Bunun nedeni henüz kanıtlanmış değil; “model küçük olduğu için öğrenemedi” gibi kesin bir açıklama yapamayız.

## Şu an çalışmamızın özeti

| Araştırma sorusu | Elde ettiğimiz cevap |
|---|---|
| Student büyümeden doğruluk artırılabiliyor mu? | **Evet:** MobileNet ve ShuffleNet’te gösterdik. |
| Multi-teacher faydalı mı? | **MobileNet’te olumlu; ShuffleNet’te baseline’a katkılı ama en iyi single’ı test ortalamasında geçmiyor.** |
| Daha fazla teacher her zaman daha iyi mi? | **Hayır.** |
| Her KD türü faydalı mı? | **Hayır:** ShuffleNet logit KD negatif, relation KD sınırlı. |
| Her hafif student fayda görüyor mu? | **Hayır:** MicroNet’te ortalama test kazanımı yok. |

**En net iki olumlu bulgumuz: MobileNet multi-teacher feature KD’de +1,63 puan; ShuffleNet ResNet50 feature KD’de +1,55 puan test Macro-F1 kazanımı.**

Bunlar üç seed ve sabit bir veri bölmesi üzerindeki bulgular; henüz istatistiksel anlamlılık veya farklı veri setlerine genellenebilirlik iddiası taşımıyor. Yeni eğitim ya da cihaz çalışması başlatmadım.

---

### Kullanıcı — `2026-12-10 22:50:25`

Şuan mevcut projenin son halini githuba atalım sonuçları vs'de atabiliyorsak atalım.

---

### Kullanıcı — `2026-12-10 22:52:07`

Şuan mevcut projenin son halini githuba atalım sonuçları vs'de atabiliyorsak atalım.

---

### Codex — `2026-12-10 22:52:10`

Önce hangi proje kopyasının güncel olduğunu ve Git’teki mevcut değişiklikleri kontrol edeceğim. Sonuç/checkpoint gibi büyük dosyaların depoya yanlışlıkla eklenmemesi için boyut ve ignore durumunu da inceleyip, güvenli olanları push etmeye hazırlanacağım.

---

### Codex — `2026-12-10 22:52:33`

Windows’taki açık klasör güncel kaynak değil; KTÜ/WSL geliştirme kopyası ayrı ve daha yeni görünüyor. Orada uygulama kodu, raporlar ve arşivlenmiş deneyler var; ayrıca bazı eski izlenen sonuçlarda silinmiş/değişmiş kayıtlar görünüyor. Bunları topluca commit etmeyeceğim; önce değişiklikleri kod, rapor/arşiv ve üretilmiş büyük ağırlıklar olarak ayırıp, GitHub’ın önündeki commit’i de kaybetmeden güvenli aktarım yolunu belirliyorum.

---

### Codex — `2026-12-10 22:53:50`

Sonuçların en büyük ham paketi yaklaşık 578 MB; bu dosya GitHub’ın tek dosya sınırını aşıyor. Checkpoint’leri ve ham paketleri Git’e koymak yerine, rapor/özet/manifest gibi küçük ve denetlenebilir sonuç dosyalarını ekleyeceğim; büyük arşivler yerelde korunacak. Şimdi değişiklik setinin testlerini çalıştırıp yalnızca kaynak, test, konfigürasyon, dokümantasyon ve küçük analiz çıktılarından commit hazırlayacağım.

---
