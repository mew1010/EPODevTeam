---
name: "tubitak-proje-degerlendir-v1"
description: "TÜBİTAK ARDEB proje önerilerini hakem formu ölçütlerine göre puanlar ve değerlendirir; bölüm bölüm kopyalanacak, yapay zeka izinden arındırılmış sade bir Word dosyası verir."
---

# TÜBİTAK Proje Değerlendirme

Bu skill gereken her şeyi kendi içinde taşır: ölçütler, puan cetveli, form soruları, karakter sınırları ve üslup kuralları aşağıda. Dış bir sisteme (not uygulaması vb.) bakmaya gerek yoktur.

## İş akışı

Bu listeyi yanıtına kopyala ve ilerledikçe işaretle. Birden fazla proje varsa listeyi her proje için ayrı yürüt; her proje ayrı bir Word dosyası olur.

```
- [ ] 1. Öneri dosyası baştan sona okundu
- [ ] 2. Ölçüt notları çıkarıldı (her ölçüt için güçlü yönler + önemli sınırlılıklar)
- [ ] 3. Bölüm metinleri yazıldı, puanlar verildi
- [ ] 4. Üslup ve yapay zeka izi temizliği yapıldı
- [ ] 5. Karakter sayıları ve puan-metin uyumu denetlendi
- [ ] 6. Word dosyası oluşturuldu ve gönderildi
```

### 1. Oku

Öneri dosyasını (PDF ya da Word) tamamen oku. Ek dosyalar (bütçe, iş-zaman çizelgesi, özgeçmişler, veri yönetim planı) ayrıysa onları da oku. Değerlendirmeyi etkileyecek bir parça dosyada yoksa (ör. bütçe tablosu) kullanıcıya bir kez sor; cevap gelmezse ilgili bölümde bu bilginin incelenen belgelerde yer almadığını tek cümleyle belirt.

### 2. Ölçüt notlarını çıkar

Her ölçüt için aşağıdaki "Ölçütler" bölümündeki soruları sırayla öneriye uygula ve kısa not al. Hedef, deneyimli bir hakemin %85-90 düzeyindeki kapsamıdır:
- Projenin kaderini etkileyen konulara odaklan: problemin ve özgün katkının netliği, amaç-yöntem tutarlılığı, örneklem/deney tasarımı, iş paketi ve risk planı, ekip yeterliği, etki ve yaygınlaştırma.
- Yazım hatası, biçim, kaynak gösterme ayrıntısı, tek bir tablodaki küçük tutarsızlık gibi ince ayrıntıları atla.
- Her soruya tek tek cevap yetiştirmeye çalışma; önemli olanları seç.

### 3. Bölüm metinlerini yaz

Belge yapısını aşağıdaki "Çıktı şablonu"na göre kur. Her metin kutusu için:
- Güçlü yönleri bir paragrafta, sınırlılıkları ayrı bir paragrafta yaz. Öneri verme; yalnızca tespit yaz. Cümleleri aşağıdaki "Yazım kuralları" bölümüne göre kur.
- Özgün Değer metnine şu cümleyle başla: "“<proje başlığı>” başlıklı çalışmanın amacı, <amaç> şeklinde ifade edilmiştir." Ardından "Literatür incelendiğinde" diye devam et ve öneride ulusal ve uluslararası literatüre ne ölçüde değinildiğini değerlendir.
- Puanı metne uydur: 5-6 verilen bölümde metin ağırlıkla olumlu, 3-4'te belirgin sınırlılıklar, 1-2'de önemli eksiklikler öne çıkar.
- Başvurana "siz" diye seslenme; "proje önerisi", "proje ekibi", "yürütücü" de.
- Karakter sınırına uy (aşağıda). Sınırın üst ucunu doldurmaya çalışma; söylenecek şey azsa 300 karakter yeterlidir.

### 4. Üslubu düzelt ve yapay zeka izlerini temizle

1. `turkish-humanizer` skill'i yüklüyse onu her metin kutusuna ayrı ayrı uygula (register: akademik/resmi).
2. Yüklü değilse aşağıdaki "Yapay zeka izi temizliği" bölümünü uygula.
3. Her iki durumda da "Yazım kuralları" önce gelir: temizlik sırasında "görülmektedir / değerlendirilmiştir / düşünülmektedir" bitişleri kesin yargıya dönüşmemeli, noktalı virgülle ayrılmış ad-fiil listeleri bölünmemeli.

### 5. Denetle

