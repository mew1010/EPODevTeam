# Research-Assistant-Skills

Araştırma görevlileri olarak birlikte geliştirdiğimiz Claude skill'leri. Repo aynı zamanda bir Claude plugin marketplace'idir: bir kez eklersiniz, skill'leri buradan kurar ve güncel tutarsınız.

## Skill'ler

| Skill | Ne yapar? |
|---|---|
| `kitap-bolumu-olusturucu` | Türkçe veya İngilizce akademik kitap bölümü yazar (derleme ya da araştırma bulgusu sunan). |

### Gereksinimler

`kitap-bolumu-olusturucu` Word çıktısı için `docx` skill'ini, python-docx'i, LibreOffice'i ve `pdftotext`'i kullanır. Claude Docs, Consensus, `turkish-humanizer` ve `humanizer` isteğe bağlıdır.

## Kurulum

Repo private olduğu için önce GitHub'da repoya davet edilmiş ve daveti kabul etmiş olmanız gerekir.

### Claude uygulaması veya claude.ai

1. **Plugins** sayfasını açın ([claude.ai/customize/plugins](https://claude.ai/customize/plugins)).
2. **Add > Add marketplace** yolunu izleyip `mew1010/Research-Assistant-Skills` yazın.
3. İstenirse GitHub hesabınızı bağlayın (**Connect GitHub**). Claude GitHub App'in bu repoya erişimi yoksa repo sahibine haber verin.
4. Listeden istediğiniz skill'i kurun.
5. Güncellemelerin kendiliğinden gelmesi için marketplace'te **Sync automatically** seçeneğini açın. Elle çekmek için **Check for updates** seçeneğini kullanın.

### Claude Code (terminal)

```
/plugin marketplace add mew1010/Research-Assistant-Skills
/plugin install kitap-bolumu-olusturucu@research-assistant-skills
```

Bilgisayarınızdaki git'in GitHub'a giriş yapmış olması gerekir. Otomatik güncelleme varsayılan olarak kapalıdır; `/plugin` > **Marketplaces** altından açabilirsiniz.

## Var olan bir skill'i güncelleme

1. GitHub'da ilgili `SKILL.md` dosyasını açıp kalem simgesine tıklayın.
2. Değişikliği yapın, **Commit changes** deyin ve yeni bir branch ile pull request açmayı seçin.
3. Başka biri değişikliğe baksın, sonra birleştirin.

`main`'e giren her değişiklik, skill'i kullanan herkesin Claude'una talimat olarak gider. Bu yüzden doğrudan `main`'e yazmayın.

Skill'i Claude'un içindeki kopyada değiştirirseniz değişiklik buraya gelmez; düzenlemeyi repoda yapın.

## Yeni skill ekleme

1. `plugins/` altında şu yapıyı oluşturun:

   ```
   plugins/skill-adi/
   ├── .claude-plugin/
   │   └── plugin.json
   └── skills/
       └── skill-adi/
           └── SKILL.md
   ```

2. `plugin.json` dosyasını doldurun:

   ```json
   {
     "name": "skill-adi",
     "description": "Skill'in ne yaptığı ve ne zaman kullanılacağı."
   }
   ```

3. `SKILL.md` dosyası şu başlıkla başlamalı:

   ```
   ---
   name: "skill-adi"
   description: "Skill'in ne yaptığı ve ne zaman kullanılacağı."
   ---
   ```

4. `.claude-plugin/marketplace.json` içindeki `plugins` listesine ekleyin:

   ```json
   {
     "name": "skill-adi",
     "source": "./plugins/skill-adi",
     "description": "Kısa açıklama."
   }
   ```

5. Yukarıdaki tabloya bir satır ekleyip pull request açın.

### Kurallar

- Adlarda küçük harf, rakam ve tire kullanın; Türkçe karakter ve boşluk olmasın.
- `version` alanı eklemeyin. Eklenirse numara her seferinde artırılmadıkça güncelleme kimseye ulaşmaz.
- API anahtarı, parola, katılımcı verisi veya kişisel bilgi yüklemeyin. Silinse bile git geçmişinde kalır.
