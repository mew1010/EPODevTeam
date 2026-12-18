"""El kitabı örnekleriyle (Bölüm 9-10) karşılaştırma. Çalıştır: python test_apa7.py"""
import apa7


def P(f, g=""):
    return {"family": f, "given": g}


def ref(r, lang="en"):
    notes = []
    return apa7.build(dict(r), lang, notes)


def eq(got, want):
    assert got == want, f"\nBEKLENEN: {want}\nÇIKAN:    {got}"


# Örnek 1: dergi makalesi, DOI, en dash
eq(ref({"type": "article", "authors": [P("McCauley", "Stewart M."), P("Christiansen", "Morten H.")], "year": "2019",
        "title": "Language Learning as Language Use: A Cross-Linguistic Model of Child Language Development",
        "container": "Psychological Review", "volume": "126", "issue": "1", "pages": "1-51",
        "doi": "10.1037/rev0000126", "translated_title": ""}),
   "McCauley, S. M., & Christiansen, M. H. (2019). Language learning as language use: A cross-linguistic model of child "
   "language development. *Psychological Review*, *126*(1), 1–51. https://doi.org/10.1037/rev0000126")

# Örnek 6: makale numarası; PLOS ONE kısaltması korunur
eq(ref({"type": "article", "authors": [P("Burin", "D."), P("Kilteni", "K."), P("Rabuffetti", "M."), P("Slater", "M."), P("Pia", "L.")],
        "year": "2019", "title": "Body ownership increases the interference between observed and executed movements",
        "container": "PLOS ONE", "volume": "14", "issue": "1", "article_number": "e0209899",
        "doi": "https://doi.org/10.1371/journal.pone.0209899"}),
   "Burin, D., Kilteni, K., Rabuffetti, M., Slater, M., & Pia, L. (2019). Body ownership increases the interference "
   "between observed and executed movements. *PLOS ONE*, *14*(1), Article e0209899. https://doi.org/10.1371/journal.pone.0209899")

# Örnek 4: 21 ve daha çok yazar -> ilk 19, üç nokta, son yazar
many = [P(f"Y{i:02d}", "A.") for i in range(1, 22)]
r4 = ref({"type": "article", "authors": many, "year": "1996", "title": "The project", "container": "J", "volume": "1", "pages": "1-2"})
assert "Y19, A., . . . Y21, A. (1996)" in r4 and "Y20" not in r4, r4

# Örnek 38: düzenlenmiş kitapta bölüm, iki editör, baskı
eq(ref({"type": "chapter", "authors": [P("Balsam", "K. F."), P("Martell", "C. R."), P("Jones", "K. P."), P("Safren", "S. A.")],
        "year": "2019", "title": "Affirmative cognitive behavior therapy with sexual and gender minority people",
        "container_editors": [P("Iwamasa", "G. Y."), P("Hays", "P. A.")],
        "container": "Culturally responsive cognitive behavior therapy: Practice and supervision", "edition": "2",
        "pages": "287–314", "publisher": ["American Psychological Association"], "doi": "10.1037/0000119-012"}),
   "Balsam, K. F., Martell, C. R., Jones, K. P., & Safren, S. A. (2019). Affirmative cognitive behavior therapy with sexual "
   "and gender minority people. In G. Y. Iwamasa & P. A. Hays (Eds.), *Culturally responsive cognitive behavior therapy: "
   "Practice and supervision* (2nd ed., pp. 287–314). American Psychological Association. https://doi.org/10.1037/0000119-012")

# Örnek 20: kitap, baskı, DOI
eq(ref({"type": "book", "authors": [P("Brown", "Laura S.")], "year": "2018", "title": "Feminist therapy", "edition": "2",
        "publisher": ["American Psychological Association"], "doi": "10.1037/0000092-000"}),
   "Brown, L. S. (2018). *Feminist therapy* (2nd ed.). American Psychological Association. https://doi.org/10.1037/0000092-000")

