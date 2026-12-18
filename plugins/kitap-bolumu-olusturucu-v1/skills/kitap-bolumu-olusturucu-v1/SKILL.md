---
name: "kitap-bolumu-olusturucu-v1"
description: "Akademik kitap bölümü (kuramsal/alanyazın derleme ya da araştırma bulgusu sunan) Türkçe veya İngilizce yazar; kitap bölümü, book chapter, editörlü kitaba bölüm ya da bölüm çağrısı söz konusu olduğunda kullan."
---

# Kitap Bölümü Oluşturucu

Bu skill, editörlü akademik kitaplar için bir bölümü baştan sona hazırlar: yayınevi kurallarını toplar, kaynakları doğrular, plan onayı alır, bölümün tamamını tek seferde yazıp Claude Docs üzerinde bir doküman olarak (Claude Docs araçları yoksa Word dosyası olarak) teslim eder, dört aşamalı bir denetimden geçirir ve istenirse yayınevi şablonuna uygun bir Word (.docx) dosyası da hazırlar.

Konuşma dili Türkçedir. Bölümün dili (Türkçe ya da İngilizce) her seferinde kullanıcıyla belirlenir.

## Temel ilkeler ve nedenleri

1. **Uydurma yok: ne kaynak, ne makale, ne bilgi.** Bir kitap bölümünde tek bir hayalî kaynak, yazarın akademik itibarına zarar verir ve bölüm yayımlandıktan sonra düzeltilemez. Bu yüzden varlığı doğrulanmamış hiçbir kaynak metne girmez; olmayan bir makale, yazar, dergi, sayı, sayfa, DOI, istatistik ya da alıntı asla üretilmez; bir iddia, kaynağın gerçekten söylediğinden daha güçlü yazılmaz. Emin olmadığın bir bilgiyi yazma: ya doğrula ya da kullanıcıya sor; kendi başına çıkarma ya da yer tutucu bırakıp geçme. Hafızadan gelen her künye, okunana kadar doğrulanmamış sayılır.
2. **Plan onayı alınır, sonra metin tek seferde yazılır.** Plan onaylanmadan yazıma geçilmez; çünkü argüman çizgisi ve başlık yapısı planda belirlenir. Plan onaylandıktan sonra bölüm alt başlık alt başlık onaya sunulmaz; bütün metin tek seferde yazılır ve kullanıcı geri bildirimini tamamlanmış metin üzerinde verir. Eksik bilgi ve açık noktalar bu kuralın istisnasıdır: bunlar ara onay değil, bilgi sorusudur ve kullanıcıya sorularak ilerlenir (bkz. Adım 4).
3. **Yayınevi kuralları APA 7'nin önündedir.** Varsayılan stil APA 7'dir; yayınevinin yazım kuralları farklı bir şey istiyorsa (ör. Türkçe metinde "vd." mi "ve ark." mı, kaynakçada "&" mı "ve" mi, "Erişim adresi" mi doğrudan URL mi) yayınevi kuralı uygulanır. Bu ayrıntılarda tahmin yürütme; kuralı yayınevinin belgesinden al, belgede yoksa kullanıcıya bir kez sor.
4. **Denetimi hakem sürecine göre ayarla, doğruluktan ödün verme.** Kitap bölümlerinde hakem incelemesinin derinliği yayınevine göre değişir ve dergi hakemliğinden daha hafif olabilir. Bu yüzden bölümü ağır bir dergi hakemine karşı savunmaya zaman harcama: uzun özgünlük tartışmaları, kapsamlı karşıt alanyazın taraması ya da ek analizler gerekmez. Bariz hatalar ise her durumda düzeltilir: yanlış bilgi, doğrulanmamış ya da hatalı kaynak, iç tutarsızlık, eksik zorunlu öğe ve yayınevi kuralı ihlali. Bunun nedeni hakem değil, bölümün kendisidir: bölüm DOI alır, herkese açıktır ve yazarın akademik dosyasında kalır; hakemin kaçırdığı hatayı okur yakalar. Eleştiri maddeleri övgü değil; yer, sorun, neden ve somut düzeltme içerir.
5. **Metin, hangi dilde yazılırsa yazılsın, yapay zekâ çıktısı gibi durmamalı.** Bu kural yazımın sonundaki bir temizlik adımı değil, yazarken uyulan bir ilkedir. Kalıp açılış ve kapanışlardan, şişirilmiş sıfatlardan, zorlama üçlemelerden, her paragrafı aynı kalıpla kurmaktan, gereksiz tirelerden ve "bu bağlamda", "kritik öneme sahiptir", "crucial", "delve" gibi yıpranmış ifadelerden baştan kaçın. Ortamda Türkçe metinler için turkish-humanizer, İngilizce metinler için humanizer gibi bir skill varsa Adım 5.3'te onu kullan.

## Adım 1: Başlangıç bilgilerini topla

Kullanıcının zaten verdiği bilgileri tekrar sorma. Eksik olanları şıklı sorularla sor: AskUserQuestion aracı bu oturumda varsa her zaman onu kullan (bir seferde en fazla dört soru, her soruda 2–4 şık; kullanıcı her soruda kendi cevabını da yazabilir). Açık uçlu bilgilerde (ör. yayınevi adı, konu) olası cevapları şık olarak sun; listede olmayan cevabı kullanıcı kendisi yazar. Soruları sohbete düz metin olarak yalnızca AskUserQuestion bu oturumda yoksa yaz. Dosya isteme (şablon, rehber, PDF) bir soru değil, istektir; bunu düz metinle yap.

