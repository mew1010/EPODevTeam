---
name: ders-muafiyet-raporu-v2
description: Mersin Üniversitesi muafiyet formlarını transkriptten Word olarak doldurur. Aftan dönen öğrenci için "Af Öğrencisi Sorumluluk Belirleme Formu"nu; yatay/dikey geçişle ya da başka üniversiteden gelen öğrenci için "Ders Muafiyet Raporu"nu (MEÜ.EÖ.FR-034/02) hazırlar. Transkripti PDF ya da fotoğraftan okur, saydırılacak dersleri kullanıcıya sordurur, notları MEÜ harf tablosu ve YÖK dönüşüm tablosuyla çevirir, saydırılacak ders yoksa boş tablolu form verir. Kullanıcı "muafiyet tablosu", "muafiyet raporu", "af formu", "af sorumluluk formu", "ders saydırma", "intibak tablosu", "ders muafiyeti", "aftan gelen öğrenci", "yatay geçiş muafiyeti" ya da "transkripti muafiyet formuna işle" dediğinde kullanılır.
---
# MEÜ Muafiyet Formları

Formları `scripts/muafiyet.py` doldurur. Şablonlar kurumun formlarının birebir kopyasıdır (logo, üst/alt bilgi, dipnotlar, imza). Word'ü elle ya da başka bir araçla yeniden kurma; kayıt dosyasını düzelt, betiği yeniden çalıştır. Çıktı her zaman **Word (.docx)** dosyasıdır.

Betiği skill klasöründeki tam yoluyla çağır (`python <skill-klasörü>/scripts/muafiyet.py ...`); aşağıda kısaca `scripts/muafiyet.py` yazıldı.

Öğrenci verisi kişisel veridir. Kayıt dosyasını ve çıktıyı kullanıcının çalışma klasörüne yaz; skill klasörüne ya da repoya yazma.

## Hangi form?

| Öğrenci | Form | Kayıtta | Şablon | Örnek kayıt |
|---|---|---|---|---|
| **Aftan dönen** | Af Öğrencisi Sorumluluk Belirleme Formu | `"form": "af"` | `assets/af_sablon.docx` | `ornek-af-kayit.json` |
| Yatay / dikey geçiş, başka üniversiteden gelen | Ders Muafiyet Raporu (MEÜ.EÖ.FR-034/02) | `"form": "muafiyet"` | `assets/muafiyet_sablon.docx` | `ornek-kayit.json` |

Af ile ilgili her çıktı af formuyla verilir. Öğrencinin hangi yoldan geldiği belli değilse sor.

## İş akışı (iki form için ortak)

**1. Belgeleri oku.** Kullanıcı transkripti, öğrenci bilgilerini ve varsa MEÜ ders planını PDF ya da fotoğraf olarak verir. Formun istediği her bilgiyi çıkar (alanlar aşağıda, forma göre). Okuyamadığın, emin olmadığın ya da belgede olmayan her bilgiyi not et. Tahmin etme, benzer görünen değeri yazma.

**2. Saydırılacak dersleri sor.** Transkriptteki dersleri numaralı liste olarak göster (kod, ad, kredi/AKTS, puan, not) ve kullanıcıya **hangilerinin saydırılacağını mutlaka sor**. Okuyamadığın hücreleri listede `?` ile göster ki kullanıcı seçerken görsün. Yalnız kullanıcının seçtiği dersler forma girer. Kendin seçme.
- Eğitim Programları ve Öğretim programında **en fazla 3 ders** saydırılır; betik 3'ten fazlasını kabul etmez. Kullanıcı daha fazla ders seçerse sınırı hatırlat ve hangi 3'ünün kalacağını sor; kendin eleme. Başka bir program için sınırı kullanıcıya sor ve `--en-fazla N` ile ver.
- Her seçilen dersin MEÜ'deki (yeni) karşılığını güncel MEÜ ders planından al. Eğitim Programları ve Öğretim Tezli YL için plan [mufredat/egitim-programlari-ve-ogretim-tezli-yl-2026.md](mufredat/egitim-programlari-ve-ogretim-tezli-yl-2026.md) dosyasındadır. AKTS'yi transkriptten değil plandan al; eski müfredatta AKTS farklı olabilir (ör. Temel İstatistik transkriptte 3 / 5, güncel planda 3 / 8). Başka programın planı yoksa ya da eşleşme belli değilse kullanıcıya sor.
- "Kodu" sütunlarına uzun ders kodunu yaz (ör. `010201710058`).
- Ders adlarını formdaki gibi baş harfleri büyük yaz (ör. "Temel İstatistik").
- Saydırılacak ders yoksa `"dersler": []` yaz. Form boş ders tablosuyla çıkar; bu geçerli bir sonuçtur.

