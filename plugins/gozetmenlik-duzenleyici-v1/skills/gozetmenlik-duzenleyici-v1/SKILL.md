---
name: "gozetmenlik-duzenleyici-v1"
description: "Karışık sınav gözetmenlik listesinden (Excel) kullanıcının kendi görevlerini ayıklar, tarihe göre sıralar, gereksiz sütunları kaldırır, sonucu ilk listeyle karşılaştırır ve yeni bir Excel olarak verir. Kullanıcı gözetmenlik listesi, gözetmenlik programı, sınav görevleri ya da 'gözetmenliklerimi çıkar', 'bana düşen sınavlar', 'vize/final gözetmenliği' dediğinde veya gözetmen sütunu olan bir sınav listesi yüklediğinde kullan."
---

# Gözetmenlik Düzenleyici

Bölümden gelen listede herkesin gözetmenliği bir aradadır ve aynı sınav her şube için ayrı satıra yazılmıştır. Bu skill kullanıcının görevlerini ayıklar, aynı oturumun satırlarını tek görevde birleştirir ve en yakın tarihten en uzağa sıralar.

İşi `scripts/gozetmenlik.py` yapar, sonucu `scripts/kontrol.py` ilk listeyle karşılaştırır. Satırları elle ayıklama ya da sayma: yüzlerce satırda bir sınavı atlamak kolaydır ve kullanıcı görevini kaçırır.

## Hazırlık

Aşağıdaki `scripts/` yolu bu skill'in klasörüne göredir. Komutlar `python3` ile yazıldı, Windows'ta yerine `py -3` kullan.

Betik Python 3.8+ ve `openpyxl` ister. `python3 --version` ya da Windows'ta `py -3 --version` ile kontrol et; Windows'ta `python` komutu yalnızca Microsoft Store'a yönlendiriyor olabilir. Python ya da `openpyxl` yoksa kurmadan önce kullanıcıya sor.

## Adımlar

### 1. Listeyi ve adı al

Kullanıcı vermediyse sınav listesini Excel (.xlsx) olarak, adını da listede geçtiği gibi iste. İkisini tek mesajda sor. Adı hafızadan ya da hesap bilgisinden tahmin edip geçme. Dosya `.xls` ise Excel'de `.xlsx` olarak kaydetmesini iste.

### 2. Listeyi incele

```
python3 scripts/gozetmenlik.py incele "LISTE.xlsx" --kisi "Ad Soyad"
```

- `taninan_sutunlar`, `bulunamayan_sutunlar` ve `uyarilar` alanlarına bak. Aranan sütun listede başka bir adla duruyorsa (ör. derslikler "Sınıf" başlığı altında) `--sutun derslik=F` ekleyip komutu yinele. Birden çok gözetmen sütunu `--sutun gozetmen=M,N` diye verilir. Roller: gozetmen, tarih, saat, derslik, ders, bolum, sube, hoca.
- Saat, derslik ya da gözetmen bilgisi taşıyan bir sütun `kaldirilmasi_onerilen_sutunlar` içindeyse 3. adıma geçmeden önce böyle düzelt. Yoksa kullanıcı görevinin saatini ya da yerini kaybeder.
- `uyarilar` birden çok tarih ya da saat sütunu olduğunu söylüyorsa hangisinin sınava ait olduğunu `--sutun` ile belirt. Yan yana iki tablo varsa her tabloyu kendi sütunlarıyla ayrı işle.
- Betik listenin altına başka sütunlarla eklenmiş tabloları da okur; bunlar `taninan_sutunlar` içinde "(628. satırdaki tablo)" gibi görünür. `--sutun` yalnızca sayfadaki ilk tabloya uygulanır.
- `kisi.sayfalar` birden çok sayfa gösteriyorsa: `ana_liste_gorunen_sayfa` doluysa o sayfa herkesin listesidir, diğerleri kişilerin ayırdığı ve eskimiş olabilecek kopyalardır. 2, 4 ve 5. adımlarda `--sayfa "Ad"` ile o sayfayı kullan ve bunu kullanıcıya söyle; kontrol diğer sayfalardaki farkları ayrıca bildirir. `null` ise sayfalar birbirinin devamı olabilir: hangisinin kullanılacağını kullanıcıya sor, hepsi gerekiyorsa `--sayfa` yazma.
- `kisi.tam_eslesen` doluysa o yazımı kullan.
- `kisi.sorulmasi_gereken` doluysa bu yazımların kendisi olup olmadığını kullanıcıya sor. Listede yalnızca adlar yazıyor olabilir ya da aynı adda iki kişi bulunabilir; kendin karar verme.
- İkisi de boşsa `gozetmenler` listesini göster ve hangisi olduğunu sor.
- `atlanan_sayfalar`, gözetmen ve tarih sütunu bulunamayan sayfalardır; doluysa kullanıcıya söyle. Başlık satırı olmayan bir sayfayı okumak gerekirse `--sayfa` ile birlikte bütün sütunları ver: `--sutun gozetmen=I --sutun tarih=F --sutun saat=G --sutun derslik=H --sutun ders=B`.

### 3. Sütunları sor

`kaldirilmasi_onerilen_sutunlar` içindekilerin **tamamını** tek soruda göster: "Şu sütunlar kaldırılsın mı?" Başlıksız sütunlar için örnek değer de yaz. Kullanıcı onaylarsa hepsini birden kaldır, bazılarını tutmak isterse yalnızca kalanları kaldır. Yanıt gelmeden 4. adıma geçme. Liste boşsa soru sorma.

