---
name: apa-kaynakca-olusturma-v1
description: DOI, bağlantı, PDF ya da dağınık yazılmış kaynak listesinden APA 7'ye uygun kaynakça ve metin içi atıflar (ayraç içi ve anlatı içi) üretir. Türkçe (vd., t.y., ss.) ve İngilizce (et al., n.d., pp.) yazar. Biçimlendirmeyi betik yapar, token harcamaz. Kullanıcı "APA'ya çevir", "kaynakça oluştur", "kaynakçamı düzelt", "atıf ver", "metin içi atıf", "APA 7", "references", "bu DOI'leri yaz" ya da "bu PDF'lerin kaynakçası" dediğinde kullanılır.
---
# APA 7 Kaynakça Oluşturma

Biçimlendirmeyi `scripts/apa7.py` yapar (APA 7, Bölüm 6.17, 8, 9, 10, 11). Betiğin çıktısını elle yeniden yazma: düzeltmeyi kayıt dosyasında yap, betiği yeniden çalıştır. Her makale için ayrı bir kayıt dosyası kullan (ör. `kayitlar-makale1.json`).

## İş akışı

**1. Dil.** Varsayılan Türkçe (`--dil tr`). İngilizce metin için `--dil en`. Belli değilse tek soru sor.

**2. Topla.** DOI, bağlantı, PDF yolu, her satırında bir kaynak olan `.txt` dosyası ya da tırnak içinde serbest satır verilebilir:

```
python scripts/apa7.py topla "10.1037/rev0000126" makale.pdf liste.txt -o kayitlar.json
```

Dosya zaten varsa yeni kaynaklar eklenir, önceki düzeltmeler korunur. Betiğin bulamadıkları `ELLE:` satırıyla gelir.

**3. Elle tamamla.** Her `ELLE:` satırı için kaynakta gördüğün bilgiyle bir kayıt yaz ve `kayitlar` listesine ekle. Bilgi uydurma. Alanlar ve betiğin desteklemediği türlerin şablonları [kurallar.md](kurallar.md) dosyasındadır.

**4. Yaz.**

```
python scripts/apa7.py yaz kayitlar.json --dil tr --html kaynakca.html
```

Ayarlar (yalnızca kullanıcı isterse):
- `--ampersand`: dergi "&" istiyorsa. Varsayılan Türkçede atıfta ve kaynakçada "ve".
- `--onyayin`: "Erken görünüm." yerine "Çevrim içi ön yayın.".
- `--ceviri`: başka dildeki başlıklara köşeli parantez içinde çeviri ekle (Bölüm 9.38). Varsayılan olarak eklenmez; Türk dergileri İngilizce başlık çevirisi istemiyor.

**5. Kontrol listesi.** Çıktının sonundaki "Kontrol edilecekler" maddelerini kayıtta düzelt ve 4. adımı yeniden çalıştır:
- Başlık cümle düzenine çevrildi: küçülen özel ad varsa `keep_caps` listesine yaz; yoksa `"keep_caps": []` yaz.
- Başlık çevirisi (yalnızca `--ceviri` ile): `translated_title` alanına kısa çeviriyi cümle düzeninde yaz (Bölüm 9.38).
- Eksik alan: kaynakta ara, bulamazsan kullanıcıya sor.
- Gerisini denetlediysen kayda `"kontrol_edildi": true` yaz; uyarı bir daha çıkmaz.

**6. Sonuç.** İlk seferde kaynakçanın tamamını, atıf tablosunu ve kullanıcıya kalan soruları ver. İtalikler `*...*` ile gösterilir. HTML dosyası Word'e kopyalanabilir; asılı girintinin Word'de korunduğu denenmedi.

## Sonraki turlar

İkinci bir düzeltmede ya da kullanıcı yeni kaynak eklediğinde (ya da güncel listesini yapıştırdığında) aynı kayıt dosyasıyla 2. ve 4. adımı çalıştır, 4. adıma `--sadece-hatali` ekle. Betik yalnızca kullanıcının elindeki metinden farklı olan, yeni ya da uyarılı kaynakları yazar. Hiçbiri yoksa "Hatalı kaynak yok." der. Yapıştırılan düz metinde italik denetlenemez; bunu kullanıcıya söyle.

## Örnek

Talep: "Şu DOI'yi Türkçe makalem için yaz: 10.1037/rev0000126"

```
McCauley, S. M. ve Christiansen, M. H. (2019). Language learning as language use: A cross-linguistic model of child language development. *Psychological Review*, *126*(1), 1–51. https://doi.org/10.1037/rev0000126
```

Atıflar: (McCauley ve Christiansen, 2019) / McCauley ve Christiansen (2019).

## Ek dosyalar

- [kurallar.md](kurallar.md): kayıt alanları, betiğin desteklemediği türlerin şablonları, metin içi atıf özel durumları.
- `scripts/test_apa7.py`: betik değiştirilirse `python scripts/test_apa7.py` çalıştır.

Gereksinimler: Python 3.8+; PDF için `pypdf`, `pymupdf` ya da `pdftotext`; `api.crossref.org` ve `doi.org` adreslerine internet erişimi.