# Örnek 50: kurum yazarlı rapor, rapor numarası, üst kurum yayıncı
eq(ref({"type": "report", "authors": [{"name": "National Cancer Institute"}], "year": "2018",
        "title": "Facing forward: Life after cancer treatment", "report_no": "NIH Publication No. 18-2424",
        "publisher": ["U.S. Department of Health and Human Services, National Institutes of Health"],
        "url": "https://www.cancer.gov/x.pdf"}),
   "National Cancer Institute. (2018). *Facing forward: Life after cancer treatment* (NIH Publication No. 18-2424). "
   "U.S. Department of Health and Human Services, National Institutes of Health. https://www.cancer.gov/x.pdf")

# Örnek 111: yazar ve site aynı -> site adı yazılmaz; tam tarih
eq(ref({"type": "webpage", "authors": [{"name": "Centers for Disease Control and Prevention"}], "year": "2018", "month": 1,
        "day": 23, "title": "People at high risk of developing flu-related complications",
        "container": "Centers for Disease Control and Prevention", "url": "https://www.cdc.gov/flu"}),
   "Centers for Disease Control and Prevention. (2018, January 23). *People at high risk of developing flu-related "
   "complications*. https://www.cdc.gov/flu")

# Örnek 114: erişim tarihi
eq(ref({"type": "webpage", "authors": [{"name": "U.S. Census Bureau"}], "title": "U.S. and world population clock",
        "publisher": [], "container": "U.S. Department of Commerce", "url": "https://www.census.gov/popclock/",
        "retrieved": "2019-07-03"}),
   "U.S. Census Bureau. (n.d.). *U.S. and world population clock*. U.S. Department of Commerce. Retrieved July 3, 2019, "
   "from https://www.census.gov/popclock/")

# Örnek 65: veri tabanındaki tez
eq(ref({"type": "thesis", "authors": [P("Hollander", "M. M.")], "year": "2017",
        "title": "Resistance to authority: Methodological innovations and new lessons from the Milgram experiment",
        "keep_caps": ["Milgram"], "publication_no": "10289373", "institution": "University of Wisconsin–Madison",
        "archive": "ProQuest Dissertations and Theses Global"}),
   "Hollander, M. M. (2017). *Resistance to authority: Methodological innovations and new lessons from the Milgram "
   "experiment* (Publication No. 10289373) [Doctoral dissertation, University of Wisconsin–Madison]. ProQuest "
   "Dissertations and Theses Global.")

# Örnek 64: yayımlanmamış tez
eq(ref({"type": "thesis", "authors": [P("Harris", "L.")], "year": "2014", "published": False,
        "title": "Instructional leadership perceptions and practices of elementary school leaders",
        "institution": "University of Virginia"}),
   "Harris, L. (2014). *Instructional leadership perceptions and practices of elementary school leaders* [Unpublished "
   "doctoral dissertation]. University of Virginia.")

# Örnek 28: çeviri + baskı; özgün yayın yılı sonda
eq(ref({"type": "book", "authors": [P("Piaget", "J."), P("Inhelder", "B.")], "year": "1969", "title": "The psychology of the child",
        "translators": [P("Weaver", "H.")], "edition": "2", "publisher": ["Basic Books"], "original_year": "1966"}),
   "Piaget, J., & Inhelder, B. (1969). *The psychology of the child* (H. Weaver, Trans.; 2nd ed.). Basic Books. "
   "(Original work published 1966)")

# Örnek 12: editör yazar yerinde
assert ref({"type": "book", "editors": [P("Schmid", "Hans-Jörg")], "year": "2017", "title": "Entrenchment",
            "publisher": ["American Psychological Association", "De Gruyter Mouton"]}).startswith(
    "Schmid, H.-J. (Ed.). (2017). *Entrenchment*. American Psychological Association; De Gruyter Mouton.")

# Bölüm 9.29: Inc./LLC atılır
assert "Springer Nature." in ref({"type": "book", "authors": [P("A", "B")], "year": "2020", "title": "T",
                                  "publisher": ["Springer Nature, Inc."]})