**3. Notları belirle.** MEÜ'nün harf notu tablosu (MEÜ Başarı Takip Çizelgesi'nde basılı, 2026):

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

F1, F2 = 0.00; BL Başarılı, BZ Başarısız, MF Muaf (katsayısız).
- Önceki öğrenim AA–FF sistemindeyse MEÜ harfi aynı harftir.
- Farklı bir sistemde (5'lik, yalnız 100'lük, "Geçti/G") MEÜ harfini uydurma. 100'lük puan varsa harfi yukarıdaki aralıklardan bul. Yalnız 4'lük not varsa 100'lük karşılığını YÖK tablosundan bul. "Geçti/G" gibi puansız notlarda harfi kullanıcıya sor.
  ```
  python scripts/muafiyet.py not --dortluk 3.10     # -> 100'lük 79.00
  python scripts/muafiyet.py not --yuzluk 79        # -> 4'lük 3.10
  ```
  YÖK tablosu (4'lük Sistemdeki Notların 100'lük Sistemdeki Karşılıkları) 1,00 = 30 ile 4,00 = 100 arasında doğrusaldır ve değer iki haneye kesilir, yuvarlanmaz (2,00 = 53,33; 3,00 = 76,66; 3,50 = 88,33). `--yuzluk` YÖK'ün yayımladığı bir tablo değildir, geriye okumadır; çıkan değeri kullanıcıya onaylat. Notlar "3,10" ya da "3.10" yazılabilir.

**4. Kayıt dosyasını yaz.** Formun örnek kaydı biçiminde, kullanıcının klasörüne (ör. `af-kayit.json`):
- Af kaydında `"form": "af"` zorunludur; yazılmazsa betik kaydı Ders Muafiyet Raporu sanar.
- Bütün değerler tırnak içinde metin olur (`"90"`, `"3 / 7"`); sayı yazma.
- Bilinmeyen alan `null` kalır. Betik `null` ya da `""` gördüğünde Word üretmez; yalnız aşağıda "boş olabilir" denen alanlar, kullanıcı onaylarsa `""` olur.
- Alanlar forma göre aşağıdadır.

**5. Eksikleri sor.**
```
python scripts/muafiyet.py kontrol af-kayit.json
```
Listedeki her eksiği ve 1. adımda okuyamadığın her bilgiyi tek mesajda kullanıcıya sor. Ardından forma girecek bilgileri kısa bir tabloyla göster ve onay iste. **Kullanıcı eksikleri tamamlayıp onay vermeden son Word dosyasını verme.**

**6. Word'ü üret.**
```
python scripts/muafiyet.py doldur af-kayit.json -o "Af_Sorumluluk_<Ad_Soyad>.docx"
python scripts/muafiyet.py doldur muafiyet-kayit.json -o "Muafiyet_Raporu_<Ad_Soyad>.docx"
```
LibreOffice varsa (`soffice --headless --convert-to pdf`) PDF'e çevirip sayfaya bak: taşan ya da kesilen hücre var mı? PDF yalnız kontrol içindir, kullanıcıya Word dosyasını ver.

**7. Teslim.** Word dosyasını ver ve kısaca yaz: kaç ders saydırıldı, hangi notlar çevrildi, kullanıcının onayladığı varsayımlar neler.

## Af formu alanları (`"form": "af"`)

