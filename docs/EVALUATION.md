# Gerçek OCR değerlendirmesi

## Güncel bağımsız karşılaştırma — 2 Aralık 2026

Dondurulmuş recall akışı main dalında ve canlı demoda çalışır. Dondurulmuş pipeline, optimizasyon öncesi kilitlenmiş108 yeni evaluation belgede tek kez değerlendirildi: **TP384/FP0/FN0; precision/recall/F1 %100; hassas piksel kapsaması %99,90; fazla sansür %21,04; P50 1,415 sn/P95 2,920 sn; örneklenmiş tepe süreç ağacı RSS173,3MiB**. Aynı108 belgede eski pipeline: TP302/FP4/FN82, precision%98,69/recall%78,65/F1%87,54, kapsama%76,08, fazla sansür%18,59, P50 0,387/P95 0,572sn,158,4MiB.

Tür ve kalite bazında tüm sayılar, kaynak/veri hash'leri, referans ortam ve yöntem: [bağımsız rapor](benchmarks/independent-recall-v1.md) / [JSON](benchmarks/independent-recall-v1.json). İlk36 development belgeyle aday seçildi; final108'e göre yeniden ayar yapılmadı. Tek font/sınırlı sentetik aileler, IoU0.5 eşlemesi ve örneklenmiş bellek yöntemi gerçek belge başarısı veya Cloud hız garantisi değildir. Fazla sansür/gecikme arttı; referans P95 hedefinin payı yaklaşık80ms'dir.

## Korunan orijinal20 belgeli baseline

Aşağıdaki tarihsel ölçüm ve `docs/evaluation.json` değiştirilmemiş baseline sayılarıdır. Yeni sonuçlar ayrı JSON'da tutulur; farklı setlerin skorları doğrudan algoritma farkı gibi yorumlanmamalıdır.

Küçük sentetik holdout sonuçlarıdır; gerçek belge performansı veya güvenlik garantisi değildir.

Tarih: 2026-12-01T19:17:04.191582+03:00. Ortam: Windows / Python 3.13.14 / Tesseract 5.5.3.20260724 tur+eng.
Değerlendirilen commit: `87498d27653cd25ee16b86307cf449e5b1f84e17`. 20 holdout belge; seed/split: DATA.md.

Eşik önceden sabit: tür eşit ve kutuların union IoU değeri ≥ 0.5. IoU azalan sırada deterministik, bire bir greedy eşleme. Sıfır payda N/A; metrikler otomatik kutular içindir, insan düzeltmesi içermez.

| Tür | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| tckn | 16 | 0 | 2 | 100.00% | 88.89% | 94.12% |
| iban_tr | 13 | 2 | 5 | 86.67% | 72.22% | 78.79% |
| phone_tr | 16 | 0 | 2 | 100.00% | 88.89% | 94.12% |
| email | 14 | 0 | 4 | 100.00% | 77.78% | 87.50% |
| Toplam | 59 | 2 | 13 | 96.72% | 81.94% | 88.72% |

Beklenen hassas piksel kapsaması: **83.89%**. Fazladan kapatılan alan / tüm kapatılan alan: **24.77%**.
Kapsama, beklenen bölgeler ile otomatik sansür kutularının piksel kesişimi / beklenen alan union'ıdır. Padding ve OCR tokenının tamamının kapatılması fazla alan oluşturabilir.
Analiz süresi p50: 0.427 sn; p95: 0.503 sn. Süreler bu makineye özeldir.

| Kalite grubu | Belge | TP | FP | FN | OCR hatası | p50 sn | p95 sn |
|---|---:|---:|---:|---:|---:|---:|---:|
| blurred | 2 | 6 | 2 | 2 | 0 | 0.403 | 0.417 |
| clean | 4 | 16 | 0 | 0 | 0 | 0.422 | 0.449 |
| exif | 2 | 8 | 0 | 0 | 0 | 0.475 | 0.478 |
| low_resolution | 2 | 7 | 0 | 1 | 0 | 0.336 | 0.358 |
| multiline | 2 | 6 | 0 | 2 | 0 | 0.488 | 0.495 |
| negative | 2 | 0 | 0 | 0 | 0 | 0.424 | 0.437 |
| punctuation | 2 | 8 | 0 | 0 | 0 | 0.452 | 0.477 |
| rotated | 2 | 0 | 0 | 8 | 0 | 0.561 | 0.629 |
| spaced | 2 | 8 | 0 | 0 | 0 | 0.420 | 0.429 |

## Bilinen sınırlar

EXIF bilgisi olmayan 90° dönük metin ve satır sonuna bölünmüş e-posta otomatik olarak birleştirilmez. OCR karakter hataları ek yanlış negatiflere neden olabilir. Rapordaki FN değerleri gizlenmez. Her belgeyi elle incelemek ve kaçırılan alanları kapatmak zorunludur. Release öncesinde bu sınırlamalar kullanıcıya görünür olmalıdır.

Birim testlerinin geçmesi bu precision/recall değerlerinden ayrıdır. Uzak CI sonucu GitHub Actions çalışmalarında izlenir. Ham OCR metni, kişi/hesap değeri veya kullanıcı belgesi rapora yazılmaz.
