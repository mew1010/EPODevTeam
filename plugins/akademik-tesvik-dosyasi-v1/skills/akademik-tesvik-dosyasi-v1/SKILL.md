---
name: "akademik-tesvik-dosyasi-v1"
description: "Yayımlanmış bir kitap bölümünün akademik teşvik belgelerini toplar, denetler ve tek PDF'te birleştirir: kapak, künye, içindekiler, bölümün ilk sayfası, davet ve kabul mektubu, yayınevi belgesi. Kullanıcı 'akademik teşvik', 'teşvik dosyası', 'teşvik başvurusu', 'kitap bölümümün belgeleri', 'davet mektubunda kitap adı boş', 'davet ve kabul mektuplarını yenile' ya da 'bölümüm kaç puan eder' dediğinde kullan. Kitap bölümünde ya da makalede ortak yazar varsa belgeleri ona e-postayla göndermeyi teklif eder. Makale dosyası hazırlamayı, atıf, proje ve YÖKSİS girişini kapsamaz; bölüm yazmak için kitap-bolumu-olusturucu kullanılır."
---

# Akademik Teşvik Dosyası: Kitap Bölümü

Her bölüm için tek PDF hazırlanır. Sayfa ayırma, boş mektup denetimi ve birleştirme `scripts/tesvik.py` ile yapılır; bunları elle yapma. Kitabı bulmak, mektubun kimin hesabında olduğunu anlamak ve onay almak senin işin.

Betik Python 3.9+ ve `pymupdf` ister. Yoksa kurmadan önce kullanıcıya sor. Aşağıdaki `scripts/` yolu bu skill'in klasörüne göredir.

## İş akışı

```
- [ ] 1. Bölümler ve yazarlar listelendi
- [ ] 2. Kitap PDF'i ve yayınevi belgesi bulundu
- [ ] 3. Mektuplar denetlendi, boş olanlar yenilendi
- [ ] 4. Sayfalar bulundu ve gözle doğrulandı
- [ ] 5. Tek PDF yapıldı ve denetlendi
- [ ] 6. Puan ve eksikler bildirildi
- [ ] 7. Ortak yazar varsa e-posta teklif edildi
```

### 1. Bölümleri listele

Her bölüm için başlık, yazarlar, kitap adı ve yayınevini yaz. Yazar sayısını ve hangi bölümün hangi kitapta çıktığını kitabın içindekiler sayfasından al, kullanıcının listesinden değil: ikisi de puanı değiştirir.

### 2. Kitabı ve yayınevi belgesini bul

- Kitabı yayınevinin sitesinde bölüm başlığıyla ara. Mektup boşsa kitabın adını da böyle öğrenirsin. Bazı siteler listeyi gömülü bir sayfada (iframe) gösterir; ana sayfanın metninde görünmüyorsa oraya bak.
- "Uluslararası yayınevi belgesi" çoğu zaman yayınevinin sitesinde herkese açıktır. Yoksa kullanıcıdan yayınevine sormasını iste.

### 3. Mektupları denetle

Yönetmelik sözleşme ya da davet mektubu ister. Kabul mektubu bunların yerine geçmez, yanına eklenir. Davet mektubunda bölümün başlığı yoksa kabul mektubunu mutlaka ekle.

Mektupta `%book_name%` gibi doldurulmamış bir alan varsa mektup yenilenmelidir:

1. Yayınevinin yazar panelinde mektubun yeniden oluşturulup oluşturulamadığına bak. Girişi kullanıcı yapar.
2. Mektup kullanıcının hesabında yoksa başvuruyu büyük olasılıkla ilk yazar yapmıştır. Mektubu onun yenilemesi gerekir; ona gönderilecek kısa bir mesaj yaz, göndermeyi kullanıcıya bırak. Kullanıcı ilk yazarsa panelde ortak yazarların mektuplarının da olup olmadığına bak; varsa onları da yenile ve yazarlarına iletmesini hatırlat.
3. Yenileme formu bir beyan ya da onay kutusu istiyorsa metnini kullanıcıya aynen göster. Açık onayı olmadan kutuyu işaretleme, formu gönderme.
4. Göndermeden önce formdaki kitap adını ve tarihi künyeyle karşılaştır. Fark varsa dur.
5. Panelde son tarih varsa (ör. DOI atanınca değişikliğin kapanması) bunu kullanıcıya ilk sırada söyle.

### 4. Sayfaları bul

```
python scripts/tesvik.py bul "kitap.pdf" --baslik "Bölümün tam başlığı"
```

Numaralar PDF sayfasıdır, basılı sayfa numarası değildir. Betik öneri verir: kapağı, künyeyi, içindekileri, bölümün ilk ve son sayfasını görüntü olarak açıp doğrula. Uyarı varsa o sayfayı kendin belirle.