Her metin kutusunun karakter sayısını (boşluklar dahil) kodla say. Şunları kontrol et:
- Ana bölümler ve alt bölümler 300-1000, kısa yanıtlar 50-300 karakter aralığında mı?
- Metinde kesin yargı kalıbı kaldı mı ("-malıdır", "-melidir", "hatalıdır", "yanlıştır", "yetersizdir", "eksiktir", "mutlaka", "kesinlikle")?
- Metinde öneri ifadesi ("önerilir", "yararlı olabilir", "düşünülebilir", "netleştirilebilir") ya da "... güçlü yönleri şöyledir" türü etiket cümlesi kaldı mı?
- Puan ile metnin tonu uyumlu mu?
- Proje önerisinde olmayan bir bilgi metne girdi mi?

Geçmeyen kutuyu düzelt ve denetimi o kutu için yeniden yap.

### 6. Word dosyasını oluştur

`docx` skill'i varsa önce onu yükle. Belge kuralları:
- Yalnızca Başlık 1, Başlık 2, Başlık 3 ve normal paragraf kullan.
- Üst bilgi, alt bilgi, sayfa numarası, kapak, içindekiler, belge başlığı, tarih, açıklama notu ekleme.
- Kalın yazı, madde işareti ve tablo kullanma (form kutularına düz metin yapıştırılacak).
- Dosya adı: `TUBITAK_Degerlendirme_<projenin kısa adı>.docx`.

Dosyayı kullanıcıya gönder; yanıtta yalnızca tek satırlık bir not yaz (ör. verilen puanlar).

### Tek bölümü düzeltme

Kullanıcı bir bölümün kısaltılmasını ya da değiştirilmesini isterse yalnızca o bölümü yeniden yaz, 4. ve 5. adımları o bölüme uygula ve Word dosyasını güncelleyip yeniden gönder. Puanı yalnızca kullanıcı isterse ya da metindeki değişiklik puanla çelişiyorsa değiştir.

## Karakter sınırları

| Metin kutusu | Sınır (boşluklar dahil) |
|---|---|
| Özgün Değer, Yöntem, Yaygın Etki | 300-1000 |
| Proje Yönetimi'nin üç alt bölümü (her biri ayrı) | 300-1000 |
| Veri Yönetim Planı, Proje Süresi, Bütçe | 300-1000 |
| EVET/HAYIR seçiminin altındaki soru yanıtı | 50-300 |

Sınır esnektir; kısa ve öz metin uzun metne tercih edilir.

## Yazım kuralları

Bu kurallar kullanıcının kendi düzeltmelerinden çıkarılmıştır ve üslupla ilgili diğer kurallardan önce gelir.

1. Sade dil kullan; iç içe yan cümleler ve terim yığını kurma.
2. Öneri verme. "Önerilir", "yararlı olabilir", "düşünülebilir", "netleştirilebilir" gibi ifadeler yazma; yalnızca ne gördüğünü yaz.
3. Paragrafı "X'in güçlü yönleri şöyledir" ya da "sınırlılıkları şöyledir" gibi bir etiket cümlesiyle açma.
4. Aynı türden tespitleri ad-fiille (-ması/-mesi, -dığı/-diği) tek cümlede topla, noktalı virgülle ayır ve cümleyi "... güçlü yönleri olarak değerlendirilmiştir" ya da "... sınırlılıkları olarak değerlendirilmiştir" ile kapat.
5. Değerlendirme bildiren cümleyi hakem gözlemi olarak bitir: "görülmektedir", "değerlendirilmiştir", "düşünülmektedir". Öneride yazanı aktaran olgu cümlesi ("yarı deneysel desen kullanılmıştır") düz kalabilir. Aynı bitişi art arda iki cümlede kullanma.
6. Birbirine bağlı iki kısa cümleyi tek cümlede birleştir; yeni bir tespiti "Ayrıca" ile bağla. "Bu durum ..." ile başlayan cümle kurma.
7. Küçük ayrıntıları yazma (ör. bir ölçeğin adının verilmemesi, yayılım hedeflerinin sayısal olmaması, bir iş paketi numarasındaki yazım hatası). Değerlendirmeyi etkileyen tespitlerle yetin.

