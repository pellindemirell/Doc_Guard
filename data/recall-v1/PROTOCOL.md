# Recall v1 — ön kayıt

2 Aralık 2026; OCR optimizasyon kodu yazılmadan önce sabitlendi. 36 development / 108 evaluation belge, 9 kalite grubu (normal, 90/180/270 döndürme, 2–4° eğim, blur, düşük çözünürlük, düşük kontrast, JPEG, çok satır ve negatif). Değerler yalnız sentetik; kimlik/banka aidiyeti yok. Belgeler public demo allowlist'ine eklenmez.

Development şablon ailesi `practice-row-*`, evaluation ailesi `dossier-stack-*`; yerleşim, tipografi ve değer namespace'leri ayrıdır. Aynı belgenin varyantları yalnız aynı split içinde kalır. Bu sentetik aile ayrımı gerçek dünya genelleme garantisi değildir. Tek font ailesi ve sınırlı sayfa düzeni dış geçerlilik sınırıdır.

`lock.json` manifest SHA-256 değerini; manifest her görüntünün hash'ini ve orijinal görüntü koordinatlarında ground truth'u tutar. Üretici mevcut lock varsa üzerine yazmayı reddeder. Mevcut data/sample seti ve 20 holdout belge değiştirilmez.

Deneyler sadece development üzerinde yapılır. Seçilecek aday recall artışını precision ve gecikmeyle birlikte değerlendirir; CLAHE/threshold/PSM/deskew gibi katkısız dönüşümler zorunlu akışa alınmaz. Karar ve kaynak hash'leri `candidate-freeze.json` ile commit edilmeden evaluation çalıştırılmaz. Final 108 seti tek karşılaştırmada açılır; sonuç sonrasında yeniden ayar/tuning yapılmaz.

Skorlama aynen scripts/evaluate.py: aynı tür, union IoU >= 0.5, deterministik bire bir greedy eşleme. Negatiflerdeki tüm adaylar FP sayılır. Piksel kapsaması ve fazla sansür tüm kutuların gerçek piksel union alanından hesaplanır. Otomatik sonuçlar değerlendirilir; insan düzeltmesi yok.

Hedefler: recall >=95% (ideal98%), precision/F1 >=95%, kapsama >=98%, P95 <=3 sn. Başarı bu ölçümlerin gerçekten sağlanmasına bağlıdır. P50/P95 analiz içindir, yükleme/UI/PNG dışındadır; OCR runtime kontrolü ve tüm seçili geçişler dahildir. Baseline ve aday aynı referans ortamında, belge bazında sırayla karşılaştırılır. Bellek, 10ms aralıkla örneklenen Python+Tesseract süreç ağacı RSS tepe değeridir; örnekler arasındaki tepe kaçabilir, işletim sistemi garantili high-water mark değildir. CPU/RAM/OS/Python/Tesseract/sürüm ve thread ortamı rapora yazılır.

Referans makine: Intel Core i7-13700H (14 çekirdek / 20 mantıksal işlemci), 31,7 GiB RAM, Windows, Python 3.13.14. OMP_THREAD_LIMIT=1 iki pipeline için de kullanılır. Linux CI işlevsel regresyon sağlar; bu makinenin gecikme hedefinin yerine geçmez.