# Bölüm 9.46-9.47: sıralama ve a/b harfleri
recs = [{"id": i, "type": "book", "authors": [P(*a) for a in au], "title": t, **d} for i, au, t, d in [
    ("p3", [("Patel", "S. N.")], "Beta", {"year": "2020"}),
    ("p5", [("Patel", "S. N.")], "X", {"year": "in press"}),
    ("p1", [("Patel", "S. N.")], "X", {}),
    ("p4", [("Patel", "S. N.")], "Alpha", {"year": "2020", "month": 4}),
    ("p2", [("Patel", "S. N.")], "X", {"year": "2016"}),
    ("d2", [("Davison", "T. E."), ("McCabe", "M. P.")], "X", {"year": "2015"}),
    ("d1", [("Davison", "T. E.")], "X", {"year": "2019"}),
    ("l2", [("Loftus", "E. F.")], "X", {"year": "2000"}),
    ("l1", [("Loft", "V. H.")], "X", {"year": "2010"}),
]]
apa7.order(recs, "en")
eq([r["id"] for r in recs], ["d1", "d2", "l1", "l2", "p1", "p2", "p3", "p4", "p5"])
eq([r.get("_letter") for r in recs if r["id"] in ("p3", "p4")], ["a", "b"])

# Bölüm 8.17-8.18: et al. ve belirsizlik
cases = [{"id": "k1", "type": "article", "year": "2017", "title": "A",
          "authors": [P(f) for f in ["Kapoor", "Bloom", "Montez", "Warner", "Hill"]]},
         {"id": "k2", "type": "article", "year": "2017", "title": "B",
          "authors": [P(f) for f in ["Kapoor", "Bloom", "Zucker", "Tang"]]},
         {"id": "h1", "type": "article", "year": "2015", "title": "C", "authors": [P(f) for f in ["Hasan", "Liang", "Kahn", "Jones-Miller"]]},
         {"id": "h2", "type": "article", "year": "2015", "title": "D", "authors": [P(f) for f in ["Hasan", "Liang", "Kahn", "Weintraub"]]},
         {"id": "s1", "type": "article", "year": "2020", "title": "E", "authors": [P("Salas"), P("D'Agostino")]},
         {"id": "m1", "type": "article", "year": "2020", "title": "F", "authors": [P(f) for f in ["Martin", "X", "Y"]]}]
c = apa7.citations(cases, "en")
eq(c["k1"][1], "Kapoor, Bloom, Montez, et al. (2017)")
eq(c["h2"][0], "(Hasan, Liang, Kahn, & Weintraub, 2015)")
eq(c["h1"][1], "Hasan, Liang, Kahn, and Jones-Miller (2015)")
eq(c["s1"], ("(Salas & D'Agostino, 2020)", "Salas and D'Agostino (2020)"))
eq(c["m1"][0], "(Martin et al., 2020)")
eq(apa7.citations(cases, "tr")["m1"], ("(Martin vd., 2020)", "Martin vd. (2020)"))
eq(apa7.citations(cases, "tr")["s1"][0], "(Salas ve D'Agostino, 2020)")

# Bölüm 8.20: aynı soyadı, farklı ad baş harfi
c = apa7.citations([{"id": "a", "year": "2015", "authors": [P("Taylor", "J. M."), P("Neimeyer", "G. J.")]},
                    {"id": "b", "year": "2014", "authors": [P("Taylor", "T.")]}], "en")
eq(c["a"][0], "(J. M. Taylor & Neimeyer, 2015)")

# Bölüm 8.21: kurum kısaltması
c = apa7.citations([{"id": "a", "year": "2020", "abbr": "NIMH", "authors": [{"name": "National Institute of Mental Health"}]}], "en")
eq(c["a"][0], "(National Institute of Mental Health [NIMH], 2020)")
eq(c["a"][2][0], "(NIMH, 2020)")

# Bölüm 8.14: yazarsız eser
c = apa7.citations([{"id": "a", "type": "article", "year": "2018", "title": "Understanding sensory memory"}], "en")
eq(c["a"][0], "(“Understanding Sensory Memory,” 2018)")