- **Yayınevi ve kitap:** Hangi yayınevi, kitabın adı ve editörü. Ardından yayınevinin **kitap bölümü şablonunu (.docx)** ve **yazım kurallarını** iste. Bu istek atlanmaz; şablon, biçimin ve sayfa hesabının temelidir.
  - Kullanıcının şablonu yoksa yayınevinin yazar yönergelerini web'de ara, bulduğun sayfayı kullanıcıya göster ve uygulanacak kuralları onaylat.
  - Hiçbir şey bulunamazsa varsayılanı kullan ve bunu açıkça söyle: A4, 2,5 cm kenar boşlukları, Times New Roman 12 punto, 1,5 satır aralığı, APA 7 başlık düzeyleri.
  - **Şablonu ve rehberi yalnızca okuyup geçme, programla incele.** python-docx ile sayfa boyutunu, kenar boşluklarını ve tanımlı stilleri çıkar. Şablonda Word'ün otomatik kaynakça alanı (BIBLIOGRAPHY), içerik denetimleri ve kaynak deposu (customXml içindeki `b:Sources`, seçili kaynakça stili) olup olmadığına bak. Rehberdeki kuralları `yayinevi_kurallari.md` adlı bir kontrol listesine madde madde dök: zorunlu başlıklar, yasaklar (ör. numaralı iç başlık, elle sayfa sonu, sayfa numarası, köprü bağlantısı), yazar dipnotu biçimi, teslim edilecek dosya türleri. Bu liste Adım 5 ve 6'da tek tek kontrol edilir. Neden: Bazı yayınevleri biçim hatalarını hiç düzeltmez ve sorumluluğu tamamen yazara bırakır; rehberden atlanan tek bir cümle bölümün iadesine yol açabilir.
  - **Çağrı sayfasını oku.** Son teslim tarihini, ücreti, kapsamı (tematik kitap mı, alan kitabı mı), dil kuralını, dizinlenme ve DOI bilgisini not et. Son teslim tarihine kalan süreyi hesapla; bu süre konu ve bölüm türü seçimini sınırlar (ör. verisi toplanmamış bir araştırma bölümü birkaç haftaya sığmaz). Bu yayınevinin kullanıcının akademik yükseltme ya da atama kriterlerinde nasıl sayıldığı çağrıda yazmıyorsa, ödeme yapmadan önce kendi kriter metninden kontrol etmesini bir cümleyle hatırlat; kendi tahminini olgu gibi sunma.
