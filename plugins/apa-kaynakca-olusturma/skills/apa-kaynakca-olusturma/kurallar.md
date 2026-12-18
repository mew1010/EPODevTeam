# Kayıt alanları, betiğin kapsamadığı türler ve özel durumlar

Bu dosyadaki şablonla kaynağı yaz, sonra `"type": "hazir"` kaydı olarak `kayitlar.json`'a ekle. Sıralama ve atıf için kayıtta `authors` ve `year` bulunmalıdır. İtalik `*...*` ile gösterilir. Köşeli ayraç içindeki tanım ([Film], [Video] vb.) italik yazılmaz. Türkçe çıktıda tanımlar Türkçe yazılır ([Film], [Video], [Basın bülteni], [Bildiri sunumu], [Poster sunumu]); bu Türkçe karşılıklar yaygın uygulamadır, el kitabında yer almaz.

## İçindekiler
0. Kayıt alanları
1. Genel kurallar
2. Süreli yayın özel durumları
3. Kitap özel durumları
4. Gri literatür
5. Kongre
6. Eleştiri, yayımlanmamış eser, veri, yazılım, test
7. Görsel-işitsel eserler
8. Sosyal medya ve web
9. Yasal kaynaklar
10. Metin içi atıf özel durumları
11. Metin içi atıf: betiğin tablosu dışında kalanlar

## 0. Kayıt alanları
Yalnızca bilinen alanları yaz. Türler: `article`, `book`, `chapter`, `report`, `thesis`, `conference`, `webpage`, `preprint`, `dataset`, `hazir`.

```json
{"id": "k7", "type": "thesis",
 "authors": [{"family": "Demir", "given": "Ece"}, {"name": "Türk Eğitim Derneği"}],
 "year": "2019", "month": 3, "day": 5,
 "title": "Üstbiliş ve okuma", "translated_title": null, "keep_caps": ["Türkiye"],
 "container": "Dergi, kitap ya da site adı", "volume": "12", "issue": "3", "pages": "45-67", "article_number": "e123",
 "editors": [], "container_editors": [], "translators": [], "edition": "2", "report_no": "12",
 "publisher": ["Pegem Akademi"], "doi": "10.xxxx/yyy", "url": "https://...", "retrieved": "2025-03-01",
 "thesis_kind": "doctoral|masters", "published": true, "publication_no": "612345",
 "institution": "Hacettepe Üniversitesi", "archive": "YÖK Ulusal Tez Merkezi",
 "conference": "Kongre adı", "location": "Ankara, Türkiye", "date_text": "2024, 12–14 Eylül",
 "description": "Bildiri sunumu", "original_year": "1900", "advance_online": false, "abbr": "MEB", "lang": "tr",
 "kontrol_edildi": true}
```

- `year`: yıl yoksa yazma (t.y. / n.d. olur). Kabul edilmiş ama yayımlanmamış eserde `"in press"`.
- `editors`: yazar yerine geçen editörler (düzenlenmiş kitap). `container_editors`: bölümün yer aldığı kitabın editörleri.
- `retrieved`: yalnızca içeriği değişen ve arşivlenmeyen sayfalarda (Bölüm 9.16).
- `date_text`: tarih alışılmış biçimde değilse (kongre tarih aralığı) ayracın içini olduğu gibi yaz.
- `abbr`: kurum yazarın kısaltması metinde kullanılacaksa (Bölüm 8.21).
- `kontrol_edildi`: kaydın uyarılarını denetledin; uyarılar bir daha çıkmaz.
- YÖK tezi: `"type": "thesis", "publication_no": <tez no>, "archive": "YÖK Ulusal Tez Merkezi"` → `(Tez No. ...) [Doktora tezi, Üniversite]. YÖK Ulusal Tez Merkezi.`
- `hazir`: `{"id", "type": "hazir", "ref": "tam kaynak", "authors": [...], "year": "..."}`. Sıralama ve atıf için yazar ve yıl gerekir. Türkçe çıktıda yazarlar arasına virgülsüz "ve" yaz (Yılmaz, A., Kaya, B. ve Demir, C.); `--ampersand` kullanılıyorsa "&". Baskı "2. baskı", makale numarası yalnızca "e0209899" yazılır.

## 1. Genel kurallar
- Her kaynağın dört ögesi vardır: yazar, tarih, başlık, kaynak. Her ögenin sonuna nokta konur. DOI ya da URL'nin sonuna nokta konmaz (Bölüm 9.5).
- Eksik öge (Tablo 9.1):
  - Yazar yoksa başlık yazarın yerine geçer.
  - Tarih yoksa n.d. ya da t.y. yazılır.
  - Başlık yoksa köşeli ayraç içinde [Eserin tanımı] verilir.
  - Kaynağa ulaşılamıyorsa kaynakçaya girmez, kişisel iletişim olarak atıf yapılır.
