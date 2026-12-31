# EPODevTeam

Araştırma görevlileri olarak birlikte geliştirdiğimiz Claude skill'leri.

| Skill | Ne yapar? |
|---|---|
| `kitap-bolumu-olusturucu-v1` | Türkçe veya İngilizce akademik kitap bölümü yazar. |
| `apa-kaynakca-olusturma-v1` | DOI, bağlantı, PDF ya da kaynak listesinden APA 7 kaynakça ve metin içi atıf üretir. |
| `tubitak-proje-degerlendir-v1` | TÜBİTAK ARDEB proje önerilerini hakem formu ölçütlerine göre puanlar, forma kopyalanacak Word dosyası verir. |
| `ders-muafiyet-raporu-v2` | Aftan dönen öğrenci için Af Öğrencisi Sorumluluk Belirleme Formunu, yatay/dikey geçişle gelen öğrenci için MEÜ Ders Muafiyet Raporunu transkriptten Word olarak doldurur. |
| `gozetmenlik-duzenleyici-v1` | Karışık sınav gözetmenlik listesinden (Excel) kendi görevlerinizi ayıklar, tarihe göre sıralar ve ilk listeyle karşılaştırılmış yeni bir Excel verir. |
| `akademik-tesvik-dosyasi-v1` | Yayımlanmış kitap bölümünün akademik teşvik belgelerini toplar, eksik ve boş mektupları yakalar, başvuru sistemine yüklenecek numaralı PDF'leri hazırlar. |

## Kurulum

1. Claude'da [Plugins](https://claude.ai/customize/plugins) sayfasını açın.
2. **Add > Add marketplace** deyip `mew1010/EPODevTeam` yazın.
3. İstediğiniz skill'i kurun.
4. Güncellemeleri kendiliğinden almak için **Sync automatically** seçeneğini açın.

## Skill güncelleme

1. GitHub'da skill'in `SKILL.md` dosyasını açıp kalem simgesine tıklayın.
2. Değişikliği yapın ve **Commit changes** ile doğrudan `main`'e kaydedin.

Davetli değilseniz GitHub değişikliğinizi kendi kopyanızda (fork) açar, oradan pull request gönderebilirsiniz.

`main`'e giren her değişiklik herkese gider.

## Yeni skill ekleme

1. `plugins/kitap-bolumu-olusturucu-v1` klasörünü örnek alıp `plugins/` altında aynı yapıda yeni bir klasör açın.
2. Klasör adlarını, `plugin.json` ve `SKILL.md` içindeki `name` ve `description` alanlarını kendi skill'inize göre yazın.
3. Skill'i `.claude-plugin/marketplace.json` listesine ve yukarıdaki tabloya ekleyin.
4. Değişikliği `main`'e kaydedin.

## Kurallar

- Skill adında yalnızca küçük harf, rakam ve tire kullanın. Türkçe karakter olmasın.
- `version` alanı eklemeyin, yoksa güncellemeler kimseye ulaşmayabilir.
- Parola, API anahtarı, katılımcı verisi veya kişisel bilgi yüklemeyin.