Öğrenci (`ogrenci`):
- `enstitu` (ör. "Eğitim Bilimleri Enstitüsü"), `anabilim_dali` (ör. "Eğitim Bilimleri Anabilim Dalı"), `program` (ör. "Eğitim Programları ve Öğretim Tezli Yüksek Lisans Programı"): öğrencinin öğrenime devam edeceği birim.
- `sinif_seviye`: varsayılan "Yüksek Lisans / 1. Sınıf".
- `eski_no`, `yeni_no`: formda "eski / yeni" diye tek hücrede yazılır. Eski no transkriptteki numaradır. Yeni no çoğu zaman henüz belli değildir; kullanıcı onaylarsa `""` kalır ve elle yazılır. **Boş olabilir.**
- `tc_kimlik_no`: transkriptten alınır. Belgede yoksa kullanıcı onayıyla `""`. **Boş olabilir.** Yalnız Word çıktısına yazılır.
- `ad_soyad`: büyük harfle (ör. "NESLİHAN SERBES").

Dersler (`dersler`), "Önceki Öğreniminde Başarılı Olduğu Derslere İstinaden Muaf Sayılan Dersler" tablosuna girer:
- `eski`: `bim_kodu` (transkriptteki BİM kodu, ör. "EPÖ 501"; boş olamaz), `kod` (uzun kod), `ad`.
- `yeni`: `bim_kodu` (ders planında görünmüyorsa kullanıcı onayıyla `""`, elle yazılır; **boş olabilir**), `kod`, `ad`, `puan` (transkriptteki 100'lük puan, ör. "90"), `not` (harf notu, ör. "AA").

**"Önceki Öğreniminde Başarısız Olduğu ve Almadığı Derslere İstinaden Alacağı Dersler" tablosu boş bırakılır** (kullanıcı kararı). Betik bu tabloya dokunmaz.

İmza (`imza`, isteğe bağlı): `ad`, `unvan`. Verilmezse şablondaki "Prof.Dr.Tuğba YANPAR / Anabilim Dalı Başkanı" kalır. Anabilim dalı başkanı değiştiyse kullanıcıdan alıp buraya yaz.

Satır sayısı: formda 5 satır vardır; ders azsa kalanlar boş kalır, çoksa satır eklenir.

## Ders Muafiyet Raporu alanları (`"form": "muafiyet"`)

Öğrenci (`ogrenci`): `ad_soyad`, `ogrenci_no` (yeni kayıtta bilinmiyorsa kullanıcı onayıyla `""`; **boş olabilir**; transkriptteki eski numarayı yeni numara diye yazma), `bolum`, `program`, `ogretim` (Örgün / İkinci Öğretim), `intibak_sinifi` (ör. "1. Sınıf"), `oss_puani_ortalama` (**boş olabilir**; örnek formda boş), `gecis_turu` (`yatay`, `dikey` ya da `yeni_kayit`).

Dersler (`dersler`): `universite_birim` (ör. "Mersin Üniversitesi Eğitim Bilimleri Enstitüsü – Eğitim Programları ve Öğretim Tezli YL Programı"), `onceki` ve `meu`, her biri `yy` ("I.", "II."), `kod` (uzun kod; BİM kodu yazılmaz), `ad`, `kredi_akts` ("3 / 8"), `harf`, `rakam`.
- **Rakam** sütununa harfin katsayısı yazılır (kullanıcı kararı). `rakam` alanını `null` bırakırsan betik katsayıyı harften yazar; 100'lük puanı Rakam sütununa yazma.

`komisyon` isteğe bağlıdır (`baskan`, `uye1`, `uye2`). Verilmezse imza tablosunda "Adı Soyadı" kalır.

Sayfa: ders sayısı ya da uzun üniversite adları yüzünden imza tablosu 2. sayfaya geçebilir; örnek formda da böyledir. Başlık satırları her sayfada tekrarlanır, imza tablosu bölünmez.

## Notlar

- Betik `lxml` ister (`pip install lxml`).
- Testler: `cd scripts && python -m pytest -q -p no:cacheprovider test_muafiyet.py`
- Form sürümü değişirse yeni formu şablon olarak koy; betik etiketleri ("ADI SOYADI", "Adı Soyadı" vb.) ve tablo sırasını bekler. Şablona gerçek öğrenci bilgisi koyma.
