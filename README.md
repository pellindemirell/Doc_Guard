# DocGuard

**Privacy Beyond the Surface** — Türkçe belgeler için insan incelemeli görüntü sansürleme stüdyosu.

[![DocGuard checks](https://github.com/pellindemirell/Doc_Guard/actions/workflows/ci.yml/badge.svg)](https://github.com/pellindemirell/Doc_Guard/actions/workflows/ci.yml) · [Canlı sentetik demo](https://docsguard.streamlit.app/) · [MIT lisansı](LICENSE)

Belge veya ekran görüntüsü paylaşırken kimlik, banka ve iletişim bilgilerini gözden kaçırmak kolaydır. DocGuard PNG/JPEG içindeki T.C. kimlik, TR IBAN, Türkiye telefonu ve e-posta alanlarını OCR ile bulur ve inceleme adayı olarak işaretler. Son kararı kullanıcı verir; onaylanan alanlar siyah piksellerle kalıcı olarak kapatılmış yeni bir PNG indirilir.

![DocGuard inceleme stüdyosu](assets/screenshots/02-review-editor.png)

[Ana ekran](assets/screenshots/01-sample-selection.png) · [Önce/sonra](assets/screenshots/03-before-after.png) · [44 saniyelik tanıtım videosu](assets/promo/docguard-demo.mp4) ([altyazı](assets/promo/docguard-demo.tr.srt))

## Özellikler

- **Güvenli girdi:** Yalnız gerçek PNG/JPEG; en fazla 10 MiB, 12 milyon piksel, 6000 px kenar. EXIF yönü düzeltilir, şeffaflık beyaz zeminle birleştirilir.
- **Tespit:** Tesseract `tur+eng` ile konum bilgili OCR. TCKN ve TR IBAN kontrol hanesi, Türkiye telefon biçimi ve e-posta kuralları. Satıra bölünmüş e-posta/IBAN da aday olur.
- **İnceleme:** Kutuları çizme, taşıma, boyutlandırma ve silme; sayısal alanlar ve klavye alternatifleri.
- **Kalıcı sansür:** Onaydan sonra seçili pikseller opak siyaha döner; çıktı kaynak metadata içermeyen yeni bir RGB PNG'dir. Sonradan yapılan düzenleme onayı iptal eder.
- **Dış servis yok:** OCR API'si, LLM, hesap veya veri tabanı kullanılmaz; model eğitimi yapılmadı.

Teknolojiler: Python, Streamlit (Custom Components v2), Pillow, NumPy, Tesseract/pytesseract ve saf HTML/CSS/JavaScript SVG editörü. Testler pytest ve Playwright ile çalışır.

## Çalışma modları

| Mod | Girdi | Kullanım |
|---|---|---|
| Demo (varsayılan) | 5 sentetik örnek | Gerçek belge yüklenemez; bilinmeyen ortam değeri de bu moda düşer |
| Yerel (`DOCGUARD_MODE=local`) | PNG/JPEG ve sentetik örnekler | Yalnız kendi bilgisayarınızda, `127.0.0.1` üzerinde |

Gerçek belgeler için yalnız yerel modu kullanın ve yerel modu buluta deploy etmeyin: tarayıcı dosyayı Streamlit sunucusuna gönderir.

## Yerel kurulum

Python 3.13 ve Türkçe/İngilizce dil paketleriyle Tesseract gerekir ([Windows kurulumu](https://tesseract-ocr.github.io/tessdoc/Installation.html#windows); Linux'ta `sudo apt-get install tesseract-ocr tesseract-ocr-tur tesseract-ocr-eng`). Tam paket sürümleri `constraints.txt` içindedir.

```powershell
git clone https://github.com/pellindemirell/Doc_Guard.git docguard
cd docguard
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m playwright install chromium
$env:DOCGUARD_MODE = 'local'
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

Tesseract `PATH` üzerinde değilse yolunu `DOCGUARD_TESSERACT_CMD` ile verin (`tesseract --list-langs` çıktısında `tur` ve `eng` olmalı). Linux'ta aynı adımlar `.venv/bin/python` ile çalışır. Yalnız uygulamayı çalıştırmak için `requirements.txt` yeterlidir.

`scripts/start.ps1` ve `scripts/test.ps1`, varsa Git'e eklenmeyen yerel `.tools/tesseract` kurulumunu kullanır.

## Test

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest -q -m "not ocr and not browser"   # Tesseract ve tarayıcı gerektirmeyen testler
```

CI her push ve PR'da birim, gerçek OCR ve gerçek Chromium testlerini Python 3.13 ve 3.14 ile çalıştırır.

## Doğruluk

Ölçüm 108 sentetik değerlendirme belgesiyle yapıldı. Şablon aileleri geliştirme setinden ayrıldı ve veri, algoritma seçilmeden önce kilitlendi ([veri protokolü](data/recall-v1/PROTOCOL.md)). Eşleşme ölçütü: aynı tür ve kutu IoU ≥ 0,5.

| Ölçüm | Tek geçişli ilk akış | Çok geçişli güncel akış |
|---|---:|---:|
| Precision / Recall | %98,7 / %78,7 | %100 / %100 |
| Fazla sansür oranı | %18,6 | %21,0 |
| P50 / P95 analiz süresi | 0,39 / 0,57 sn | 1,42 / 2,92 sn |

**Sınır:** Bu sonuç tek fontlu, sınırlı şablonlu sentetik belgelerden gelir; gerçek belgelerde aynı başarının garantisi yoktur. Yüksek kapsama daha fazla sansür ve gecikmeyle geldi. [Tam rapor](docs/benchmarks/independent-recall-v1.md) · [geliştirme deneyleri](docs/benchmarks/development-ablation-initial.md) · [ilk 20 belgelik ölçüm](docs/EVALUATION.md)

## Nasıl çalışır

```mermaid
flowchart LR
  A[PNG/JPEG veya demo örneği] --> B[Doğrulama ve EXIF]
  B --> C[Tesseract tur+eng]
  C --> D[Satır/token haritası ve kurallar]
  D --> E[İnsan incelemesi ve SVG editörü]
  E --> F[Revizyona bağlı onay]
  F --> G[Opak pikseller ve temiz PNG]
```

Analiz üç OCR geçişi kullanır (PSM 6, seyrek PSM 11, yerel eşikleme); gerektiğinde görüntüyü döndürür, eğikliği düzeltir ve büyütür. Her dönüşümün koordinatları orijinal görüntüye geri eşlenir ve aynı alanı gösteren kutular birleştirilir. Ayrıntılar: [mimari](docs/ARCHITECTURE.md).

```text
app.py              Streamlit arayüzü
src/image_io.py     girdi doğrulama ve örnekler
src/high_recall.py  çok geçişli OCR akışı
src/detectors/      TCKN, IBAN, telefon, e-posta kuralları
src/workflow.py     oturum, revizyon ve onay
src/redaction.py    kalıcı sansürlü PNG
src/ui/             SVG inceleme editörü
tests/              birim, entegrasyon ve tarayıcı testleri
scripts/            örnek üretimi ve ölçüm
```

## Gizlilik ve sınırlar

- Görüntüler ve OCR metni global önbelleğe, uygulama loguna veya veri deposuna yazılmaz. Ayrıntılar: [gizlilik](docs/PRIVACY.md).
- Otomatik tespit alan kaçırabilir; paylaşmadan önce belgenin tamamını gözle kontrol edin.
- Format/kontrol hanesi tutarlılığı aidiyet doğrulaması değildir. Hukuki uyumluluk garantisi yoktur.
- PDF, el yazısı, yüz ve isim/adres tespiti kapsam dışıdır. EXIF bilgisi olmayan dönük görüntüler ve satır sonuna bölünen alanlar elle incelenmelidir.

## Lisans ve katkı

Kaynak kod MIT lisanslıdır; bağımlılık ve font lisansları ayrıdır ([üçüncü taraf bileşenler](docs/THIRD-PARTY.md)). Katkı için [CONTRIBUTING.md](CONTRIBUTING.md), güvenlik bildirimleri için [SECURITY.md](SECURITY.md).

Issue ve PR'larda yalnız sentetik örnek kullanın; gerçek kimlik, banka, telefon veya müşteri belgesi paylaşmayın.