Adla ilgili bir soru da varsa ikisini aynı mesajda sor.

### 4. Excel'i oluştur

```
python3 scripts/gozetmenlik.py olustur "LISTE.xlsx" --ad "Listedeki Yazım" --kaldir hepsi --cikti "Gozetmenliklerim.xlsx"
```

- 2. adımda kullandığın `--sutun` ve `--sayfa` seçeneklerini aynen ekle. Yoksa betik başka sütunlarla çalışır ve kullanıcının onaylamadığı sütunları kaldırabilir.
- Aynı dosyayı yeniden üretiyorsan `--uzerine-yaz` ekle.
- `tam_eslesen` içindeki bütün yazımları ve kullanıcının "benim" dediklerini `--ad` ile ver; birden çoksa `--ad` seçeneğini yinele.
- Kullanıcı önerilen sütunların hepsini onayladıysa `--kaldir hepsi` yaz. Bir kısmını tutuyorsa kaldırılacakları 2. adımın çıktısından aynen kopyala: `--kaldir "Ders Kodu; SINAV"`. Hiçbirini kaldırmıyorsa seçeneği yazma.
- Sonuç dosyasını kullanıcının erişebileceği yere, varsa çalışma klasörüne yaz. Gönderilen listeye dokunma.
- `okunamayanlar` tarihte yıl olmadığını gösteriyorsa yılı kullanıcıya sor ve `--yil 2027` ekle. Liste aralıktan ocağa geçiyorsa `--yil 2026-2027` yaz.
- `okunamayanlar` ve `adin_gectigi_ama_alinmayan_satirlar` doluysa 5. adıma geçmeden önce çöz: sütunu ya da adı düzelt, çözemediğini kullanıcıya sor. Eksik görev olabilir.

### 5. İlk listeyle karşılaştır (zorunlu)

Tek bir eksik ya da yanlış sınav kullanıcının görevini kaçırmasına yol açar. Bu adımı atlama; hata ya da yanıtlanmamış soru varken sonucu doğru diye sunma.

```
python3 scripts/kontrol.py "LISTE.xlsx" "Gozetmenliklerim.xlsx" --ad "Listedeki Yazım"
```

4. adımda kullandığın bütün `--ad` değerlerini ve varsa `--sayfa` seçeneğini aynen ver. Betik, 4. adımdaki koddan bağımsız olarak adı listenin bütün hücrelerinde arar, her satırı sonuçtaki bir göreve bağlar ve sonuç dosyasına satır numaralarını gösteren bir "Kontrol" sayfası ekler.

- `TAMAM`: teslim et.
- `SORULACAK VAR`: `sorulacaklar` içindeki her maddeyi, satırın tarihi, saati ve dersiyle birlikte kullanıcıya sor. Başka sayfada bulunan bir satır sonuçta yoksa görev kaçıyor olabilir; bunu en başa yaz. Başka bir yazım ya da gözetmen sütunu çıkarsa 4. adımı düzeltilmiş seçeneklerle yinele, sonra yeniden kontrol et. Kullanıcı bütün maddeleri yanıtladıysa ve bir değişiklik gerekmiyorsa teslim et, yanıtlarını özette belirt.
- `HATA`: teslim etme. `hatalar` içindeki satırlara bak, seçenekleri düzelt, 4. ve 5. adımı yinele. Sonuç dosyasını elle düzeltme. Hata sürüyorsa sorunlu satırları numaralarıyla kullanıcıya göster ve listeden kendisinin bakmasını iste.

Excel'i sonradan herhangi bir nedenle değiştirirsen kontrolü yeniden çalıştır. Kontrol tarih, saat, derslik, ders, öğretim elemanı ve gözetmenleri karşılaştırır; bölüm/şube ile kullanıcının tuttuğu ek sütunları karşılaştırmaz.

### 6. Teslim et

Excel'i ver ve kısa bir özet yaz:

- "İlk listeyle karşılaştırıldı: gözetmen olarak geçtiğiniz 30 satır 12 göreve karşılık geliyor." Farkın nedeni, aynı sınavın şubelerinin ayrı satırlarda olmasıdır. Satır numaraları "Kontrol" sayfasındadır; kullanıcı isterse kendisi de bakabilir.
- Gün gün görev sayısı.
- `cakismalar`: saatleri çakışan görevler. Excel'de turuncudur. Derslikleri örtüşüyorsa ("D1" ile "D1-D2") büyük olasılıkla aynı oturum iki türlü yazılmıştır. Yine de birleştirme; programı hazırlayan kişiye sormasını öner.
- `bilgi` doluysa kısaca söyle (ör. adı bazı derslerin hocası olarak da geçiyor, bir görevin yanında "kağıtlar bende" notu var).
- Çözülemeyen her satır: numarasıyla yaz, çünkü eksik görev olabilir.

Son olarak şunu hatırlat: liste sonradan güncellenirse bu Excel kendiliğinden değişmez, yeni listeyle yeniden oluşturmak gerekir.

## Kurallar

- Bir hücrede birden çok derslik ve gözetmen varsa ("A101-A102" ve "Ece-Can") kimin hangi dersliğe gideceği belli değildir. Aralarında paylaşırlar; eşleştirme yapma, dersliği olduğu gibi bırak.
- Öğretim elemanlarının adını ve unvanını kısaltma.
- Gözetmenler sütununda kullanıcı dahil herkes yazılır.
- Yalnızca gözetmen sütununda ara. Aynı kişi başka satırda dersin hocası olabilir.
- Listede başkalarının adları vardır. Dosyayı başka bir yere yükleme ya da paylaşma.