- **Aynı yayınevinde daha önce yayımlanmış bir bölüm:** Kullanıcının varsa iste. Sayfa başına sözcük sayısını ölçmek (PDF'e çevirip sözcük sayısını sayfa sayısına böl) ve kabul edilmiş yapıyı görmek için kullan. Örnek bölüm güncel rehberin önüne geçmez, çünkü kurallar zamanla değişir (ör. eski bölümde kabul edilen numaralı başlıklar yeni rehberde yasak olabilir). Örnekle rehber çeliştiğinde rehberi uygula ve farkı kullanıcıya söyle.
- **Bölüm türü:** (a) kuramsal/alanyazın derleme bölümü, (b) kendi verisine dayanan araştırma bölümü ya da ikisinin karışımı.
- **Dil:** Türkçe ya da İngilizce. Yayınevi iki dilde başlık/öz istiyorsa onu da not et.
- **Konu ve odak:** Çalışma başlığı, bölümün savunacağı ana fikir, hedef okur (akademisyen, lisansüstü öğrenci, öğretmen adayı vb.).
  - **Kullanıcının konusu yoksa önce onu tanı, sonra öner.** Konu önermeden önce kullanıcıya şunları sor (konuşmada ya da hafızada zaten olanları tekrar sorma): akademik alanı ve unvanı; araştırma alanları ve uzmanlaştığı konular; kişisel ilgi alanları ve çalışmak istediği yeni konular; yöntem deneyimi (nitel, nicel, karma, derleme, meta-sentez, bibliyometrik vb.); süren çalışmaları (tez, makale, proje) ve elinde hâlihazırda bulunan veri ya da kaynak birikimi; daha önce yayımladığı çalışmalar. Bu soruları da AskUserQuestion ile şıklı sor: şıkları konuşmadaki ya da hafızadaki bilgilerden üret (ör. bilinen alanı, yöntemleri, süren çalışmaları); bilgi yoksa yaygın seçenekler sun (ör. yöntem deneyimi için nitel, nicel, karma, derleme). Kullanıcı her soruda kendi cevabını da yazabilir. Birden çok cevabı olabilecek sorularda (ilgi alanları, yöntem deneyimi) çoklu seçime izin ver. Neden: Kullanıcının alanını ve birikimini bilmeden yapılan öneriler genel kalır; mevcut birikime dayanan bir konu hem daha hızlı yazılır hem de yazarın akademik profiliyle tutarlı olur.
  - **Cevaplara göre üç düzeyde konu öner** (her düzeyde 2–3 seçenek, toplam 6–9):
    - **Hızlı yazılabilecek konular (yaklaşık 1–3 saat):** Bu skill'le tek bir çalışma oturumunda planlanıp yazılabilecek, denetlenip teslim edilebilecek kuramsal ya da derleme bölümleri. Kapsamı dar ve net olmalı; alanyazını yerleşik, kaynaklarına kolayca ulaşılıp doğrulanabilen (açık erişimli, DOI'li) ve kullanıcının zaten bildiği ya da elinde kaynağı bulunan bir konu seç. Yeni veri, kapsamlı tarama ya da uzun okuma gerektirmez. 1–3 saatin kaynağı doğrulama adımını atlamak anlamına gelmediğini, kaynak sayısı ve kapsam dar tutulduğu için mümkün olduğunu belirt.
    - **Orta düzeyde hızlı konular (yaklaşık 1–3 gün):** Kapsamı 1–3 güne sığacak şekilde sınırlı tut (ör. taranacak yıl aralığını, veri tabanı sayısını ya da incelenecek belge sayısını daralt). Kamuya açık verilerle ya da belgelerle yürütülebilen çalışmalar (ör. sistematik derleme, doküman analizi, öğretim programı incelemesi, bibliyometrik analiz) veya kullanıcının daha az bildiği bir alanda kapsamlı alanyazın taraması isteyen derlemeler. Etik kurul ya da katılımcı verisi gerektirmez.
    - **Araştırma verisi isteyen konular (10–15 günde yazılamaz):** Görüşme, anket, gözlem ya da uygulama gibi yeni veri toplamayı gerektiren araştırma bölümleri. Etik kurul onayı, veri toplama ve analiz süresi nedeniyle kısa sürede yazılamayacağını açıkça belirt. Kullanıcının elinde analiz edilmiş ama yayımlanmamış veri varsa bunu ayrıca belirt; ancak mükerrer yayın riskini (aşağıda) değerlendir.
  - Her seçenek için şunları yaz: çalışma başlığı, bölüm türü, 1–2 cümlelik ana fikir, kullanıcıya neden uyduğu (cevaplarındaki hangi alana ya da birikime dayandığı), tahmini yazım süresi, gereken kaynak ya da veri ve riskler. Son teslim tarihine sığmayan seçenekleri açıkça işaretle; bunlar sonraki bir çağrı ya da ayrı bir makale için not edilebilir. Önerileri bu ayrıntılarla sohbette yaz, ardından seçimi AskUserQuestion ile al: her düzey için ayrı bir soru sor (şıklar o düzeydeki konuların kısa başlıkları ve "Bu düzeyden seçmiyorum"); kullanıcı kendi konusunu da yazabilir. Kullanıcı bir seçenek seçtikten ya da kendi konusunu belirledikten sonra devam et.
  - Konu seçildikten sonra aynı konuyu karşılaştıran ya da derleyen yayınları hızlıca ara. Varsa bölümün onlardan farkını (ör. farklı bir kuramsal bakış açısı ya da karşılaştırma ölçütü) planın ana argümanına yaz.
  - **Mükerrer yayın riskini her seçenekte değerlendir.** Bölüm, kullanıcının yayımlanmamış ya da değerlendirmedeki bir makalesinin bulgularını veya giriş kısmını tekrarlarsa mükerrer yayın sorunu doğar ve makale bundan zarar görür. Böyle bir seçeneği ya ele ya da örtüşmeyi önleyecek çerçeveyle öner.
  - **Aynı veriden ya da aynı metinden ikinci bölüm üretme riskini açıkça sor.** Kullanıcı aynı tezden, aynı veri setinden ya da aynı ölçek geliştirme sürecinden daha önce bölüm veya makale yayımladıysa, yeni bölümün bunu tekrar edip etmeyeceğini sor ve kararı ona bırak. Neden: Aynı veriden üretilen bölümlerde yöntem metni ve etik kurul bilgisi gibi kısımlar kolayca tekrar eder. Bu metin geri dönüşümü intihal taramasında yakalanabilir. Ayrıca bazı üniversitelerin atama kriterleri aynı kitaptaki birden çok bölümden yalnızca birini sayar, bazıları da kitap bölümü şartında tezden üretilmiş bölümü kabul etmez. Kullanıcıya kendi kurumunun kriterine bakmasını hatırlat; kuralı tahminle olgu gibi sunma.
- **Uzunluk:** Editörün sınırı varsa o geçerlidir. Yoksa hedef **15–25 sayfa**dır (şablonun biçimiyle, aksi belirtilmedikçe kaynakça dahil).
- **Kaynaklar:** Kullanıcının PDF'leri, notları, önceki yazıları.
- **Araştırma bölümü ise ayrıca:** veri seti ya da analiz çıktıları (kodlama tabloları, istatistik çıktıları, katılımcı alıntıları), etik kurul onayı bilgisi (kurul, tarih, sayı), çalışma grubu bilgileri. Transkripsiyon ya da kodlamada yapay zekâ araçları kullanıldıysa bunu da sor: yöntem bölümünde hangi aracın ne için kullanıldığı, çıktının nasıl denetlendiği ve katılımcı verisinin gizliliğinin nasıl korunduğu açıkça yazılmalıdır.
- **Yazar bilgileri ve yazar dipnotu:** Şablon ya da rehber yazar dipnotu istiyorsa (genellikle unvan, kurum, bölüm, ORCID) her yazar için bu bilgileri topla. Kullanıcının daha önce yayımlanmış bir çalışması varsa bilgileri oradan al ve teslimde hâlâ güncel olup olmadığını kullanıcıya sor. Bilgi yoksa kullanıcıya sor; unvan, kurum ya da ORCID numarasını asla tahmin etme. Ortak yazar olup olmayacağını da sor. ORCID'i rehberin istediği biçimde yaz (çoğu zaman bağlantı değil, yalnızca numara).

