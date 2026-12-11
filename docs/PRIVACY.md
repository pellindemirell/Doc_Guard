# Gizlilik ve sınırlar

Varsayılan `demo` modu yalnız manifestteki sabit sentetik örnekleri kabul eder. Public modda uploader, URL, kamera, clipboard veya dosya yolu girişi yoktur. Bu kural UI dışında backend giriş noktasında da uygulanır. Tanınmayan `DOCGUARD_MODE` değerleri demo sayılır.

Gerçek belgeler için yalnız kendi bilgisayarınızda `DOCGUARD_MODE=local` kullanın ve sunucuyu `127.0.0.1` adresine bağlayın. Yerel modu internete açmayın. Tarayıcı, Streamlit sunucusuna görüntü gönderir; bu bir tarayıcı içinde OCR uygulaması değildir.

Uygulama kullanıcı görüntüsünü, OCR metnini ve çıktı bytes'ını yalnız mevcut Streamlit oturumunda tutar. Görseller/OCR üzerinde `st.cache_data`, ortak dosya depolama veya analitik yoktur. Ham değerler arayüzde kutu listesine veya uygulama loglarına yazılmaz. Görselin kendisi inceleme için görünürdür. Temizle eylemi oturumdaki belgeyi, kutuları, çıktıyı ve uploader widget'ını kaldırır.

pytesseract, Pillow görüntüsünü Tesseract alt sürecine verirken işletim sisteminin geçici klasörüne görüntü/TSV dosyaları yazar; normal başarı ve hata akışında context manager ile bunları siler. Ani süreç sonlandırma, işletim sistemi swap'i, tarayıcı belleği ve hosting altyapısı için tam bellek silme veya sıfır veri tutma garantisi yoktur. Hassas gerçek belgelerde disk şifreleme ve yerel ortam sorumluluğu kullanıcıdadır.

Otomatik tespit alan kaçırabilir. Her çıktıyı gözle inceleyin. Kutunun dışında kalan hassas içerik korunur. Metin bir OCR tokenının yalnız bir bölümünde eşleşirse bütün token kapatılabilir. Main'in önceki pipeline'ında satır sonuna bölünen alanlar birleştirilmez; güncel recall akışı yalnız geometrik olarak yakın e-posta/IBAN parçalarını birleştirmeyi dener. Yanlış birleştirme ve kaçırma mümkündür. Düşük çözünürlük, dönük/bulanık görüntü ve el yazısı destek sınırlarıdır.

Güncel recall akışının ek OCR geçişleri aynı oturumdaki yerel Tesseract alt süreçleriyle çalışır. Dönüşümler çalışma kopyalarına uygulanır. Demo yalnız manifestteki beş kurgusal örneği kabul eder. `DOCGUARD_MODE` değeri sunucu ortamından okunur.

Checksum yalnız matematiksel tutarlılık gösterir; bir kimliğin, kişinin, telefonun veya banka hesabının gerçekliğini/aidiyetini doğrulamaz. KVKK uyumu, %100 güvenlik veya hatasız tespit garantisi verilmez.
