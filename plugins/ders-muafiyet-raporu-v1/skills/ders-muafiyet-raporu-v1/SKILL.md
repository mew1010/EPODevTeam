---
name: ders-muafiyet-raporu-v1
description: Aftan, yatay/dikey geçişle ya da başka üniversiteden gelen öğrencinin Mersin Üniversitesi Ders Muafiyet Raporunu (MEÜ.EÖ.FR-034/02) Word olarak doldurur. Transkripti PDF ya da fotoğraftan okur, saydırılacak dersleri kullanıcıya sordurur, notları YÖK dönüşüm tablosuyla çevirir, saydırılacak ders yoksa boş tablolu form verir. Kullanıcı "muafiyet tablosu", "muafiyet raporu", "ders saydırma", "intibak tablosu", "ders muafiyeti", "aftan gelen öğrenci" ya da "transkripti muafiyet formuna işle" dediğinde kullanılır.
---
# Ders Muafiyet Raporu (MEÜ.EÖ.FR-034/02)

Formu `scripts/muafiyet.py` doldurur. Şablon `assets/muafiyet_sablon.docx`, kurumun formunun birebir kopyasıdır (logo, üst/alt bilgi, dipnotlar, imza tablosu). Word'ü elle ya da başka bir araçla yeniden kurma; kayıt dosyasını düzelt, betiği yeniden çalıştır. Çıktı her zaman **Word (.docx)** dosyasıdır.

Betiği skill klasöründeki tam yoluyla çağır (`python <skill-klasörü>/scripts/muafiyet.py ...`); aşağıda kısaca `scripts/muafiyet.py` yazıldı.

Öğrenci verisi kişisel veridir. Kayıt dosyasını ve çıktıyı kullanıcının çalışma klasörüne yaz; skill klasörüne ya da repoya yazma.

## İş akışı

**1. Belgeleri oku.** Kullanıcı transkripti, öğrenci bilgilerini ve varsa MEÜ ders planını PDF ya da fotoğraf olarak verir. Gerekenlerin hepsini çıkar:
- Öğrenci: ad soyad, öğrenci no, bölüm, program, örgün/ikinci öğretim, intibak sınıfı, ÖSS puanı ve not ortalaması, geçiş türü.
- Önceki üniversitedeki her ders: üniversite ve birim (enstitü, program) adı, yarıyıl, kod, ad, kredi/AKTS, harf notu, sayısal not.

Okuyamadığın, emin olmadığın ya da belgede olmayan her bilgiyi not et. Tahmin etme, benzer görünen değeri yazma.

**2. Saydırılacak dersleri sor.** Transkriptteki dersleri numaralı liste olarak göster (kod, ad, kredi/AKTS, not) ve kullanıcıya **hangilerinin saydırılacağını mutlaka sor**. Okuyamadığın hücreleri listede `?` ile göster ki kullanıcı seçerken görsün. Yalnız kullanıcının seçtiği dersler forma girer. Kendin seçme.
- Eğitim Programları ve Öğretim programında **en fazla 3 ders** saydırılır; betik 3'ten fazlasını kabul etmez. Kullanıcı daha fazla ders seçerse sınırı hatırlat ve hangi 3'ünün kalacağını sor; kendin eleme. Başka bir program için sınırı kullanıcıya sor ve `--en-fazla N` ile ver.
- Her seçilen ders için MEÜ'deki karşılığını (yarıyıl, kod, ad, kredi/AKTS) güncel MEÜ ders planından al. Eğitim Programları ve Öğretim Tezli YL için plan [mufredat/egitim-programlari-ve-ogretim-tezli-yl-2026.md](mufredat/egitim-programlari-ve-ogretim-tezli-yl-2026.md) dosyasındadır. AKTS'yi transkriptten değil plandan al; eski müfredatta AKTS farklı olabilir (ör. Temel İstatistik transkriptte 3 / 5, güncel planda 3 / 8). Başka programın planı yoksa ya da eşleşme belli değilse kullanıcıya sor.
- Kod sütunlarına her iki tarafta da uzun ders kodunu yaz (ör. `010201710058`); BİM kodunu (ör. `EPÖ 524`) yazma.
- Ders adlarını formdaki gibi baş harfleri büyük yaz (ör. "Temel İstatistik").
- Saydırılacak ders yoksa `"dersler": []` yaz. Form boş ders tablosuyla çıkar; bu geçerli bir sonuçtur.

**3. Notları çevir.** Formun dipnotlarına uy:
- **Harf** sütununa harf notu, **Rakam** sütununa o harfin katsayısı yazılır (kullanıcı kararı). MEÜ'nün harf notu tablosu (MEÜ Başarı Takip Çizelgesi'nde basılı, 2026):

  | Harf | Katsayı | Puan |
  |---|---|---|
  | AA | 4.00 | 90–100 |
  | BA | 3.50 | 80–89 |
  | BB | 3.00 | 70–79 |
  | CB | 2.50 | 65–69 |
  | CC | 2.00 | 60–64 |
  | DC | 1.50 | 55–59 |
  | DD | 1.00 | 50–54 |
  | FD | 0.50 | 40–49 |
  | FF | 0.00 | 0–39 |

  F1, F2 = 0.00; BL Başarılı, BZ Başarısız, MF Muaf (katsayısız). Önceki üniversitenin yalnız 100'lük puanı varsa MEÜ harfi bu aralıklardan bulunur; sonucu özet tabloda göster. Kayıtta `rakam` alanını `null` bırakırsan betik katsayıyı harften yazar; 100'lük puanı Rakam sütununa yazma.
