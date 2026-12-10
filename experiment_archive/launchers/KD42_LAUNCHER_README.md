# KTÜ: 42 kontrollü koşuyu başlatma

1. Yalnızca `start_kd42.py` dosyasını KTÜ'de `~/ali_altunoglu/MasterThesis/` içine kopyalayın.
2. WSL terminalinde `masterthesis` ortamını açın, proje klasörüne girin.
3. `python start_kd42.py` çalıştırın. Bu komut eğitim başlatma yetkisidir.
4. İsterseniz ayrı terminalde `python -m streamlit run app/streamlit_app.py` açın.

Başlatıcı, 14 farklı model/strateji çiftini batch=32 dry-run ile denetler;
hepsi başarılı olduktan sonra 42 gerçek eğitimi kuyruğa ekler. GPU başına bir,
toplam iki deney çalışır. Dry-run kayıtları `kd42v1_check_`, gerçek koşular
`kd42v1_` ile başlar; Streamlit Deneyler sayfasında görünür.

Baseline CLI'nin dry-run'ı forward-only'dir. Single/multi-KD dry-run'ları bir
train batch'i, loss/backward ve validation içerir. Bu sınırlama gizlenmez:
baseline dry-run tam bir eğitim doğrulaması değildir. Veri içerik doğrulaması
17.237 görüntüyü kontrol edebilir; ilk logların gelmesi zaman alabilir.

## Takip

```
tail -f runs/plans/kd42v1/launcher.log
```

`runs/plans/kd42v1/state.json` içinde `preflight`, `blocked` veya
`training_queued` durumunu görebilirsiniz. `training_queued` eğitimlerin bittiği
anlamına gelmez. Kuyruk başlatma isteği de çalışan eğitim garantisi değildir;
Streamlit ve logları kontrol edin. Başlatıcı Streamlit'i otomatik açmaz.

Başlatıcı terminal/tarayıcı kapansa da WSL çalıştığı sürece devam eder. WSL veya
Windows kapanırsa durur. Recovery açıktır ama otomatik yeniden başlatma veya
uzak yedekleme yoktur. Ctrl+C ile sadece `tail` izlemeyi kapatabilirsiniz.

## Tekrar çalıştırma ve durdurma

Tekrar çağrı aynı planı kopyalamaz. Tek supervisor kilidi vardır; mevcut job
kayıtlarını yeniden üretmez. Başarısız/cancelled job otomatik yeniden denenmez.
Bir ön kontrol başarısızsa 42 gerçek eğitim eklenmez; hatayı inceleyin.
Supervisor'u durdurmak için `state.json` içindeki preflight PID'sini doğrulayıp
Streamlit'te ön kontrol işlerini iptal/durdurun; bu, başarı kapısını bloke eder.
Sadece kuyruk işleyicisini kapatmak, çalışan eğitimleri durdurmaz.

Planın commit/diff, kaynak snapshot, teacher checkpoint ve launcher hash'leri
`runs/plans/kd42v1/plan.json` içinde sabitlenir. Sonradan bunlar değişirse aynı
planın üstüne yazılmaz. Kaynak snapshot'lar ve üç teacher dosyası eksikse durur.
Başka aktif/bekleyen plan varsa müdahale etmez; operatörden karar bekler.

## Çıktılar ve tarihçe

- `runs/configs/kd42v1_*.json`: değiştirilmeyen koşu ayarları.
- `runs/jobs/kd42v1_*.json` ve `runs/logs/`: durum ve günlükler.
- Mevcut `results/`, `checkpoints/` ve MLflow: benzersiz run kimlikli çıktılar.
- Eski `replfeat_*` deneyleri ve arşivler değiştirilmez.
- Tamamlandığında bu planın 42 gerçek koşusu ayrıca toplu export ile tarihsel
  arşive alınmalıdır. Bu script sonuçları Git'e push etmez veya yerel bilgisayara taşımaz.

Kaynaklar: üç yeni seed42 snapshot'ı (`replfeat_baseline_s42`,
`replfeat_regnet_feature_s42`, `replfeat_resnet_feature_s42`) ve eski
DenseNet feature snapshot'ı `runs/configs/8dc58cdad235.json`.

Bu sürüm KTÜ Linux/WSL içindir; Windows'ta çalıştırmayı açıkça reddeder.
Ortam/paket kurmaz, CUDA sürümü değiştirmez, dataset dosyalarını değiştirmez.