| Önce | Sonra |
|---|---|
| Yöntemin sınırlılıkları şöyledir. Müdahale yalnızca iki oturumdan oluşmaktadır. Ön test ve son test ders anlatımları kayda alınmadan puanlanacaktır. | Müdahalenin yalnızca iki oturumdan oluşması; ön test ve son test ders anlatımlarının kayda alınmadan puanlanması yöntemin sınırlılıkları olarak değerlendirilmiştir. |
| Ancak dördüncü hipotez ilk üç hipotezle büyük ölçüde örtüşmektedir. | Ancak dördüncü hipotezin ilk üç hipotezle büyük ölçüde örtüştüğü değerlendirilmiştir. |
| Puanlayan öğretim elemanları öğrencinin grubunu bilmektedir. Bu durum kör puanlama ifadesiyle çelişmektedir. | Ayrıca öğrencileri puanlayan öğretim elemanlarının öğrencinin grubunu bilmesinin kör puanlama ifadesiyle çeliştiği düşünülmektedir. |
| Örneklem büyüklüğünün gerekçelendirilmesi önerilir. | Örneklem büyüklüğünün gerekçelendirilmemesi yöntemin sınırlılığı olarak değerlendirilmiştir. |

## Yapay zeka izi temizliği

`turkish-humanizer` yoksa her metin kutusunu bu listeyle elden geçir:
- "Bu bağlamda", "söz konusu", "günümüzde", "göz önünde bulundurulduğunda" gibi bağlamayan geçiş sözlerini sil.
- "Önemli bir rol oynamaktadır", "büyük önem taşımaktadır" kalıplarını somut fiille değiştir ya da sil.
- "Son derece", "oldukça", "kritik", "kilit" gibi pekiştirmeleri sil.
- Cümlelerin hepsi "-mektedir/-maktadır" ile bitmesin; bir kısmını "-mıştır", isim cümlesi ya da zarf-fiille kur. Temkinli ifadeleri koru.
- Art arda "Bu durum ...", "Bu da ..." ile başlayan cümleleri birleştir.
- Kendi sorup kendi cevaplayan cümle, "sadece X değil aynı zamanda Y" kalıbı ve her şeyi üçlü sayma alışkanlığı olmasın.
- Paragrafı az önce söyleneni tekrarlayan bir özet cümlesiyle bitirme.
- Cümle içinde uzun çizgi (—) kullanma; "ve"den önce virgül koyma.
- Anlamı, sayıları, iş paketi numaralarını ve özel adları değiştirme; bilgi ekleme.

## Çıktı şablonu

Başlıkları aynen bu adlarla ve bu sırayla kullan. Puan satırı ilgili Başlık 1'in hemen altında ayrı bir paragraftır.

```
# Özgün Değer
Puan: <1-6> (<İyi / Geliştirilebilir / Yetersiz>)
<metin, 300-1000>

# Yöntem
Puan: ...
<metin>

# Proje Yönetimi
Puan: ...
## Yönetim Düzeni (İş-Zaman Çizelgesi ve İş Paketleri)
<metin>
## Proje Ekibi
<metin>
## Araştırma Olanakları
<metin>

# Yaygın Etki
Puan: ...
<metin>

# Diğer Görüş ve Öneriler
## Projenin Veri Yönetim Planına İlişkin Görüşler
Seçim: <Yeterli / Geliştirilmeli / Yetersiz>
<metin, 300-1000>
## Belge Gerekliliğine İlişkin Değerlendirmeler
### a) Etik Kurul Onay Belgesi
Seçim: <EVET / HAYIR> (EVET ise belge türü)
<Hangi iş paketleri kapsamında yapılacak çalışmalar için gereklidir? sorusunun yanıtı, 50-300>
### b) Yasal/Özel İzin Belgesi
Seçim: <EVET / HAYIR>
<Hangi iş paketleri kapsamında ve kimden/hangi kurumdan alınması gerekir? yanıtı, 50-300>
### c) Destek Mektubu
Seçim: <EVET / HAYIR>
<Hangi iş paketleri kapsamında ve kimden/hangi kurumdan alınması gerekir? yanıtı, 50-300>
## Projenin TÜBİTAK Öncelikli Alanları ile Uyumuna İlişkin Görüşler
Seçim: <EVET / HAYIR>
<EVET ise hangi öncelikli alana girdiği; HAYIR ise başlangıç ve hedeflenen THS değerleri, 50-300>
## Projenin Yeşil Mutabakat Kapsamındaki Öncelikli Ar-Ge ve Yenilik Konuları ile Uyumuna İlişkin Görüşler
Seçim: <EVET / HAYIR>
<kısa gerekçe, 50-300>
## Projenin Disiplinlerarası/Çok Disiplinli Olma Niteliğine İlişkin Görüşler
Seçim: <EVET / HAYIR>
<kısa gerekçe, 50-300>
## Proje Süresinin Uygunluğuna İlişkin Görüş ve Öneriler
<metin, 300-1000>
## Projenin Bütçesi ve Gerekçesinin Uygunluğuna İlişkin Görüş ve Öneriler
<metin, 300-1000>
```

