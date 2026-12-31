---
name: "akademik-tesvik-dosyasi-v1"
description: "Yayımlanmış bir kitap bölümünün akademik teşvik belgelerini toplar, denetler ve başvuru sistemine yüklenecek numaralı ayrı PDF'ler olarak hazırlar: kapak, her yazarın davet ve kabul mektubu, sözleşme, ISBN, bölüm, yayınevi belgesi. Kullanıcı 'akademik teşvik', 'teşvik dosyası', 'teşvik başvurusu', 'kitap bölümümün belgeleri', 'davet mektubunda kitap adı boş', 'davet ve kabul mektuplarını yenile' ya da 'bölümüm kaç puan eder' dediğinde kullan. Kitap bölümünde ya da makalede ortak yazar varsa belgeleri ona e-postayla göndermeyi teklif eder. Makale dosyası hazırlamayı, atıf, proje ve YÖKSİS girişini kapsamaz; bölüm yazmak için kitap-bolumu-olusturucu kullanılır."
---

# Akademik Teşvik Dosyası: Kitap Bölümü

Her bölüm için bir klasör hazırlanır; her kanıt ayrı ve numaralı bir PDF'tir, çünkü başvuru sistemi kanıtları tek tek yükletir. Sayfa ayırma, mektup denetimi ve adlandırma `scripts/tesvik.py` ile yapılır; bunları elle yapma. Kitabı bulmak, mektubun kimin hesabında olduğunu anlamak ve onay almak senin işin.

Betik Python 3.9+ ve `pymupdf` ister. Yoksa kurmadan önce kullanıcıya sor. Aşağıdaki `scripts/` yolu bu skill'in klasörüne göredir.

## İş akışı

```
- [ ] 1. Bölümler ve yazarlar listelendi
- [ ] 2. Kitap PDF'i ve yayınevi belgesi bulundu
- [ ] 3. Mektuplar denetlendi, boş olanlar yenilendi
- [ ] 4. Sayfalar bulundu ve gözle doğrulandı
- [ ] 5. Numaralı dosyalar yazıldı ve denetlendi
- [ ] 6. Puan ve eksikler bildirildi
- [ ] 7. Ortak yazar varsa e-posta teklif edildi
```

### 1. Bölümleri listele

Her bölüm için başlık, yazarlar, kitap adı ve yayınevini yaz. Yazar sayısını ve hangi bölümün hangi kitapta çıktığını kitabın içindekiler sayfasından al, kullanıcının listesinden değil: ikisi de puanı değiştirir.

### 2. Kitabı ve yayınevi belgesini bul

- Kitabı yayınevinin sitesinde bölüm başlığıyla ara. Mektup boşsa kitabın adını da böyle öğrenirsin. Bazı siteler listeyi gömülü bir sayfada (iframe) gösterir; ana sayfanın metninde görünmüyorsa oraya bak.
- "Uluslararası yayınevi belgesi" çoğu zaman yayınevinin sitesinde herkese açıktır. Yoksa kullanıcıdan yayınevine sormasını iste.

### 3. Mektupları denetle

**Her yazarın** davet ve kabul mektubu gerekir, yalnızca başvuranınki yetmez. İki yazarlı bir bölümde dört mektup olur. Mektuplar kişi adına düzenlenir: kimin mektubunun eksik olduğunu baştan yaz ve ortak yazardan iste. Sözleşme varsa o da eklenir; bütün yazarları kapsar, tek dosya yeter. Bidge panelinde davet mektuplarının yanındaki "Sözleşme" sütunundan iner.

Mektupta `%book_name%` gibi doldurulmamış bir alan varsa mektup yenilenmelidir:

1. Yayınevinin yazar panelinde mektubun yeniden oluşturulup oluşturulamadığına bak. Girişi kullanıcı yapar.
2. Bölüm panelde görünmüyorsa kullanıcının ikinci bir hesabı olabilir. Paneller mektubu başvuruyu yapana değil, o yazar için başvuruya yazılan e-posta adresine bağlar. Kullanıcının bütün e-posta kutularında (kişisel ve kurumsal) yayınevinin adını ve "hesabınızı oluşturunuz" iletisini ara. İleti hangi adrese geldiyse kullanıcı panele o adresle kaydolur ya da girer. Hesabı ve şifreyi kullanıcı oluşturur.
   - Ortak yazar da kendi mektuplarını aynı yolla kendi hesabından alır. Bunu kullanıcı yapamaz; ortak yazara gönderilecek mesaja bu adımları yaz.
   - Panel kullanmayan yayınevleri mektupları her yazara e-postayla gönderir. Ortak yazar kendi kutusuna bakar, yoksa yayınevinden ister.
3. Yenileme formu bir beyan ya da onay kutusu istiyorsa metnini kullanıcıya aynen göster. Açık onayı olmadan kutuyu işaretleme, formu gönderme.
4. Göndermeden önce formdaki kitap adını ve tarihi künyeyle karşılaştır. Fark varsa dur.
5. Panelde son tarih varsa (ör. DOI atanınca değişikliğin kapanması) bunu kullanıcıya ilk sırada söyle.

### 4. Sayfaları bul

```
python scripts/tesvik.py bul "kitap.pdf" --baslik "Bölümün tam başlığı"
```

Numaralar PDF sayfasıdır, basılı sayfa numarası değildir. Betik öneri verir: kapağı, künyeyi, içindekileri, bölümün ilk ve son sayfasını görüntü olarak açıp doğrula. Uyarı varsa o sayfayı kendin belirle.

### 5. Kaydı yaz ve dosyaları hazırla