### 5. Kaydı yaz ve birleştir

Her bölüm için bir kayıt dosyası oluştur. Yollar kayıt dosyasının klasörüne göredir. `tur` değeri `davet`, `sozlesme` ya da `kabul` olur.

```json
{
  "yazar": "Ayşe Yılmaz",
  "bolum_basligi": "Öğretimde Işık: İlk Çerçeve",
  "kitap_adi": "Örnek Kitap",
  "yil": 2026,
  "kitap_pdf": "kitaplar/ornek-kitap.pdf",
  "sayfalar": {"kapak": [1], "kunye": [2], "icindekiler": [4], "bolum": [26, 50]},
  "mektuplar": [
    {"tur": "davet", "dosya": "mektuplar/Y01_davet.pdf"},
    {"tur": "kabul", "dosya": "mektuplar/Y01_kabul.pdf"}
  ],
  "yayinevi_belgesi": "yayinevi/belge.pdf",
  "yayinevi_sayfalari": [1, 2, 3],
  "cikti": "teslim/Y01_Ogretimde-Isik.pdf"
}
```

```
python scripts/tesvik.py birlestir kayit-Y01.json
```

Dosyayı kısa tut, komisyon yalnızca kanıta bakar:

- **Bölüm:** PDF'e yalnızca ilk sayfası girer. Üniversite bölümün tamamını istiyorsa kayda `"tam_bolum": true` ekle.
- **Yayınevi belgesi:** `yayinevi_sayfalari` alanına yalnızca imzalı yazıyı ve kullanıcının alanındaki kitap listesini yaz. Belgenin tamamını ayrı dosya olarak sakla, komisyon isterse verilir.

`yazar`, başvuruyu yapan kişidir. `HATA` satırı varsa PDF üretilmez: belgeyi düzelt, kaydı belgeye uydurmak için değiştirme. `UYARI` satırlarını kullanıcıya bildir.

### 6. Puanı ve eksikleri bildir

[kurallar.md](kurallar.md) dosyasını oku ve puanı oradan hesapla. Yanıtta şunlar olsun:

| Bölüm | Kitap | Yazar sayısı | Uluslararası / ulusal puan | Eksik belge |
|---|---|---|---|---|

- Toplamı iki duruma göre de ver ve 30 puanlık eşikle karşılaştır. Yayınevinin uluslararası sayılıp sayılmayacağına üniversite komisyonu karar verir; kesin puan söyleme.
- Üniversitenin o yılki belge listesini sor. Bazısı bölümün ilk sayfasını, bazısı tamamını ister. Üniversitenin listesi bu skill'deki sıradan önce gelir.

### 7. Ortak yazara göndermeyi teklif et

Aynı belgeler ortak yazarın teşvik başvurusunda da işe yarar. Yayının başka yazarı varsa, kullanıcı istemese de bir kez teklif et: "Belgeleri [ad]'a e-postayla göndermemi ister misin?" Kullanıcı istemezse yeniden sorma.

Davet ve kabul mektupları kişiye özeldir. Kullanıcının mektuplarını ortak yazara gönderme. Mektupsuz PDF'i şöyle üret:

```
python scripts/tesvik.py birlestir kayit-Y01.json --mektupsuz
```

Bu, `cikti` dosyasının yanına adı `_ortak-yazar` ile biten bir PDF yazar. Ortak yazarın kendi adına düzenlenmiş mektupları eldeyse onları ayrıca ekle; yoksa e-postada hangi mektubu nereden alacağını yaz.

Yayın makaleyse betiği kullanma. Kullanıcının elindeki makale PDF'ini ve derginin tarandığını gösteren belgeyi ekle.

1. Adresi yayındaki yazar bilgilerinden al ya da kullanıcıya sor. Tahmin etme.
2. Alıcıyı, konuyu, metni ve eklerin adlarını kullanıcıya göster. Açık onay almadan gönderme.
3. Birden çok ortak yazar varsa her birine ayrı e-posta hazırla.
4. E-posta aracı yoksa ya da dosya ekleyemiyorsa metni kopyalanacak biçimde ver ve eklenecek dosyaların yollarını yaz. Eki olmayan e-postayı gönderme.

Örnek metin:

```
Konu: [Bölüm adı] için akademik teşvik belgeleri

Merhaba [Ad],
Ortak yazarı olduğumuz "[Bölüm adı]" için hazırladığım teşvik belgelerini ekte gönderiyorum. Dosyada kapak, künye, içindekiler, bölümün ilk sayfası ve yayınevi belgesi var.
Davet ve kabul mektupları kişiye özel olduğu için kendi adınıza olanları eklemeniz gerekiyor: [ekte / nereden alınacağı].
İyi çalışmalar,
[Kullanıcının adı]
```
