# Üçüncü taraf bileşenler

Bu liste yerel kurulu dağıtımların metadata bilgisinden çıkarıldı. Tam lisanslar ilgili paket dağıtımlarında ve resmî kaynaklarında yer alır. Projenin kendi lisans kararı ayrıdır.

| Bileşen | Sürüm | Dağıtım lisansı |
|---|---|---|
| streamlit | 1.67.0 | Apache-2.0 |
| Pillow | 13.0.0 | MIT-CMU |
| pytesseract | 0.3.13 | Apache License 2.0 |
| pytest | 9.2.0 | MIT |
| playwright | 1.65.2 | Apache-2.0 |
| numpy | 2.5.5 | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 |
| psutil (yalnız benchmark/geliştirme) | 7.2.2 | BSD-3-Clause |

Tesseract 5.5.3, Apache-2.0 lisanslı hazır OCR motorudur; Windows portable araçları `.tools` içinde yalnız yereldir ve repoya dağıtılmaz. Linux dağıtımı apt paketlerinin kendi lisanslarını içerir. Türkçe ve İngilizce dil verileri resmî tessdata_fast kaynağından alınmıştır.

Noto Sans Regular, SIL OFL-1.1; fontla birlikte tam lisans `assets/fonts/OFL.txt` içinde korunur. Kaynak: https://github.com/notofonts/noto-fonts. Demo belgeleri ve basit wordmark bu projede üretilmiştir.

Transitif paketlerin tam sürümleri constraints.txt içinde sabitlenir. Public release öncesinde dağıtım şartları tekrar incelenmeli; bu envanter hukuki uygunluk garantisi değildir.

NumPy/psutil bilgileri kurulu dağıtım metadata'sından doğrulandı. Video üretimindeki portable FFmpeg yalnız yerel `.tools` altında kullanıldı; uygulama bağımlılığı veya dağıtılan yürütülebilir değildir. MIT proje lisansı ve Noto OFL metni değiştirilmedi.