Her bölüm için bir kayıt dosyası oluştur. Yollar kayıt dosyasının klasörüne göredir. `tur` değeri `davet`, `kabul` ya da `sozlesme` olur; sözleşmede `yazar` yazılmaz.

```json
{
  "yazarlar": ["Ayşe Yılmaz", "Ali Işık"],
  "bolum_basligi": "Öğretimde Işık: İlk Çerçeve",
  "kitap_adi": "Örnek Kitap",
  "yil": 2026,
  "kitap_pdf": "kitaplar/ornek-kitap.pdf",
  "sayfalar": {"kapak": [1], "kunye": [2], "icindekiler": [4], "bolum": [26, 50]},
  "mektuplar": [
    {"tur": "davet", "yazar": "Ayşe Yılmaz", "dosya": "mektuplar/Y01_ayse_davet.pdf"},
    {"tur": "kabul", "yazar": "Ayşe Yılmaz", "dosya": "mektuplar/Y01_ayse_kabul.pdf"},
    {"tur": "davet", "yazar": "Ali Işık", "dosya": "mektuplar/Y01_ali_davet.pdf"},
    {"tur": "kabul", "yazar": "Ali Işık", "dosya": "mektuplar/Y01_ali_kabul.pdf"}
  ],
  "yayinevi": "Örnek",
  "yayinevi_belgesi": "yayinevi/belge.pdf",
  "yayinevi_sayfalari": [1, 2, 3],
  "cikti": "teslim/Y01"
}
```

```
python scripts/tesvik.py hazirla kayit-Y01.json
```

Klasöre şu dosyalar yazılır:

| Dosya | İçerik |
|---|---|
| `1.1 Kapak Sayfası` | Kitabın kapağı |
| `1.2 AD SOYAD DAVET` | Her yazar için ayrı dosya |
| `1.3 AD SOYAD KABUL` | Her yazar için ayrı dosya |
| `1.4 Sözleşme` | Varsa |
| `1.5 ISBN` | Künye ve içindekiler |
| `1.6 Kitap Bölümü` | Bölümün ilk sayfası |
| `1.7 YAYINEVİ Uluslararası Yayınevi Belgesi` | İmzalı yazı ve ilgili alanın kitap listesi |

- **Klasör adı:** `cikti` kısa olsun (ör. `teslim/Y01`). Windows 260 karakterden uzun yolları yükleme penceresinde açamayabilir.
- **Bölüm:** Üniversite bölümün tamamını istiyorsa kayda `"tam_bolum": true` ekle.
- **Yayınevi belgesi:** `yayinevi_sayfalari` alanına yalnızca imzalı yazıyı ve kullanıcının alanındaki kitap listesini yaz. Belgenin tamamını ayrı sakla, komisyon isterse verilir.

Betiğin çıktısını şöyle oku:

- `HATA`: Hiçbir dosya yazılmaz. Belgeyi düzelt, kaydı belgeye uydurmak için değiştirme.
- Boş alanlı mektubu kayda koyma, `mektuplar` listesinden çıkar. Diğer dosyalar yazılır, mektup eksik görünür.
- `EKSİK`: Eldeki dosyalar yazılır ama başvuru tamam değildir. Eksik mektubu iste, kayda ekle, komutu yeniden çalıştır.
- `UYARI`: Gözle denetle ve kullanıcıya bildir.

### 6. Puanı ve eksikleri bildir

[kurallar.md](kurallar.md) dosyasını oku ve puanı oradan hesapla. Yanıtta şunlar olsun:

| Bölüm | Kitap | Yazar sayısı | Uluslararası / ulusal puan | Eksik belge |
|---|---|---|---|---|

- Toplamı iki duruma göre de ver ve 30 puanlık eşikle karşılaştır. Yayınevinin uluslararası sayılıp sayılmayacağına üniversite komisyonu karar verir; kesin puan söyleme.
- Üniversitenin o yılki belge listesini sor. Bazısı bölümün ilk sayfasını, bazısı tamamını ister. Üniversitenin listesi bu skill'deki sıradan önce gelir.

### 7. Ortak yazara göndermeyi teklif et

Klasördeki dosyaların hepsi ortak yazarın başvurusunda da aynen kullanılır, mektuplar da buna dahildir. Yayının başka yazarı varsa, kullanıcı istemese de bir kez teklif et: "Belgeleri [ad]'a e-postayla göndermemi ister misin?" Kullanıcı istemezse yeniden sorma.

Ortak yazarın mektupları eksikse aynı e-postada onları da iste.

Yayın makaleyse betiği kullanma. Kullanıcının elindeki makale PDF'ini ve derginin tarandığını gösteren belgeyi ekle.

1. Adresi yayındaki yazar bilgilerinden al ya da kullanıcıya sor. Tahmin etme.
2. Alıcıyı, konuyu, metni ve eklerin adlarını kullanıcıya göster. Açık onay almadan gönderme.
3. Birden çok ortak yazar varsa her birine ayrı e-posta hazırla.
4. E-posta aracı yoksa ya da dosya ekleyemiyorsa metni kopyalanacak biçimde ver ve eklenecek dosyaların yollarını yaz. Eki olmayan e-postayı gönderme.

Örnek metin:

```
Konu: [Bölüm adı] için akademik teşvik belgeleri

Merhaba [Ad],
Ortak yazarı olduğumuz "[Bölüm adı]" için teşvik belgelerini numaralı dosyalar hâlinde ekte gönderiyorum. Başvuruda aynen kullanabilirsiniz.
[Eksik varsa: İki yazarın da davet ve kabul mektubu gerekiyor. Sizin adınıza olan davet ve kabul mektuplarını bana gönderebilir misiniz?]
İyi çalışmalar,
[Kullanıcının adı]
```