# Türkçe: büyük harfle gelen başlık, I/İ dönüşümü, özel ad koruma
t, low = apa7.sentence_case("TÜRKİYE'DE ÖĞRETMEN ADAYLARININ İLETİŞİM BECERİLERİ: BİR KARMA YÖNTEM ARAŞTIRMASI", "tr", ["Türkiye'de"])
eq(t, "Türkiye'de öğretmen adaylarının iletişim becerileri: Bir karma yöntem araştırması")
eq(apa7.sentence_case("Self-Report Measures of ADHD in Study 2", "en")[0], "Self-report measures of ADHD in Study 2")
eq(apa7.sentence_case("Effects of iPad use on reading in Turkey", "en")[0], "Effects of iPad use on reading in Turkey")
eq(apa7.fix_caps_name("YILMAZ", "tr"), "Yılmaz")
eq(apa7.initials("Ai-Jun", "en"), "A.-J.")
eq(apa7.initials("Lee-ann", "en"), "L.")
eq(apa7.initials("İsmail Hakkı", "tr"), "İ. H.")

# Türkçe kaynakça: vd. değil, kaynakçada & kalır; ss. ve içinde
eq(ref({"type": "chapter", "authors": [P("YILMAZ", "AHMET")], "year": "2021", "title": "Nitel araştırmada geçerlik",
        "container_editors": [P("Kaya", "Zeynep")], "container": "Eğitimde araştırma yöntemleri", "pages": "45-67",
        "publisher": ["Pegem Akademi"], "lang": "tr"}, "tr"),
   "Yılmaz, A. (2021). Nitel araştırmada geçerlik. Z. Kaya (Ed.), *Eğitimde araştırma yöntemleri* içinde (ss. 45–67). "
   "Pegem Akademi.")
eq(ref({"type": "thesis", "authors": [P("Demir", "Ece")], "year": "2019", "title": "Üstbiliş ve okuma", "lang": "tr",
        "thesis_kind": "masters", "publication_no": "612345", "institution": "Hacettepe Üniversitesi",
        "archive": "YÖK Ulusal Tez Merkezi"}, "tr"),
   "Demir, E. (2019). *Üstbiliş ve okuma* (Tez No. 612345) [Yüksek lisans tezi, Hacettepe Üniversitesi]. YÖK Ulusal Tez Merkezi.")

# Türkçe sıralama: Ç, C'den sonra; Ö, O'dan sonra
recs = [{"id": x, "year": "2020", "title": "t", "authors": [P(x, "A.")]} for x in ["Çelik", "Ozan", "Cengiz", "Öztürk"]]
eq([r["id"] for r in apa7.order(recs, "tr")], ["Cengiz", "Çelik", "Ozan", "Öztürk"])

# Başka dilde kaynak uyarısı (Bölüm 9.38)
n = []
apa7.build({"id": "z", "type": "article", "authors": [P("A", "B")], "year": "2020", "title": "Öğrenme üzerine",
            "container": "Eğitim ve Bilim", "volume": "1", "pages": "1-2"}, "en", n)
assert ("ceviri", "z") in n, n

print("Tüm testler geçti.")
assert apa7.detect_lang("Pupil Control Ideology and Beliefs") == "en"
assert apa7.detect_lang("Okul Öncesi Öğretmen Adayları") == "tr"
print("Dil testleri geçti.")
# Karışık dil: ad küçültme adın kendi diline göre
eq(apa7.fix_caps_name("WILLIAMS", "en"), "Williams")
eq(apa7.person({"family": "IŞIK", "given": "İSMAİL"}, "en"), "Işık, İ.")
r = {"type": "article", "title": "Social anxiety in adolescents", "authors": [P("WILLIAMS", "JOHN")]}
apa7.normalize_names(r)
eq(apa7.person(r["authors"][0], "tr"), "Williams, J.")  # Türkçe çıktıda İngilizce ad bozulmaz
eq(apa7.person({"family": "KILIÇ", "given": "AYŞE"}, "tr"), "Kılıç, A.")
# a/b: aynı kişi farklı yazılmış ad
recs = [{"id": "x", "year": "2020", "title": "B", "authors": [P("Smith", "John")]},
        {"id": "y", "year": "2020", "title": "A", "authors": [P("Smith", "J.")]}]
eq([r.get("_letter") for r in apa7.order(recs, "en")], ["a", "b"])
eq(apa7.citations(cases, "tr", ampersand=True)["s1"][0], "(Salas & D'Agostino, 2020)")

print("Karışık dil testleri geçti.")