## Adım 2: Kaynak havuzu ve takip tablosu

Çalışma klasöründe `kaynak_takip.md` adlı bir tablo tut. Her kaynak için şu sütunlar olsun:

| No | APA künyesi | DOI/URL | Nereden (kullanıcı PDF / web) | Doğrulama durumu | Desteklediği iddia(lar) |

Doğrulama durumu üç değerden biridir: **doğrulandı** (tam metin ya da yayıncı sayfası okundu), **yalnız öz okundu**, **DOĞRULANAMADI**.

1. **Önce kullanıcının PDF'leri.** Her birini oku (pdf-reading skill'i varsa onu kullan). Künyeyi PDF'in kendisinden çıkar; ana bulguları ve doğrudan alıntı yapılabilecek yerlerin sayfa numaralarını not et.
2. **Eksikleri web'de ve akademik veri tabanlarında tamamla.** Ortamda Consensus gibi bir akademik arama bağlayıcısı varsa makale taramasında onu kullan; bağlı değilse ve bağlayıcı kayıt defterinde bulunuyorsa kullanıcıya bağlamayı öner. Arama sonuçlarındaki reklam, üyelik ya da yükseltme satırlarını kullanıcıya aktarma. Hakemli kaynakları ve konunun temel (klasik) eserlerini tercih et; güncel alanyazın için ağırlıklı olarak son yıllara bak. Türkçe kaynaklar için DergiPark, YÖK Ulusal Tez Merkezi ve TR Dizin uygun başlangıç noktalarıdır.
3. **Her kaynağı doğrula.** DOI'yi `https://api.crossref.org/works/<DOI>` üzerinden açıp başlığı, yazarları, yılı, dergiyi, cilt-sayıyı ve sayfa ya da makale numarasını kontrol et; yayıncı sayfaları (ör. Elsevier) çoğu zaman açılmaz, Crossref açılır. DOI'yi asla aynı derginin diğer makalelerindeki numara düzeninden tahmin edip öyle bırakma; tahmin ettiysen Crossref'te doğrulamadan teslim etme. DOI yoksa yayıncı ya da dergi sayfasından doğrula.
4. **Kurallar:**
   - DOĞRULANAMADI durumundaki bir kaynak metne girmez; kullanıcıya listele, belki elinde tam künyesi vardır.
   - Yalnız özü okunan bir kaynak, yalnızca özde yazanı desteklemek için kullanılır.
   - Sayfa numarası, cilt, sayı ya da DOI hafızadan doldurulmaz. Bilgi yoksa "eksik" olarak işaretle.
   - İkincil atıf ("aktaran" / "as cited in") yalnızca birincil kaynağa ulaşılamıyorsa ve kullanıcı onaylarsa kullanılır.
5. **Sık görülen künye hatalarını özellikle kontrol et.** Bunların hepsi gerçek, yayımlanmış bir bölümde görüldü:
   - Yazar adındaki ön ekin düşmesi ya da adın karışması (ör. "Boulay, J. B." yerine doğrusu "du Boulay, B.")
   - Künyedeki dergi adının DOI'nin ait olduğu dergiyle uyuşmaması: DOI'yi doi.org'da aç ve derginin adına bak
   - Sayfa aralığı yerine makale numarasının yazılması, fazla ya da eksik yazar
   - APA 6 ve başka stillerden kalan alışkanlıklar: yayınevi şehri, `dx.doi.org`, `doi:` öneki, DOI içinde boşluk, Vancouver biçiminde yazılmış künyeler
   - Kullanıcının kendi önceki kaynakçasından aktarılan künyeler: bunlar da diğerleri gibi baştan doğrulanır
   - **DOI ve bağlantı biçimi:** DOI yalnızca `https://doi.org/...` biçiminde yazılır; `doi:` öneki, `doi:https://...` karışımı ve DOI'nin içine ya da sonuna eklenmiş fazladan karakter kabul edilmez. Kaynakçaya giren her DOI Crossref'te ya da doi.org'da çözümlenmiş olmalıdır; çözümlenmeyen DOI kaynakçaya girmez. İzlik, Google Books, academia.edu ve ResearchGate bağlantıları DOI ya da URL yerine kullanılmaz; DOI yoksa yayıncının ya da derginin kalıcı sayfası verilir, kitapta URL gerekmez. URL'leri harf harf kontrol et (ör. `doi.org` yerine `dor.org` yazımı yayımlanmış bir bölümde dokuz kez geçti).
   - **İngilizce bölümde Türkçe (ya da başka dilde) kaynak:** Yazar, çevirmen, editör ve yayınevi adları asla çevrilmez (ör. "Deniz" soyadı "Sea" yapılmaz, yayınevinin adı İngilizceye çevrilmez). APA 7'ye göre başlık özgün dilinde ve özgün yazımıyla verilir, İngilizce çevirisi köşeli parantez içinde eklenir: `Soyad, A. (Yıl). Özgün Türkçe başlık [English translation of the title]. Yayınevinin özgün adı.` Çeviri kitapta çevirmen ya da çeviri editörü adı da özgün yazımıyla kalır: `(Ş. Soyad, Trans.)`. Baskı bilgisi İngilizce bölümde APA 7 biçimiyle yazılır (ör. "(4th ed.)"), ama yalnızca künyede gerçekten varsa. Türkçe karakterleri (ç, ğ, ı, İ, ö, ş, ü) koru.
