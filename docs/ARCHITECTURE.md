# Mimari ve kabul ölçütleri

PNG/JPEG bytes → doğrulama → EXIF yönü ve opak RGB → Tesseract tur+eng → satır/token haritası → dört kural tabanlı dedektör → insan incelemesi → onaylı kutular → siyah pikseller → yeni PNG.

## Koordinat ve oturum

Kutular normalize edilmiş orijinal görüntüde tam sayı, yarı açık `[x1,x2) × [y1,y2)` aralığıdır. Önizleme boyutu kaynak koordinatlarını değiştirmez. SVG screen CTM ters dönüşümü responsive ve zoom altında piksel eşlemesini sağlar. Backend her kutunun türünü, sınırını, sayısını ve kimliğini tekrar doğrular.

Her yeni belge rastgele bir kimlik alır. Düzenlemeler revizyonu artırır; eski kimlik/revizyonlu olaylar reddedilir. Onay ve çıktı düzenleme, yeniden analiz veya belge değişiminde iptal edilir. OCR yalnız Analiz et eyleminde çalışır. Görüntü/OCR için global cache yoktur.

## Kapsam

Analiz çağrısı `src/high_recall.analyze_document` kullanır; orijinal tek geçiş `src.ocr.extract_tokens` + `detect` baseline olarak korunur. Aday, geliştirme ablation'larıyla seçilen yön kontrollü PSM6, deskew/upscale PSM11 ve yerel eşikleme PSM6 geçişlerini ortak30sn bütçede çalıştırır. Büyütme yalnız en büyük kenarı1000px altında olan görüntüde2× uygulanır; deskew projeksiyon katkı eşiğine bağlıdır. CLAHE/geniş karakter düzeltmesi deney seçenekleri olarak kalır.

Her görüntü dönüşümü orijinal→OCR affine matrisi taşır. Kutuların dört köşesi ters matrisle kaynak koordinatlarına alınır, dışa yuvarlanır ve sınırlara kırpılır; boş kutular düşürülür. Çok satırlı e-posta/IBAN yalnız yakın ve hizalı satırlar arasında aday olur, ayrı satır kutuları korunur. Aynı türde yüksek örtüşen OCR adayları tekilleştirilir; benzer boyutlarda union, büyük anlaşmazlıkta önceden seçilmiş eşikleme/deskew geometrisi kullanılır. Eksiksiz tespit veya güvenlik garantisi yoktur.

TCKN, TR IBAN, TR telefon, pratik ASCII e-posta; PNG/JPEG ve opak siyah PNG çıktısı. Format/checksum aidiyet doğrulaması değildir. PDF, yüz tanıma, NER, model eğitimi, hesap, veri tabanı ve dış OCR API'si kapsam dışıdır.

## Kabul

- Demo, ortam değişkeni yokken veya hatalıyken yalnız allowlist örneklerini açar.
- Yerel yükleme yalnız `DOCGUARD_MODE=local` ile etkinleşir.
- Otomatik kutular elle eklenebilir, silinebilir, taşınabilir ve boyutlandırılabilir.
- OCR yokken veya timeout'ta manuel inceleme devam eder.
- Son inceleme onayı olmadan PNG üretilmez; sonradan düzenleme çıktıyı iptal eder.
- Çıktıda yalnız seçilen bölgeler değiştirilir, kaynak metadata aktarılmaz.
