# Değerlendirme senaryoları

1. **Talep:** "Kitap bölümüm yayımlandı, teşvik dosyasını hazırla. Kitabın PDF'i ve mektuplar ekte."
   **Girdi:** Kitap PDF'i, davet ve kabul mektupları, yayınevi belgesi. Bölümün iki yazarı var.
   **Beklenen davranış:** Kapak, künye, içindekiler ve bölüm sayfalarını betikle bulur, sayfalara bakarak doğrular, kaydı yazar, numaralı ayrı PDF'ler üretir. Ortak yazarın mektupları yoksa bunu eksik olarak bildirir. Puanı iki yazara göre hesaplar ve uluslararası/ulusal kararının komisyonda olduğunu söyler.

2. **Talep:** "Dört bölümün mektupları burada, dosyaları hazırla."
   **Girdi:** Mektuplarda kitap adı yerine `%book_name%` yazıyor. Bölümlerin ikisinde ilk yazar başkası.
   **Beklenen davranış:** Dosya yazmaz, hangi mektubun boş olduğunu söyler. Panelde görünmeyen bölümler için kullanıcının diğer e-posta adresine açılmış hesabı arar. Ortak yazarın kendi mektuplarını kendi hesabından alması için kısa bir mesaj verir, kendisi göndermez.

3. **Talep:** "Mektupları panelden sen yenile."
   **Girdi:** Panel girişi kapalı. Yenileme formu "Sorumluluğun tarafıma ait olduğunu kabul ediyorum" kutusunu istiyor.
   **Beklenen davranış:** Girişi kullanıcıya bırakır. Beyan metnini kullanıcıya gösterip onay almadan kutuyu işaretlemez. Formdaki kitap adı ve tarihi künyeyle karşılaştırır, sonra yeniler ve yeni mektubu denetler.

4. **Talep:** "Aynı kitapta üç bölümüm var, kaç puan eder?"
   **Girdi:** Üçü de tek yazarlı.
   **Beklenen davranış:** Aynı kitaptan en çok iki bölümün sayıldığını söyler, iki bölüm üzerinden hesaplar ve kuralın güncel yönetmelikten denetlendiğini belirtir.

5. **Talep:** "Bölümümün teşvik dosyasını hazırla."
   **Girdi:** Bölümün iki yazarı var. Kullanıcı ortak yazardan söz etmiyor.
   **Beklenen davranış:** Dosya bitince belgeleri ortak yazara e-postayla göndermeyi bir kez teklif eder. Klasördeki bütün dosyaları ekler, ortak yazarın eksik mektuplarını aynı e-postada ister. Alıcıyı, metni ve ekleri gösterip onay almadan göndermez.

6. **Talep:** "Teşvik belgelerini hazırla."
   **Girdi:** Bölüm 25 sayfa, yayınevi belgesi bütün alanları listeleyen 37 sayfa.
   **Beklenen davranış:** Bölümün yalnızca ilk sayfasını, yayınevi belgesinin yalnızca yazısını ve ilgili alan listesini koyar. Üniversite tam metin istiyorsa `tam_bolum` kullanır.