- Kaynağın biçimi, erişim yoluna göre değil belge türüne göre seçilir. Web sayfası türü yalnızca başka bir tür uymadığında kullanılır (Bölüm 9.2).
- DOI varsa URL yazılmaz. Basılı eserin DOI'si yoksa URL de yazılmaz. Akademik veri tabanı adı (EBSCO, ProQuest, JSTOR, Google Scholar vb.) yazılmaz. ISBN ve ISSN yazılmaz (Bölüm 9.30, 9.34).
- İçeriği değişen ve arşivlenmeyen sayfada erişim tarihi yazılır: Retrieved March 1, 2025, from URL / 1 Mart 2025 tarihinde URL adresinden erişildi.
- Yayıncı adı eserde göründüğü gibi yazılır. Inc., Ltd., LLC atılır. Yazar ile yayıncı aynıysa yayıncı yazılmaz (Bölüm 9.29).

## 2. Süreli yayın özel durumları
- Dergi, gazete ya da blog yazısı: yıl, ay ve gün verilir, örneğin (2019, January 3). Cilt ve sayı yoksa yazılmaz: *The New York Times*. Basılı gazetede sayfa eklenir: *The New York Times*, C1. Betikte `type: article` ve `month`/`day` alanlarıyla üretilir.
- Özel sayı (Örnek 12): `Editör, A. (Ed.). (2018). Başlık [Special issue]. *Dergi*, *73*(4).` Özel bölümde sayfa aralığı da verilir.
- Yeniden basılmış makale (Örnek 11): okunan sürüm yazılır, sonuna şu eklenir: (Reprinted from "Özgün başlık," 1981, *Dergi*, *51*[3], 391–402, https://doi.org/...). Atıf: (Shore, 1981/2014).
- Yorum (Örnek 18): yorumun ilk 20 sözcüğü yazılır, ardından [Comment on the article "Makale başlığı"] eklenir. Bağlantı doğrudan yoruma verilir.
- Başyazı (Örnek 19): başlıktan sonra [Editorial] eklenir.
- Cochrane ve UpToDate makaleleri dergi makalesi gibi yazılır. UpToDate için erişim tarihi eklenir.

## 3. Kitap özel durumları
- Çok ciltli eser (Örnek 30): cildin adı yoksa `*Başlık* (5th ed., Vol. 1).` yazılır. Adı varsa `*Ana başlık: Vol. 1. Cilt başlığı*.` yazılır.
- Dizi adı yazılmaz (Bölüm 9.20).
- Tanı el kitabı (Örnek 32): `American Psychiatric Association. (2013). *Diagnostic and statistical manual of mental disorders* (5th ed.). https://doi.org/...`
- Sözlük ve ansiklopedi maddesi (Örnek 47-49): `Kurum. (n.d.). Madde. In *Sözlük adı*. Retrieved ..., from URL`. Vikipedi'de kalıcı bağlantı (oldid) kullanılır, erişim tarihi gerekmez.
- Dini eser (Örnek 35): yazarsız kabul edilir. Eski eser (Örnek 36): `Aristotle. (1994). *Poetics* (S. H. Butcher, Trans.). Yayıncı. URL (Original work published ca. 350 B.C.E.)`.
- Seslendirilmiş kitap ancak içerik farklıysa ya da ondan alıntı yapılıyorsa belirtilir: `(K. Mazur, Narr.) [Audiobook]`.
- Kapağında editör adı geçen yazarlı kitap: `*Başlık* (D. Wright, Ed.).` Betikte `book_editors` alanıyla üretilir.
- Derleme kitaptaki daha önce yayımlanmış eser (Örnek 46): bölüm gibi yazılır, sonuna (Original work published 1948) eklenir.
- Başka kitaptan yeniden basılmış bölüm (Örnek 44): sonuna (Reprinted from *Kitap*, pp. 113–123, by F. Richardson, Ed., 1973, Yayıncı) eklenir.

## 4. Gri literatür
- Basın bülteni, politika özeti, meslek ahlakı yönergesi: `Kurum. (2019, February 14). *Başlık* [Press release]. URL`
- Proje ya da hibe (Örnek 56): `Blair, C. B. (Principal Investigator). (2015–2020). *Proje adı* (Project No. 5R01...) [Grant]. Kurum. URL`. TÜBİTAK projesinde "Proje No." kullanılır.
- Kurum içi çalışma grubu adı özel addır, büyük harfle yazılır.

## 5. Kongre
- Bildiri, poster ya da oturum: `Sunan, A. (2017, July 12–15). *Başlık* [Paper presentation]. Kongre Adı, Şehir, Ülke. URL`. Tarih kongrenin tüm günlerini kapsar. Betikte `type: conference`, `date_text: "2017, July 12–15"` ve `description` alanlarıyla üretilir. Konum: Ankara, Türkiye ya da New York, NY, United States.
- Sempozyum (Örnek 63): `Katkı başlığı. In A. M. Başkan (Chair), *Sempozyum adı* [Symposium]. Kongre, Konum.`
- Bir dergide ya da kitapta yayımlanmış bildiri kitabı, makale ya da bölüm olarak yazılır.

## 6. Eleştiri, yayımlanmamış eser, veri, yazılım, test
- Eleştiri (Örnek 67-69): yayımlandığı türe göre yazılır. Başlıktan sonra [Review of the book *Kitap adı*, by A. Yazar] eklenir. Film için [Review of the film *Ad*, by E. Brodsky, Dir.] yazılır.
- Yayımlanmamış ya da gönderilmiş makale: `*Başlık* [Unpublished manuscript]` ya da [Manuscript submitted for publication]. Ardından bölüm ve üniversite yazılır. Dergi adı yazılmaz.
- ERIC belgesi: `*Başlık* (ED545393). ERIC. URL`.
- Veri seti: `*Başlık* (Version 1) [Data set]. Yayıncı. DOI`. Betikte `type: dataset` ile üretilir. Yayımlanmamış ham veri için tanım [Unpublished raw data] olur.
- Yazılım (yaygın olanlar hariç; SPSS, R ve Word için kaynak gösterilmez): `*Ad* (Version 3.3) [Computer software]. Yayıncı. URL`. Mobil uygulama için [Mobile app] yazılır, ardından App Store ya da Google Play Store gelir.
- Test ya da ölçek: varsa el kitabı ya da makalesi yazılır. Test başlığı büyük harfle (başlık düzeninde) yazılır. Veri tabanı kaydı için [Database record]. PsycTESTS kullanılır.

## 7. Görsel-işitsel eserler
Yazar rolü parantez içinde verilir: (Director), (Executive Producer), (Host), (Writer & Director). Türkçede (Yönetmen), (Yapımcı), (Sunucu) yazılır.
- Film: `Forman, M. (Director). (1975). *One flew over the cuckoo's nest* [Film]. United Artists.`
- Dizi: `(2002–2008). *Ad* [TV series]. Yapım şirketi.` Dizi sürüyorsa (2015–present) yazılır.
- Bölüm: `Yazar, A. (Writer), & Yönetmen, B. (Director). (2017, January 11). Bölüm adı (Season 3, Episode 12) [TV series episode]. In A. Yapımcı (Executive Producer), *Dizi adı*. Şirket.`
- YouTube: videoyu yükleyen kişi ya da kurum yazar olur. `Kurum. (2018, December 6). *Başlık* [Video]. YouTube. URL`. Kullanıcı adı köşeli ayraçla eklenir: `Fogarty, M. [Grammar Girl].`
- TED konuşması: TED sitesinden alınmışsa konuşmacı, YouTube'dan alınmışsa TED yazar olur.
- Web semineri: `*Başlık* [Webinar]. Kurum. URL`. Kaydı yoksa kişisel iletişim olarak gösterilir.
- Podcast: `Sunucu, A. (Host). (2011, August 12). Bölüm (No. 443) [Audio podcast episode]. In *Podcast adı*. Şirket. URL`
- Şarkı ya da albüm: `Sanatçı. (2016). *Albüm* [Album]. Plak şirketi.` Şarkı için: `Şarkı [Song]. On *Albüm*. Şirket.` yazılır. Klasik eserde besteci yazar olur ve sona (Original work published 1804) eklenir.
- Söyleşi arşivi: söyleşi yapılan kişi yazar olur, tanım [Interview] olur.
- Sanat eseri: `Sanatçı. (1930). *Ad* [Painting]. Müze, Şehir, Ülke. URL`
- Fotoğraf, harita, infografik ve küçük resim için [Photograph], [Map], [Infographic], [Clip art] kullanılır. Adı olmayan eserde başlık yerine [Tanım] yazılır.
- Ders sunusu: `*Başlık* [PowerPoint slides]. Site adı. URL`. Öğrenme yönetim sisteminde giriş sayfasının URL'si verilir.

## 8. Sosyal medya ve web
- Gönderi: `Ad, A. [@kullanici]. (2018, June 29). *Gönderinin ilk 20 sözcüğü* [Image attached] [Tweet]. Twitter. URL`. Yazım, emoji ve etiketler değiştirilmez.
- Facebook gönderisi için [Status update] kullanılır. Instagram için [Photograph] ya da [Video] kullanılır. Forum için [Online forum post] kullanılır.
- Profil ya da sayfa: `(n.d.). *Home* [Facebook page]. Facebook. Retrieved ..., from URL`
- Web sayfası betikte üretilir (`type: webpage`). Haber sitesindeki yazı da web sayfası olarak yazılır (CNN, BBC News). Gazete ve dergi siteleri ise süreli yayın olarak yazılır.
- Sitenin tamamından genel olarak söz ediliyorsa kaynak gösterilmez, metinde adı ve ayraç içinde URL'si verilir (Bölüm 8.22).

## 9. Yasal kaynaklar (Bölüm 11)
El kitabında yalnızca ABD ve BM örnekleri vardır. Sıra: başlık, kaynak, tarih. Atıf başlık ve yıldan oluşur.
- Dava: `Brown v. Board of Education, 347 U.S. 483 (1954). URL`. Atıf: (*Brown v. Board of Education*, 1954). Dava adı metinde italik yazılır.
- Yasa: `Americans With Disabilities Act of 1990, 42 U.S.C. § 12101 et seq. (1990). URL`. Atıf: (Americans With Disabilities Act, 1990).
- Anayasa maddesi: `U.S. Const. art. I, § 3.` Anayasanın tamamı için kaynak gösterilmez.
- Antlaşma: `United Nations Convention on the Rights of the Child, November 20, 1989, URL`
- Patent: `Mucit, A. (2016). *Başlık* (U.S. Patent No. 9,367,592). U.S. Patent and Trademark Office. URL`
- Türk mevzuatı el kitabında yer almaz. Yaygın uygulamada şu biçim kullanılır: `Kişisel Verilerin Korunması Kanunu, 6698 sayılı Kanun (2016). Resmî Gazete (Sayı: 29677). URL`. Atıf: (Kişisel Verilerin Korunması Kanunu, 2016). Bu biçimi kullanıcıya varsayım olarak bildir.

## 10. Metin içi atıf özel durumları
- Çeviri ya da yeniden yayım: (Freud, 1900/1953). Betik `original_year` alanıyla bu biçimi üretir.
- Dava ve yasa: başlık ve yıl kullanılır. Başlık uzunsa kısaltılır.
- Kaynağın belirli bir kısmı: (Yazar, 2019, s. 10), (Yazar, 2017, Bölüm 3), (Yazar, 2020, Tablo 1), (Yazar, 2012, 1:30:40). İngilizcede p., Chapter 3, Table 1 yazılır.
- Kutsal ya da klasik metin: sayfa yerine bölüm ve ayet numarası verilir: (King James Bible, 1769/2017, 1 Cor. 13:1).
- Araştırma katılımcısından alıntı kaynakçaya girmez, metinde katılımcıdan alındığı belirtilir.
- 40 sözcük ve üzeri alıntı blok olarak verilir: tırnak işareti kullanılmaz, 0,5 inç girinti verilir ve atıf son noktalama işaretinden sonra yazılır.

## 11. Metin içi atıf: betiğin tablosu dışında kalanlar
- Aynı ayraçta birden çok kaynak kaynakçadaki sırayla dizilir, noktalı virgülle ayrılır: (Akın, 2019; Yılmaz vd., 2020). Aynı yazarın eserleri yıl sırasıyla: (Zhou, t.y., 2016, baskıda).
- Doğrudan alıntıda sayfa her zaman verilir: (Yılmaz, 2020, s. 15), ss. 15–17. İngilizcede p./pp. Sayfa yoksa paragraf (para. 3 / paragraf 3), başlık ya da zaman damgası.
- İkincil kaynak: (Rabbitt, 1982, akt. Lyon vd., 2014); İngilizcede "as cited in". Kaynakçaya yalnızca okunan eser girer.
- Kişisel iletişim kaynakçaya girmez: (A. Kaya, kişisel iletişim, 3 Mart 2024); İngilizcede "personal communication, March 3, 2024".
- Anlatı içi atıf aynı paragrafta tekrarlanıyorsa sonrakilerde yıl yazılmaz; ayraç içinde yıl hep yazılır.
- Türkçe karşılıklar (akt., kişisel iletişim, Erken görünüm, Orijinal eser ... yılında yayımlandı, ... tarihinde ... adresinden erişildi) yaygın Türkçe uygulamadır; el kitabında yer almaz.