6. **Doğrulama tuzaklarına dikkat et.** Bunlar gerçek bir yazım sürecinde yakalandı:
   - **Taslak ile nihai sürümü ayır.** Bir çerçeve, rapor ya da politika belgesi önce taslak sonra nihai olarak yayımlandıysa birincil kaynaktan nihai metni oku. İkincil kaynaklar (haber, blog, hatta yeni makaleler) eski taslak bilgisini taşımaya devam edebilir (ör. OECD/AB AILit çerçevesi taslakta 22 yeterlik ve "Design AI" alanı içeriyordu; nihai sürümde 19 yeterlik ve "Shape AI").
   - **Aynı belge kendi içinde çelişebilir.** Bir raporun ön özeti ile gövde metni aynı veriyi farklı söyleyebilir. Gövdedeki, kaynağı gösterilen ve daha temkinli ifadeyi kullan.
   - **Benzer yayınları karıştırma.** Aynı ekibin aynı yıl hem dergi makalesi hem bildirisi olabilir; incelenen çalışma sayısı ve boyut adları farklıdır. Hangisini kullandığını künyeyle eşleştir.
   - **APA 7'de aynı yıl, farklı yazar kadrosu.** Kısaltılmış biçimi aynı olan ("Chiu et al., 2024") ama yazar kadrosu farklı iki yayın a/b ekiyle değil, ayırt edecek kadar yazar adıyla verilir: "Chiu, Ahmad, et al., 2024" ve "Chiu, Chen, et al., 2024". a/b eki yalnızca yazar listesi birebir aynıysa kullanılır.

## Adım 3: Bölüm planı ve onay

Planı sohbette göster ve `plan.md` olarak kaydet. Plan şunları içerir:

- Başlık (gerekiyorsa iki dilde)
- Ana argüman: bölümün alanyazına katkısını anlatan 1–2 cümle
- Alt başlık hiyerarşisi (APA düzeyleriyle); her alt başlık için amacı, kullanılacak kaynakların takip numaraları ve tahmini sözcük sayısı
- Toplam tahmini uzunluk ve hedefle karşılaştırması. Varsayılan A4 biçiminde bir sayfa kabaca 350–400 sözcüktür. Küçük kitap boyutlarında (ör. 15,5 × 21,5 cm) bu sayı belirgin biçimde düşer; aynı yayınevinden bir örnek bölüm varsa ölçümü ondan al. Bu her durumda bir tahmindir; gerçek sayfa sayısı Adım 6'da ölçülür.
- Kaynak durumu özeti: kaç kaynak doğrulandı, kaçı yalnız öz, hangileri doğrulanamadı, hangi alt başlıkta kaynak zayıf

**Varsayılan yapılar** (şablon ya da editör başka bir yapı istiyorsa o geçerlidir):

- **(a) Kuramsal/derleme bölümü:** Giriş (sorun, önem, bölümün amacı ve yol haritası) → kavramsal çerçeve → tematik alt başlıklar (her biri kendi alt argümanıyla) → tartışma ya da eleştirel değerlendirme → sonuç ve öneriler (araştırma, uygulama, politika) → kaynakça.
- **(b) Araştırma bölümü:** Giriş ve kuramsal çerçeve → yöntem (desen, çalışma grubu/katılımcılar, veri toplama araçları, veri analizi, geçerlik-güvenirlik ya da inandırıcılık, etik) → bulgular → tartışma → sonuç ve öneriler → kaynakça.
- Öz/abstract ve anahtar kelimeler yalnızca şablon isterse yazılır, en son yazılır.

Kullanıcı planı onaylamadan yazıma geçme. Kullanıcı planı değiştirirse `plan.md` dosyasını güncelle.

## Adım 4: Tüm metni tek seferde yazma (Claude Docs ya da Word)

**Ortamı kontrol et.** Yazmaya başlamadan önce Claude Docs araçlarının (`mcp__Claude_Docs__*`) bu oturumda bulunup bulunmadığına bak (gerekirse ToolSearch ile ara). Varsa bölümü Claude Docs'ta yaz (aşağıdaki 1–5. maddeler). **Claude Docs araçları yoksa bölümü doğrudan Word'de (.docx) yaz:** docx skill'ini Skill aracıyla yükle; belgeyi Adım 1'de alınan şablonun üzerine (şablon yoksa varsayılan biçimle) Adım 6'daki teknik notlara göre kur; alt başlıkları sırayla doldur; tablolar ve kaynakça için aşağıdaki kurallar aynen geçerlidir. Dosya tamamlanınca SendUserFile ile gönder. Bu durumda Adım 5'teki düzeltmeler Word dosyasına işlenir ve güncel sürüm yeniden gönderilir; Adım 6 ayrı bir dışa aktarma değil, aynı dosyanın son kontrolü olur (sayfa ölçümü, PDF, kural listesi).

Plan onaylanınca bölümün tamamını ara onay almadan yaz ve Claude Docs üzerinde bir doküman olarak teslim et:

