# Güvenlik

## Açık bildirme

Güvenlik açıklarını herkese açık issue yerine GitHub'ın özel bildirim kanalından iletin: repo sayfasında **Security → Report a vulnerability**. Bildirime yalnız sentetik örnek ekleyin; gerçek kimlik, banka, telefon veya müşteri belgesi göndermeyin.

Desteklenen sürüm `main` dalıdır.

## Kapsam

Özellikle şu konulardaki bildirimler değerlidir:

- Sansürlenen alanın çıktı PNG'sinde geri elde edilebilmesi veya kaynak metadata'nın çıktıya taşınması
- Demo modunda gerçek belge yüklenebilmesi
- Görüntü veya OCR metninin loglara, önbelleğe ya da diske kalıcı olarak yazılması
- Görüntü doğrulamasını aşan dosyalar (aşırı büyük, bozuk veya farklı biçimde görüntüler)

Otomatik tespitin bir alanı kaçırması tek başına güvenlik açığı değildir; uygulama her zaman insan incelemesi ister. Bu durumları normal issue olarak, sentetik bir örnekle bildirin.
