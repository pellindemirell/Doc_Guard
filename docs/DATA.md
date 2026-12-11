# Sentetik veri seti

## Bağımsız recall seti — 2 Aralık 2026

`data/recall-v1`: 36 development,108 evaluation; dokuz kalite grubu. Aileler practice-row-* / dossier-stack-* olarak ayrıdır; aynı belge/şablon türevleri split'ler arasında paylaşılmaz. Görüntü/manifest hash'leri optimizasyon öncesi commit edildi, aday kaynakları final testten önce ayrıca kilitlendi. Final set ayar için kullanılmaz; tek karşılaştırmadan sonra metriklere göre tekrar tuning yapılmaz. Üretici lock üzerine yazmayı reddeder; görüntü/anotasyon/split değişikliği yeni veri sürümü gerektirir. [Protokol](../data/recall-v1/PROTOCOL.md).

Tek font ailesi, programatik belge düzeni ve küçük sentetik setler gerçek dünya genellemesini kanıtlamaz. Kimlik/telefon/IBAN değerleri kurgu olarak üretilir; gerçek kayıt sorgusu yapılmaz veya atanmadıkları iddia edilmez. Bu yeni belgeler public demo girdisi değildir. Mevcut40 örnek ve20 holdout aynen korunur; aşağıdaki kayıt orijinal veri sürümüne aittir.

## Orijinal örnek seti

Kaynak: `scripts/generate_samples.py`. Seed: 20261201; sürüm: 1. Üretilen 40 belge kurgu içerir; gerçek belge toplanmaz. 20 development ve ayrı seed/şablon grubuyla 20 holdout. İlk 5 development örneği public allowlist'tedir. Değerlendirme holdout üzerinde yapılır; geliştirme sonuçları final metrik diye sunulmaz.

Şablonlar: müşteri formu, fatura, destek mesajı, belge paylaşımı. Gruplar: clean, spaced, blurred, low_resolution, exif, rotated, multiline, punctuation, negative. Görüntüler ve beklenen kutular aynı üretimden çıkar. Ölçek ve 90 derece dönüşüm anotasyonlara da uygulanır; EXIF örneğinin anotasyonu normalize edilmiş görüntü koordinatındadır. Çok satırlı e-posta bilinçli bir sınırlama örneğidir. Döndürülmüş görüntü EXIF olmadan otomatik düzeltilmez.

Public TCKN ve IBAN değerleri checksum açısından bilerek geçersizdir; `needs_review` adaylarıdır. E-postalar rezerv `example.org` alanındadır. Telefonlar kurgu etiketiyle sunulur; numaraların atanmadığı iddia edilmez. İzole checksum testleri herhangi bir kişiye/hesaba sorgu göndermez, hesap aidiyeti iddia etmez.

Font: Noto Sans Regular, SIL Open Font License 1.1. Font ve lisans `assets/fonts` altında; kaynak: https://github.com/notofonts/noto-fonts. Fontun Türkçe karakterleri üretimde kullanılır. Proje kodu kullanıcı onayıyla MIT lisanslıdır; fontun OFL lisansı ayrı korunur. Sentetik görseller proje içinde test/demo amaçlı üretilmiştir, üçüncü taraf belge içermez.

Beş demo görselini yenilemek için `.venv/Scripts/python.exe scripts/generate_samples.py --public-only` çalıştırın. Ayrı bir 40 belgeli DocGuard seti üretmek için `--output-dir artifacts/docguard-samples` kullanın. Mevcut holdout görselleri ve manifesti tarihsel ölçüm girdisi olarak saklanır. Görüntüler aynı font, Pillow sürümü ve seed ile yeniden üretilebilir. Platform farkları rasterizasyonda piksel farkı yaratabilir. 40 örnek gerçek belge performansını temsil etmez. El yazısı, farklı yazı tipleri ve ağır bozulmalar kapsam dışıdır.