# --- Kullanıcı tercihleri (Türkçe)
three = {"type": "article", "authors": [P("Yılmaz", "A."), P("Kaya", "B."), P("Demir", "C.")], "year": "2020",
         "title": "Okuma", "container": "Eğitim ve Bilim", "volume": "45", "issue": "2", "article_number": "e0209899", "lang": "tr"}
eq(ref(three, "tr"), "Yılmaz, A., Kaya, B. ve Demir, C. (2020). Okuma. *Eğitim ve Bilim*, *45*(2), e0209899.")
eq(apa7.build(dict(three), "tr", [], ampersand=True), "Yılmaz, A., Kaya, B., & Demir, C. (2020). Okuma. *Eğitim ve Bilim*, *45*(2), e0209899.")
eq(ref(dict(three, lang="en", title="Reading"), "en").split("*45*(2), ")[1], "Article e0209899.")
eq(apa7.edition("2", None, "tr"), "2. baskı")
eq(apa7.citations([{"id": "a", "type": "article", "year": "2018", "title": "Bellek üzerine"}], "tr")["a"][0], "(“Bellek Üzerine”, 2018)")
eq(apa7.citations([{"id": "a", "type": "article", "year": "2018", "title": "On memory"}], "en")["a"][0], "(“On Memory,” 2018)")
ch = {"type": "chapter", "authors": [P("Akın", "A.")], "year": "2019", "title": "Bölüm", "container": "Kitap",
      "container_editors": [P("Kaya", "Z."), P("Ak", "B.")], "pages": "45-67", "publisher": ["Pegem"], "lang": "tr", "edition": "2"}
eq(ref(ch, "tr"), "Akın, A. (2019). Bölüm. Z. Kaya ve B. Ak (Ed.), *Kitap* içinde (2. baskı, ss. 45–67). Pegem.")

# --- Neon'un bulduğu ve doğrulanan hatalar
eq(ref({"type": "article", "authors": [P("Hess", "A.")], "year": "2019", "month": 1, "day": 3, "title": "Cats who take direction",
        "container": "The New York Times", "pages": "C1"}, "en"),
   "Hess, A. (2019, January 3). Cats who take direction. *The New York Times*, C1.")
eq(ref({"type": "book", "authors": [P("Freud", "S.")], "year": "2010", "title": "T", "translators": [P("Strachey", "J."), P("Freud", "A.")]}, "en"),
   "Freud, S. (2010). *T* (J. Strachey & A. Freud, Trans.).")
eq(apa7.sentence_case("Reading Comprehension—A New View", "en")[0], "Reading comprehension—A new view")
eq(apa7.title_case("a follow-up study", "en"), "A Follow-Up Study")
tay = apa7.citations([{"id": "a", "year": "2020", "authors": [P("Taylor", "A."), P("Xu"), P("Yu")]},
                      {"id": "b", "year": "2020", "authors": [P("Taylor", "B."), P("Zhu"), P("Wu")]}], "en")
eq(tay["a"][0], "(A. Taylor et al., 2020)")
eq([r["id"] for r in apa7.order([{"id": "x", "authors": [P("Aristotle")], "year": "ca. 350 B.C.E.", "title": "P"},
                                 {"id": "y", "authors": [P("Bacon")], "year": "2000", "title": "Q"}], "en")], ["x", "y"])
eq([r.get("_letter") for r in apa7.order([{"id": "x", "year": "2020", "title": "Alpha"}, {"id": "y", "year": "2020", "title": "Beta"}], "en")],
   [None, None])
eq([r["id"] for r in apa7.order([{"id": "Zeynep", "year": "1", "title": "t", "authors": [P("Zeynep")]},
                                 {"id": "Williams", "year": "1", "title": "t", "authors": [P("Williams")]},
                                 {"id": "Émile", "year": "1", "title": "t", "authors": [P("Émile")]}], "tr")], ["Émile", "Williams", "Zeynep"])