1. Docs araçlarının yönergesine uy: önce dokümanın iskeletini oluştur (başlık, yazar satırı, plandaki her alt başlık için bir bekleyen blok), dokümanın bağlantısını kullanıcıya ver.
2. Alt başlıkları sırayla, her biri ayrı bir çağrıda doldur. Kullanıcı dokümanın dolmasını izleyebilir; sohbette yalnızca hangi başlıkta olduğunu kısa bir satırla bildir.
3. Tablolar dokümanın içinde gerçek tablo olarak yer alsın; tablo başlığı tablonun üstünde, kaynak satırı altında olsun (Türkçe yayınevlerinin yaygın düzeni).
4. Kaynakça en sonda, ayrı bir başlık altında olsun.
5. **Eksik bilgi ve açık noktalar kullanıcıya sorularak çözülür.** Yazıma başlamadan önce plandaki her alt başlık için gereken bilgileri (künye, sayı, sayfa, veri, yazar bilgisi vb.) kontrol et; eksik olanları tek seferde, mümkünse AskUserQuestion ile sor ve cevabı aldıktan sonra yazmaya başla. Yazım sırasında yeni bir eksik bilgi çıkarsa o noktada dur, kullanıcıya sor ve cevaba göre devam et. Eksik bilgiyi kendi başına çıkarma, tahminle doldurma ya da sessizce yer tutucu bırakıp geçme. Kullanıcı bilgiyi bilmediğini söylerse ya da oturum gözetimsiz yürüyorsa (cevap gelmiyorsa) o yeri yer tutucuyla işaretle (ör. `[EKSİK: Kaynak 12'nin sayfa aralığı]`) ve teslim mesajında açık noktalar listesinde belirt.

Yazmaya başlamadan önce, metinde kullanılacak her olgusal iddianın (sayı, sayfa, yeterlik adı, yıl) kaynağını tam metinden ya da yayıncı sayfasından doğrula. Tek seferde yazmak doğrulama adımını atlamak anlamına gelmez; tersine, ara onay olmadığı için hatayı yakalayacak kişi yalnızca sensin.

**Yazım ilkeleri:**

- **Sentez yap, sıralama yapma.** "X (2019) şunu buldu. Y (2020) şunu buldu." zinciri zayıf bir alanyazın yazımıdır. Paragrafı bir iddiayla aç, iddiayı birden çok kaynakla destekle, kaynaklar arasındaki uyumu ya da çelişkiyi yorumla, bölümün argümanına bağla.
- **Eleştirel ol.** Çalışmaların sınırlılıklarını, yöntemsel zayıflıklarını, alanyazındaki boşlukları ve karşıt görüşleri göster. Yalnızca destekleyici kaynaklarla kurulan bir argüman hakemden geçmez.
- **İddiayı kanıtla orantılı kur.** Tek bir çalışmaya dayanan bulguyu genelleme ("araştırmalar göstermektedir ki" yerine kaç çalışma olduğunu ve bağlamını belirt).
- **Doğrudan alıntı seyrek olsun** ve yalnızca kullanıcının PDF'inden, sayfa numarasıyla yapılsın.
- **Araştırma bölümünde** sayı, tablo, tema ve katılımcı alıntısı yalnızca kullanıcının verisinden gelir. Veri yoksa yer tutucu koy (ör. `[VERİ GEREKLİ: T2 temasının frekansı]`) ve kullanıcıya sor; asla örnek değer uydurma.
- **Terim tutarlılığı.** Bir terimi seçtikten sonra (ör. "öğretim programı" ya da "müfredat") bölüm boyunca aynısını kullan. İngilizce terimin karşılığını ilk geçtiği yerde parantez içinde ver.
- **Türkçe metinde** TDK yazım kurallarına uy, çeviri kokan yapılardan kaçın ("... tarafından yapılan çalışmada ... olduğu bulunmuştur" zincirleri, gereksiz edilgen yapı yığılması).
- **Önceki metinlerden aktarma yapma.** Kullanıcının daha önce yayımlanmış bölüm, makale ya da tezinden paragraf, yöntem metni, tablo veya kaynakça bloğu kopyalanmaz; aynı bilgi gerekiyorsa yeniden yazılır ve gerektiğinde o yayına atıf yapılır. Kullanıcı kendi metnini paylaştıysa onu yalnızca içerik ve künye kaynağı olarak kullan.
- Her alt başlıktan sonra `kaynak_takip.md` dosyasında o alt başlıkta kullanılan kaynakları işaretle.

Yazım sırasında şu durumlarda dur ve kullanıcıya sor:
- Bir kaynak, planlanan argümanla çelişiyor.
- Bir alt başlık için yeterli doğrulanmış kaynak yok.
- Bir iddia için gereken veri eksik.
- Bir künye, sayı, sayfa ya da başka bir bilgi eksik veya doğrulanamıyor (bkz. madde 5).

## Adım 5: Dört aşamalı denetim

Metin dokümana yazıldıktan sonra bu dört denetimi sırayla yap ve düzeltmeleri doğrudan dokümana işle.

### 5.1 Kaynak doğrulama

Metindeki atıflarla kaynakçayı bir betikle karşılaştır; göz kararı yetmez. Hakem ve editör bu eşleşmeyi gözden kaçırabilir; hatayı yakalamak senin işin. Betik iyelik ekli atıfları da yakalamalı ("Byram'ın (2008)", "Acar'ın (2019)"), çünkü bunlar basit desenlerden kaçar; şüpheli eşleşmeleri ayrıca kaynakçada arayarak doğrula. Kontrol et:
- Metindeki her atıf kaynakçada var mı, kaynakçadaki her kaynak metinde atıf almış mı?
- Yazar soyadları ve yıllar birebir eşleşiyor mu? Aynı yazar ve yıl için a/b ekleri doğru mu?
- Kaynakçadaki her kaynağın `kaynak_takip.md` dosyasındaki durumu "doğrulandı" ya da "yalnız öz okundu" mu?
- Kaynakçadaki her DOI çözümleniyor mu, `https://doi.org/` biçiminde mi, `doi:` öneki ya da yasak bağlantı (Google Books, academia.edu, ResearchGate) var mı? Bunu da betikle tara.
- Türkçe bölümde kaynakça Türk alfabesine göre mi sıralanmış (C < Ç, G < Ğ, I < İ, O < Ö, S < Ş, U < Ü)? Python'un varsayılan sıralaması bunu yanlış yapar; özel bir sıralama anahtarı kullan.