Belge Gerekliliği kutularında HAYIR seçilse bile 50 karakteri geçen tek cümlelik bir yanıt yaz (ör. "Önerilen çalışmaların hiçbir iş paketinde etik kurul onayı gerektiren bir uygulama bulunmadığı değerlendirilmiştir.").

## Ölçütler

Dört ana ölçüt aynı puan cetveliyle puanlanır:

| Puan | Seviye | Açıklama |
|---|---|---|
| 6 | İyi | Ölçütü tüm boyutlarıyla karşılıyor; eksiklik yok denecek kadar az. |
| 5 | İyi | Ölçütü iyi derecede karşılıyor; kabul edilebilir eksiklikler var. |
| 4 | Geliştirilebilir | Ölçütü genel hatlarıyla karşılıyor; iyileştirmeye açık noktalar var. |
| 3 | Geliştirilebilir | Ölçütü orta derecede karşılıyor; geliştirilmesi gereken önemli hususlar var. |
| 2 | Yetersiz | Ölçütü yeterli derecede karşılamıyor; önemli eksiklikler var. |
| 1 | Yetersiz | Ölçütü karşılamıyor; ciddi eksiklikler/zayıflıklar var. |

### Özgün Değer
- Konunun kapsamı ve önemi nitel ve/veya nicel verilerle ne düzeyde desteklenmiş?
- Literatürdeki eksiklikler/sorunlar ne düzeyde ortaya konmuş; bunlara yönelik öneriler ne düzeyde özgün ve yenilikçi?
- Alana kavramsal, kuramsal ya da yöntemsel özgün katkı ne düzeyde açıklanmış?
- Problem, araştırma sorusu ve/veya hipotez ne düzeyde ortaya konmuş?
- Amaç ve hedefler açık, ölçülebilir, gerçekçi ve proje süresinde ulaşılabilir mi?

### Yöntem
- Yöntem ve araştırma teknikleri ne düzeyde belirgin ve doğru açıklanmış?
- Bunlar amaç ve hedeflere ulaşmaya ne düzeyde uygun?

### Proje Yönetimi
Yönetim Düzeni (İş-Zaman Çizelgesi ve İş Paketleri):
- İş paketlerinin kapsamı ve iş-zaman planı ne düzeyde doğru ve uygulanabilir?
- Görev dağılımı kişilerin yetkinliklerine ve iş paketlerine göre ne düzeyde doğru planlanmış; ekip içi iş birliği ve koordinasyon gerçekçi mi?
- Her iş paketinin başarı ölçütleri ve ara çıktıları ölçülebilir ve izlenebilir mi?
- Riskler ve B Planı belirtilmiş mi; B Planı gerçekçi mi ve projenin özgün değerini koruyor mu?

Proje Ekibi:
- Ekip, projenin faaliyet ve disiplinleri açısından nitelik ve nicelik yönünden yeterli ve uygun mu?
- Yurt dışı araştırmacı (varsa) yurt içinde yetkinliğin yetersiz kaldığı konulara katkı sağlıyor mu; katılım süresi ve sıklığı doğru planlanmış mı?
- Danışmanlar (varsa) özel uzmanlık gerektiren tali konulara katkı sağlıyor mu; sayıları bu konu sayısıyla sınırlı mı?

Araştırma Olanakları:
- Kurumların altyapı ve ekipmanı (laboratuvar, makine-teçhizat vb.) projenin ihtiyaçlarını ne ölçüde karşılıyor?

Proje Yönetimi için tek puan verilir; üç alt bölümün genel durumunu yansıtır.

### Yaygın Etki
- Bilimsel/akademik, ekonomik/ticari/sosyal çıktı, araştırmacı yetiştirme ve yeni proje oluşturma potansiyeli ne düzeyde?
- Çıktıların etki potansiyeli, uygulama alanları ve sosyo-ekonomik/kültürel katkıları ne düzeyde açık?
- Katkıların On İkinci Kalkınma Planı (2024-2028) başta olmak üzere üst politika belgeleriyle ilişkisi, belgelere atıf yapılarak açıklanmış mı?
- Yayılım ve bilim iletişimi faaliyetlerinde hedef kitle, hedefler ve beklenen kazanımlar, kullanılacak araçlar ve zamanlama uygun ve yeterli tanımlanmış mı?

### Diğer Görüş ve Öneriler