eq(apa7.person({"family": "GÜL", "given": "CAN"}, "tr"), "Gül, C.")
eq(apa7.person({"family": "LI", "given": "J.K."}, "en"), "Li, J. K.")
eq(apa7.sentence_case("EFFECTS OF IPAD AND ADHD ON READING", "en", ["iPad", "ADHD"])[0], "Effects of iPad and ADHD on reading")
eq(apa7.sentence_case("IPAD USE IN CLASSROOMS", "en", ["iPad"])[0], "iPad use in classrooms")
conf = [{"id": "a", "type": "conference", "authors": [P("Yılmaz", "A.")], "year": "2024", "date_text": "2024, 12–14 Eylül", "title": "Bir"},
        {"id": "b", "type": "conference", "authors": [P("Yılmaz", "A.")], "year": "2024", "date_text": "2024, 10–12 Ekim", "title": "İki"}]
out = apa7.render(conf, "tr")
assert "Yılmaz, A. (2024a, 12–14 Eylül). *Bir*.\n" in out, out
eq(ref({"type": "report", "authors": [{"name": "MEB"}], "year": "2024", "title": "Eğitim raporu", "report_no": "2024-05", "lang": "tr"}, "tr"),
   "MEB. (2024). *Eğitim raporu* (Rapor No. 2024-05).")
eq(ref({"type": "thesis", "authors": [P("Ak", "B.")], "year": "2020", "title": "Tez", "lang": "tr"}, "tr"), "Ak, B. (2020). *Tez* [Doktora tezi].")
eq(apa7.meta_people("Türk Eğitim Derneği"), [{"name": "Türk Eğitim Derneği"}])
eq(apa7.meta_people("Ali Yılmaz, Ayşe Kaya"), [{"family": "Yılmaz", "given": "Ali"}, {"family": "Kaya", "given": "Ayşe"}])
eq(apa7.meta_people("Yılmaz, Ali Rıza"), [{"family": "Yılmaz", "given": "Ali Rıza"}])

# --- Yalnızca hatalılar: 3 kaynaklık listede yalnızca yanlış yazılan geri gelir
good = "Ak, B. (2020). Tez. *Eğitim ve Bilim*, *1*(1), 1–2."
lst = [{"id": "k1", "type": "article", "authors": [P("Ak", "B.")], "year": "2020", "title": "Tez", "container": "Eğitim ve Bilim",
        "volume": "1", "issue": "1", "pages": "1-2", "lang": "tr", "_input": good},
       {"id": "k2", "type": "article", "authors": [P("Can", "D.")], "year": "2021", "title": "Okul", "container": "Eğitim ve Bilim",
        "volume": "2", "issue": "1", "pages": "3-4", "lang": "tr", "_input": "Can D. 2021. Okul. Eğitim ve Bilim 2(1) 3-4"},
       {"id": "k3", "type": "article", "authors": [P("Dal", "E.")], "year": "2022", "title": "Sınıf", "container": "Eğitim ve Bilim",
        "volume": "3", "issue": "1", "pages": "5–6", "lang": "tr", "_input": "Dal, E. (2022). Sınıf. Eğitim ve Bilim, 3(1), 5–6."}]
out = apa7.render(lst, "tr", sadece_hatali=True)
assert "Düzeltilecek ya da yeni kaynaklar: 1/3" in out and "Can, D." in out and "Ak, B." not in out, out
out = apa7.render(lst, "tr", sadece_hatali=True)  # ikinci turda değişiklik yoksa hiçbiri
assert "Hatalı kaynak yok." in out, out
eq(ref({"type": "article", "authors": [P("Ak", "B.")], "year": "2020", "title": "Learning to read.", "translated_title": "Okumayı öğrenme",
        "container": "Reading", "volume": "1", "pages": "1-2"}, "tr"), "Ak, B. (2020). Learning to read [Okumayı öğrenme]. *Reading*, *1*, 1–2.")
n = []  # varsayılan: çeviri yok, uyarı da yok
eq(apa7.build({"type": "article", "authors": [P("Ak", "B.")], "year": "2020", "title": "Learning to read.", "translated_title": "Okumayı öğrenme",
               "container": "Reading", "volume": "1", "pages": "1-2"}, "tr", n, ceviri=False), "Ak, B. (2020). Learning to read. *Reading*, *1*, 1–2.")
assert not n, n
print("Düzeltme testleri geçti.")