### 5.2 APA 7 kontrolü (yayınevi kuralları önceliklidir)

- **Metin içi atıf:** iki yazarlı atıflarda bağlaç; üç ve daha fazla yazarda ilk atıftan itibaren "et al."/"vd." kullanımı; birden çok atıfta alfabetik sıra ve noktalı virgül; aynı yazarın farklı yıllarında yıl sırası; doğrudan alıntıda sayfa numarası.
- **Kaynakça:** alfabetik sıra, asılı girinti (1,27 cm), DOI'nin `https://doi.org/...` biçiminde olması, dergi adı ve cilt numarasının italik olması, kitap bölümü ve tez künyelerinin doğru biçimi.
- **Başlık düzeyleri:** APA 7'nin beş düzeyine ya da şablonun başlık stillerine uygunluk.
- **Tablo ve şekiller:** numara kalın, başlık italik ve yeni satırda; not biçimi; metinde her tablo ve şekle atıf yapılmış olması.

### 5.3 Yapay zekâ izlerini temizleme

Bölüm Türkçe ise turkish-humanizer, İngilizce ise humanizer skill'ini kullan (ortamda varsa). Bölümün diline uygun skill yoksa şunları ara ve düzelt:
- Kalıp açılış ve kapanışlar ("Günümüzde giderek artan...", "Sonuç olarak şunu söylemek mümkündür ki...", "In today's rapidly evolving...")
- Aşırı kullanılan ifadeler ("önemli bir rol oynamaktadır", "bu bağlamda", "kritik öneme sahiptir", "crucial", "pivotal", "delve")
- Zorlama üçlemeler, her paragrafın aynı uzunlukta ve aynı kalıpta olması
- "Yalnızca X değil, aynı zamanda Y" yapısının tekrar tekrar kullanılması
- Gereksiz uzun tireler ve tanıtım diline kayan abartılı sıfatlar

Bu temizlik anlamı değiştirmez; atıflara ve iddiaların gücüne dokunmaz.

### 5.4 Hakem raporu

Raporun derinliğini yayınevinin hakem sürecine göre ayarla (bkz. Temel ilke 4). Hakem süreci hafif olan kitap bölümlerinde raporu kısa tut ve bariz hatalara odakla: okuru yanıltabilecek ya da editörün ilk okumada gözüne çarpacak sorunlar. Tarz ve tercih meselelerini uzun listeler hâlinde sıralama.

Bölümü, o yayınevinin titiz bir hakemi gibi oku. Bulguları üç düzeyde yaz: **Kritik** (kabul engeli), **Önemli** (düzeltme istenir), **Küçük**. Her madde için: yer (alt başlık ve paragraf), sorun, neden sorun olduğu ve somut düzeltme önerisi.

Şunlara bak: ana argümanın netliği ve bölüm boyunca izlenebilirliği; alanyazına katkının açıkça söylenip söylenmediği; desteklenmeyen ya da aşırı genellenmiş iddialar; eksik karşıt alanyazın; alt başlıklar arası geçişler; sonuç bölümünün yalnızca özet mi olduğu yoksa öneri ve çıkarım mı sunduğu; araştırma bölümünde yöntem ile bulgu arasındaki tutarlılık.

Araştırma bölümünde ayrıca şunlara bak: sayıların bölüm boyunca tutarlılığı (ör. katılımcı sayısı bir yerde yedi, başka yerde altı olmamalı); etik kurul beyanının ve yapay zekâ kullanım beyanının bulunup bulunmadığı; konuyla ilgisiz alanlardan (ör. eğitim bölümünde sağlık ya da afet yönetimi) dolgu niteliğinde kaynak kullanılıp kullanılmadığı; bulguların kaynağı zayıf göstergelere (ör. bir arama motorundaki sonuç sayısı) dayanıp dayanmadığı.

**Denetimin sonucu:** 5.1–5.3'teki biçimsel ve mekanik sorunları doğrudan düzelt ve neyi değiştirdiğini kısa bir listeyle bildir. 5.4'teki içerik sorunları argümanı değiştirdiği için raporu kullanıcıya sun ve hangilerinin uygulanacağını sor.

## Adım 6: Word çıktısı (kullanıcı isterse, yayınevi şablon zorunlu tutuyorsa ya da Claude Docs araçları yoksa)

Claude Docs araçları yoksa bölüm zaten Adım 4'te Word'de yazılmıştır; bu adımda aşağıdaki 1. maddedeki dışa aktarmayı atla, kalan maddeleri (şablon uyumu, sayfa ölçümü, PDF kontrolü, kural listesi, gönderim) aynı dosya üzerinde uygula.

Claude Docs araçları varsa asıl teslim Claude Docs dokümanıdır. Yayınevi kendi Word şablonunda teslim istiyorsa (stiller, Word otomatik kaynakça vb.), Docs'un Word dışa aktarımı bu şablonu kullanmaz; bu durumu kullanıcıya söyle ve metin onaylandıktan sonra şablon üzerine Word dosyasını aşağıdaki adımlarla hazırla.

