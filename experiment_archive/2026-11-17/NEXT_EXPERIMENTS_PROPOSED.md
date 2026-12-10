# Sonraki deney matrisi — öneri, henüz kuyruğa alınmadı

Amaç: single-teacher kazanımının multi-teacher ve farklı hafif student
mimarilerine taşınıp taşınmadığını ölçmek. Mevcut 9 tekrar korunur ve yeniden
çalıştırılmaz. Tüm yeni koşular seed 42/123/2026 ile, aynı sabit temiz splitte yapılır.
Teacher checkpointleri mevcut RegNet-Y-8GF, ResNet50, DenseNet201 ağırlıklarıdır;
student seed'i değişirken teacher yeniden eğitilmez. Model/ayar seçimi validation'dır.

| Öncelik | Student | Deneyler | Yeni koşu |
|---|---|---|---:|
| A1 | ShuffleNet-V2 x0.5 | ResNet50 + RegNet, uniform feature multi-KD | 3 |
| A2 | ShuffleNet-V2 x0.5 | ResNet50 + DenseNet; RegNet + DenseNet; üç teacher birlikte, uniform feature multi-KD | 9 |
| B | ShuffleNet-V2 x0.5 | ResNet50 logit KD ve relation KD, her biri 3 seed; yöntem ablation'ı | 6 |
| C1 | MicroNet-M0 | CE baseline; ResNet feature; RegNet feature; ResNet+RegNet uniform feature multi-KD, her biri 3 seed | 12 |
| C2 | MobileNetV3-Small | CE baseline; ResNet feature; RegNet feature; ResNet+RegNet uniform feature multi-KD, her biri 3 seed | 12 |
| Toplam | | | 42 |

Bu matris öneridir, job/config üretildiği veya sunucu kuyruğuna eklendiği anlamına
gelmez. A1 ön kontrolü ve kaynak kullanımı ölçümünden sonra aşamalı kuyruk önerilir.
Yeni studentlar için baseline ve KD koşulları eşleştirilir; her öğrencinin sonucu
kendi baseline'ıyla karşılaştırılır. Aynı seed/farklı mimari eşleşmesi başlangıç
ağırlıklarının aynı olması anlamına gelmez.

## Sabitler ve kontroller

- Aynı dataset_ref, sınıf sırası, image_size=224, batch=32, 30 epoch üst sınırı,
  AdamW LR=3e-4 WD=1e-4 cosine, patience=7 val_macro_f1; augmentation/pretrained açık.
- Önce mevcut scriptin snapshot'ları doğrulanır; yeni plan için ayrı, benzersiz
  plan/job kimlikleri kullanılır. Eski `replfeat_*` kayıtları yeniden kullanılmaz.
- Feature: CE + ağırlığı 1 MSE; logit katkısı kapalı; multi'de teacher başına
  ayrı adapter/loss ve normalize uniform ağırlık; inference yalnızca student.
- Logit: T=4, alpha=0.5. Relation: distance+angle, 1/2, normalization açık.
- GPU başına bir eğitim; iki GPU toplam iki koşu. Mevcut tek-GPU kilitleri
  değiştirilmez. Her model/strateji çiftinin forward/backward dry-run'ı zorunlu.
- Mevcut yerel registry, üç student ve üç teacher için feature düğümleri içeriyor;
  KTÜ kopyasının sürümü ve gerçek tensor/adapter uyumu henüz doğrulanmadı.
- MicroNet-M0 yaklaşık 380436 parametreyle ShuffleNet'in 347942 parametresinden
  biraz büyüktür; MobileNetV3-Small yaklaşık 1524006 parametredir. Bunlar daha
  küçük öğrenci iddiası değil, mimari/kapasite genellenebilirliği karşılaştırmasıdır.
- Üç teacher feature KD belleği tek teacher'dan yüksektir. 16 GB GPU'da batch
  uyumu ölçülmeden otomatik batch düşürülmez; sorun olursa karşılaştırma protokolü
  yeniden belirlenir. CPU/RAM ve veri yükleme de izlenir.
- Ölçülen GPU inference latency eşzamanlı yük altında uç cihaz ölçümü sayılmaz.
- İlk 10 pilot, yeni 9 tekrar ve gelecekteki 42 koşu tarihsel olarak ayrı tutulur.

## Şimdilik kapsam dışında

Yeni ViT teacher'lar veya DeiT student KD, yeni datasetler, pruning, quantization,
confidence-weighting ve geniş hyperparameter sweep bu 42 koşuya dahil değildir.
Mevcut pipeline'ın hafif CNN sonucunu önce tekrarlı ve kontrollü biçimde ortaya
koymak önceliklidir. Bu alanlar ayrıca planlanabilir.
