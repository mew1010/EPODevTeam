# Research-Assistant-Skills

Araştırma görevlileri olarak birlikte geliştirdiğimiz Claude skill'leri.

| Skill | Ne yapar? |
|---|---|
| `kitap-bolumu-olusturucu` | Türkçe veya İngilizce akademik kitap bölümü yazar. |
| `apa-kaynakca-olusturma` | DOI, bağlantı, PDF ya da kaynak listesinden APA 7 kaynakça ve metin içi atıf üretir. |

## Kurulum

1. Claude'da [Plugins](https://claude.ai/customize/plugins) sayfasını açın.
2. **Add > Add marketplace** deyip `mew1010/Research-Assistant-Skills` yazın.
3. İstediğiniz skill'i kurun.
4. Güncellemeleri kendiliğinden almak için **Sync automatically** seçeneğini açın.

## Skill güncelleme

Davetli değilseniz GitHub değişikliğinizi kendi kopyanızda (fork) açar, oradan pull request gönderebilirsiniz.

1. GitHub'da skill'in `SKILL.md` dosyasını açıp kalem simgesine tıklayın.
2. Değişikliği yapın ve **Commit changes** derken pull request açmayı seçin.
3. Başka biri baktıktan sonra birleştirin.

`main`'e giren her değişiklik herkese gider, bu yüzden doğrudan `main`'e yazmayın.

## Yeni skill ekleme

1. `plugins/kitap-bolumu-olusturucu` klasörünü örnek alıp `plugins/` altında aynı yapıda yeni bir klasör açın.
2. Klasör adlarını, `plugin.json` ve `SKILL.md` içindeki `name` ve `description` alanlarını kendi skill'inize göre yazın.
3. Skill'i `.claude-plugin/marketplace.json` listesine ve yukarıdaki tabloya ekleyin.
4. Pull request açın.

## Kurallar

- Skill adında yalnızca küçük harf, rakam ve tire kullanın. Türkçe karakter olmasın.
- `version` alanı eklemeyin, yoksa güncellemeler kimseye ulaşmayabilir.
- Parola, API anahtarı, katılımcı verisi veya kişisel bilgi yüklemeyin.