1. docx skill'ini Skill aracıyla yükle ve onun yönergelerine uy. Metni Claude Docs'tan markdown olarak dışa aktar; markdown dışa aktarımı bazı karakterlerin önüne ters bölü ekler (ör. `\[MEB\]`), bunları Word'e aktarmadan önce temizle.
2. **Şablon varsa** belgeyi şablonun XML'i üzerine kur: şablonun bölüm başlığı, yazar, başlık, gövde metni, tablo başlığı, tablo içi, tablo kaynağı, madde işareti ve kaynakça stillerini kullan; bunların üzerine elle biçim uygulama. Şablondaki yazar bilgisi, öz ve anahtar kelime alanlarını doldur. Teknik notlar:
   - **Yazar dipnotu:** Şablonun yazar paragrafındaki dipnot başvurusunu koru ve `footnotes.xml` içindeki örnek dipnotun metnini yazarın bilgileriyle değiştir. Birden çok yazar varsa her yazara ayrı dipnot ekle; numarayı elle üst simge olarak yazma.
   - **Kaynakçayı yeni sayfadan başlatmak:** Rehber hem kaynakçanın yeni sayfadan başlamasını hem de elle sayfa sonu verilmemesini isteyebilir. Bu durumda şablonun kendi yöntemini kopyala; çoğu şablon bunu kaynakçadan önceki bir bölüm sonuyla (section break) yapar.
   - **Başlıklar ve tablo başlıkları** sonraki paragrafla birlikte kalsın (keepNext); aksi hâlde sayfa sonunda yalnız kalırlar.
   - **Tablolar** metin alanı genişliğinde, renksiz ve şablonun tablo stilinde olsun; başlık satırı her sayfada yinelensin.
   - **Kaynakça** sola hizalı ve asılı girintili olsun; iki yana yaslanmış kaynakçada uzun DOI satırları sözcükler arasında büyük boşluklar bırakır.
   - **Köprü bağlantısı yasaksa** URL'ler düz metin olarak kalsın.
3. **Şablon yoksa** Adım 1'deki varsayılan biçimi kullan.
4. Kaynakçaya asılı girinti ve alfabetik sıra uygula.
   - **Yayınevi Word'ün otomatik kaynakça sistemini istiyorsa** kaynakları belgenin kaynak deposuna (`b:Sources`) ekle, metin içi atıfları CITATION alanı olarak kur ve kaynakçayı şablondaki BIBLIOGRAPHY alanına bağla. Şablonun seçili kaynakça stiline bak; APA 7 istenirken şablonda "APA Sixth Edition" seçili olabilir. Alanların görünen metnini APA 7'ye uygun yaz.
   - Kullanıcıya şunu açıkça söyle: Word'de alanları güncellerse ("güncelle" komutu, F9) Word kendi stiliyle metni yeniden üretir ve bu metin bazı ayrıntılarda APA 7'den sapabilir. Güncellemeden sonra hangi noktalara bakması gerektiğini listele.
   - Bu kurulum güvenilir biçimde yapılamıyorsa durumu kullanıcıya söyle ve seçenekleri sun; sessizce düz metin kaynakçaya geçme. Pratik bir ara çözüm: kaynakçayı şablonun BIBLIOGRAPHY alanının içine, APA 7'ye uygun görünen metin olarak yerleştirmek. Bu durumda kullanıcıyı uyar: kaynak deposu boş olduğu için Word'de bu alan güncellenirse liste silinebilir.
5. Belgeyi PDF'e çevir (LibreOffice), **sayfa sayısını ölç** ve sayfaları görsel olarak kontrol et. Uzunluk hedefin dışındaysa yazı tipini ya da satır aralığını küçültme; metni kısalt ya da genişlet ve kullanıcıya neyi değiştirdiğini söyle.
   - **PDF'in metin katmanını da kontrol et.** `pdftotext` ile metni çıkar ve Türkçe karakterlerin (ç, ğ, ı, İ, ö, ş, ü) ve "i" harfinin bozulmadan geldiğine bak. Yazı tipi gömme sorunu olan PDF'ler ekranda düzgün görünür ama kopyalanan metinde "şiddet" "ş,ddet", "qualitative" "qualrtatrve" olur (aynı yayınevinin basılı kitaplarında iki bölümde görüldü); bu, Google Scholar gibi dizinlerin bölümü yanlış okumasına yol açar. Sorun varsa yazı tipini gömerek yeniden dönüştür ve kullanıcıya son PDF'i Word'den almasını öner.
6. Dosya adında yalnızca harf, rakam, boşluk ve `. _ -` kullan (ör. `Kitap Bolumu - Ogretmen Failligi.docx`).
7. Teslimden önce `yayinevi_kurallari.md` listesindeki her maddeyi son dosyada tek tek kontrol et.
8. Dosyayı SendUserFile ile gönder. Yayınevi .docx ile birlikte PDF de istiyorsa PDF'i de gönder. Rehber "Word'den dönüştürülmüş PDF" istiyorsa, LibreOffice çıktısında yazı tipi ve satır kırılımı farkları olabileceğini söyle ve son PDF'i Word'den almasını öner.

**Son mesaj** kısa olsun: sayfa ve sözcük sayısı, hedefle karşılaştırması, hâlâ doğrulanamayan kaynak ya da eksik veri yer tutucusu varsa listesi ve kullanıcının henüz karar vermediği hakem maddeleri.