- Önceki üniversite AA–FF sistemini kullanıyorsa MEÜ harfi aynı harftir.
- Önceki üniversite farklı bir sistem (5'lik, yalnız 100'lük, "Geçti/G") kullanıyorsa MEÜ harfini uydurma. 100'lük puan varsa onu esas alıp yukarıdaki aralıklardan harfi bul (dipnot \*\*\*); yalnız 4'lük not varsa 100'lük karşılığını YÖK tablosundan bul (dipnot \*\*\*\*). "Geçti/G" gibi puansız notlarda harfi kullanıcıya sor:
  ```
  python scripts/muafiyet.py not --dortluk 3.10     # -> 100'lük 79.00
  python scripts/muafiyet.py not --yuzluk 79        # -> 4'lük 3.10
  ```
  `--yuzluk` YÖK'ün yayımladığı bir tablo değildir, 4'lük→100'lük tablonun geriye okunmasıdır; çıkan değeri kullanıcıya onaylat. Notlar "3,10" ya da "3.10" yazılabilir.

YÖK tablosu (4'lük Sistemdeki Notların 100'lük Sistemdeki Karşılıkları) 1,00 = 30 ile 4,00 = 100 arasında doğrusaldır ve değer iki haneye kesilir, yuvarlanmaz. Betik bu kuralı uygular ve yayımlanmış değerlerle test edilmiştir (2,00 = 53,33; 3,00 = 76,66; 3,50 = 88,33).

**4. Kayıt dosyasını yaz.** `ornek-kayit.json` biçiminde, kullanıcının klasörüne (ör. `muafiyet-kayit.json`):
- Bütün değerler tırnak içinde metin olur (`"3.50"`, `"3 / 7"`); sayı yazma.
- Bilinmeyen alan `null` kalır. Betik `null` ya da `""` gördüğünde Word üretmez.
- Yalnız iki alan, kullanıcı boş kalsın derse `""` olabilir: ÖSS puanı ve not ortalaması (örnek formda boş) ve öğrenci no (yeni kayıtta numara henüz belli değilse; formda elle yazılır). Transkriptteki eski öğrenci numarasını yeni numara diye yazma.
- `gecis_turu`: `yatay`, `dikey` ya da `yeni_kayit`.
- Aftan dönen öğrenci için kullanıcının yerleşik uygulaması: Yeni Kayıt Yaptıran Öğrenci (`yeni_kayit`), Örgün, 1. Sınıf, ÖSS puanı boş. Bunları öner ve 5. adımdaki özet tabloda göster; durum farklı görünüyorsa sor.
- `kredi_akts` formdaki gibi `"3 / 7"`, yarıyıl `"I."`, `"II."` biçiminde yazılır.
- `komisyon` isteğe bağlıdır (`baskan`, `uye1`, `uye2`). Verilmezse imza tablosunda "Adı Soyadı" kalır.

**5. Eksikleri sor.**
```
python scripts/muafiyet.py kontrol muafiyet-kayit.json
```
Listedeki her eksiği ve 1. adımda okuyamadığın her bilgiyi tek mesajda kullanıcıya sor. Ardından forma girecek bilgileri kısa bir tabloyla göster ve onay iste. **Kullanıcı eksikleri tamamlayıp onay vermeden son Word dosyasını verme.**

**6. Word'ü üret.**
```
python scripts/muafiyet.py doldur muafiyet-kayit.json -o "Muafiyet_Raporu_<Ad_Soyad>.docx"
```
LibreOffice varsa (`soffice --headless --convert-to pdf`) PDF'e çevirip sayfaya bak: taşan ya da kesilen hücre var mı? PDF yalnız kontrol içindir, kullanıcıya Word dosyasını ver. Ders sayısı ya da uzun üniversite adları yüzünden imza tablosu 2. sayfaya geçebilir; örnek formda da böyledir. Başlık satırları her sayfada tekrarlanır, imza tablosu bölünmez.

**7. Teslim.** Word dosyasını ver ve kısaca yaz: kaç ders saydırıldı, hangi notlar YÖK tablosuyla çevrildi, kullanıcının onayladığı varsayımlar neler.

## Notlar

- Betik `lxml` ister (`pip install lxml`).
- Testler: `cd scripts && python -m pytest -q -p no:cacheprovider test_muafiyet.py`
- Form sürümü değişirse yeni formu şablon olarak koy; betik etiketleri ("ADI SOYADI" vb.) ve tablo sırasını (bilgi, ders, imza) bekler. Şablona gerçek öğrenci bilgisi koyma.