Veri Yönetim Planı: Araştırma boyunca biriktirilecek, gözlemlenecek ya da üretilecek veriler için hazırlanan plan, uygulanabilirlik ve sorumlu araştırma açısından ne ölçüde uygun ve yeterli? Seçim ölçütü:
- Yeterli: Veri türleri TÜBİTAK açık bilim ilkelerine göre tanımlanmış, saklama planı ve sorumluluklar belirtilmiş, paylaşım kısıtları (varsa) gerekçelendirilmiş, etik boyut tatmin edici.
- Geliştirilmeli: Bu öğeler kısmen ya da orta düzeyde ele alınmış; genel ifadeler ağır basıyor, projeyle bağlantı zayıf, paylaşım ve etik boyutta bilgi yetersiz.
- Yetersiz: Veri türleri neredeyse hiç tanımlanmamış, saklama ve sorumluluk belirtilmemiş, paylaşım ve etik boyut çok sınırlı.

Belge gereklilikleri:
- Etik Kurul Onay Belgesi türleri: Hayvan Deneyleri, Klinik Araştırmalar, Klinik Olmayan İnsan Araştırmaları. İnsanlardan anket, ölçek, görüşme, gözlem ya da test verisi toplanıyorsa çoğunlukla Klinik Olmayan İnsan Araştırmaları onayı gerekir.
- Yasal/Özel İzin Belgesi: ör. okullarda uygulama için il millî eğitim müdürlüğü izni, korunan alanlarda saha çalışması, kurum verisine erişim izni. Yurt dışı saha çalışması varsa oradaki izinler de dikkate alınır.
- Destek mektubu: başvurunun ayni ya da nakdi olarak teşvik edildiğini gösteren resmi ya da kişisel yazılı beyan.
- Belgeler destek kararından sonra sözleşme öncesinde tamamlandığı için başvuruda belge sunulmamış olması eksiklik sayılmaz; metinde eksiklik olarak yazma.

Öncelikli alanlar: Ar-Ge faaliyetlerinin TÜBİTAK 2026-2028 Öncelikli Ar-Ge ve Yenilik Konularından en az birine girip girmediği. HAYIR ise başlangıç ve hedeflenen Teknoloji Hazırlık Seviyesi (THS) ayrı ayrı yazılır.

Yeşil Mutabakat: Faaliyetlerin AB Yeşil Mutabakatı (2050'ye kadar net sıfır sera gazı emisyonu, ekonomik büyümenin kaynak kullanımından ayrışması) çerçevesindeki öncelikli Ar-Ge ve yenilik konularından en az birine girip girmediği. Eğitim ve sosyal bilim projelerinde çoğunlukla HAYIR'dır; konuyla doğrudan bağ yoksa zorlama.

Disiplinlerarasılık: Proje disiplinlerarası/çok disiplinliyse disiplinler arasındaki bağın ve farklı bakış açılarının projeye yansıtılıp yansıtılmadığı.

Proje süresi: İş paketlerinin toplam süresi ve iş yükü açısından önerilen sürenin uygunluğu.

Bütçe: Kalemlerin (personel, bursiyer, makine-teçhizat, sarf, seyahat, hizmet alımı) iş paketleriyle ilişkisi ve gerekçelerinin yeterliği.

## Örnek

Girdi (ölçüt notu, Yöntem): yarı deneysel desen; gruplar tanımlı; ölçeklerin geçerlik-güvenirlik bilgisi var; örneklem büyüklüğü gerekçesiz; ANCOVA planlanmış, varsayımlar sağlanmazsa ne yapılacağı yok. Puan 4.

Çıktı:

```
# Yöntem
Puan: 4 (Geliştirilebilir)
Yarı deneysel desenin benimsenmesi; deney ve kontrol gruplarının nasıl oluşturulacağının açıklanması ve veri toplama araçlarının geçerlik ve güvenirlik kanıtlarına yer verilmesi yöntemin güçlü yönleri olarak değerlendirilmiştir.

Örneklem büyüklüğünün hangi ölçütle belirlendiğinin açıklanmadığı görülmektedir. Ayrıca ön test puanlarının ANCOVA ile kontrol edileceği belirtilmiş, ancak analiz varsayımları karşılanmazsa izlenecek yolun tanımlanmaması yöntemin sınırlılığı olarak değerlendirilmiştir.
```

Kısa yanıt örneği:

```
### a) Etik Kurul Onay Belgesi
Seçim: EVET (Klinik Olmayan İnsan Araştırmaları Etik Kurul Onay Belgesi)
İP2 ve İP3 kapsamında öğrencilere ölçek uygulanacağı ve öğretmenlerle görüşme yapılacağı için bu iş paketlerindeki çalışmalar için etik kurul onayı gerektiği değerlendirilmiştir.
```