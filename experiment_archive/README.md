# Deneylerin tarihsel arşivi

Bu klasör, aktif sonuç tablolarından ayrı tutulan tarihsel kaynak paketlerini içerir.
Kaynak dosyalar taşınmaz/silinmez; buraya kopyalanır. Aynı deneyin tekrarı eski
koşunun üzerine yazılmaz. Model seçimi validation üzerinden yapılır.

## Kayıtlar

| Arşiv tarihi | Grup | Deney sayısı | Gerçek koşu dönemi | Konum |
|---|---|---:|---|---|
| 2026-11-17 | İlk ShuffleNet kontrolü ve 3 teacher × 3 KD taraması | 10 | 2026-10-24–25 (run_name kayıtları) | `2026-11-17/pilot_10_runs/` |
| 2026-11-17 | Baseline, RegNet feature KD, ResNet feature KD; seed 42/123/2026 | 9 | 2026-11-13 başlangıçlı koşular | `2026-11-17/replication_results_20261117_001619.tar` |
| 2026-11-24 | Üç student üzerinde genişletilmiş baseline/single/multi-KD matrisi | 42 | Paketlerdeki run_name başlangıç tarihleri | `2026-11-24/kd42_results_20261124_230051.tar` |

Arşiv tarihi eğitim tarihi değildir. Asıl run_name, kaynak MLflow run ID, bundle ID
ve dosya SHA256 bilgileri `2026-11-17/manifest.json` içindedir.

## Kurallar

- İlk tarama ile kontrollü tekrarlar aynı istatistiksel gruba eklenmez.
- Negatif veya düşük sonuçlar saklanır; başarısız/dry-run kayıtları final sonuç sayılmaz.
- Her yeni grup kendi tarih klasörü, kaynak paketleri, manifest ve analiz notuyla eklenir.
- Notebook, Windows ve Linux kaynak kimlikleri korunur; kaynak MLflow ID yerel ID ile değiştirilmez.
- Paketlerde config, history, sınıf metrikleri, grafikler ve ayrı checkpoint vardır.
- Eğitimde kullanılan teacher checkpointleri bu student paketlerinin içine ayrıca alınmış değildir;
  kaynak teacher kimliği ve hash kaydı korunur, orijinal teacher ağırlıkları silinmemelidir.
- Bu arşiv MLflow'a içe aktarılmış deney listesi değildir. İçe aktarma ayrı işlemdir.

## Kapsam sınırı

Şu an burada 10 pilot + 9 kontrollü tekrar + 42 genişletilmiş koşu, toplam
61 ayrı KTÜ run kaydı korunmaktadır. 2026-11-24 analizi 42 yeni koşuyu önceki
9 kontrollü tekrar ile karşılaştırır; pilotları istatistiğe eklemez.
Eski Windows projesindeki
diğer dataset/model sonuçlarının tamamı henüz bu dizine konsolide edilmemiştir.
Windows `results/` ve `checkpoints/` klasörleri değiştirilmemiştir. Aktif WSL
kopyasında bazı eski tracked sonuç dosyaları eksiktir; bu nedenle WSL kopyasının
tek başına bütün proje geçmişini içerdiği varsayılmamalıdır.

Aynı diskteki arşiv donanım arızasına karşı bağımsız yedek değildir. KTÜ asılları
veya ayrı bir fiziksel disk/uzak depolama kopyası ayrıca korunmalıdır.
