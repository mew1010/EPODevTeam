#!/usr/bin/env python3
"""APA 7 kaynakça ve metin içi atıf üretici.

Kullanım:
  python apa7.py topla GİRDİ... -o kayitlar.json   # DOI, bağlantı, PDF yolu, .txt liste ya da serbest kaynak satırı
  python apa7.py yaz kayitlar.json [--dil tr|en] [--html cikti.html]

Yalnızca standart kütüphane gerekir. PDF okumak için pypdf, PyMuPDF ya da pdftotext'ten biri yeterlidir.
Kurallar: APA Publication Manual 7. baskı, Bölüm 6.17, 8, 9, 10.
"""
import argparse
import html
import json
import os
import re
import subprocess
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

# ---------------------------------------------------------------- dil tablosu
# Türkçe karşılıklar yaygın Türkçe APA 7 uygulamasıdır; APA el kitabında Türkçe karşılık yoktur.
AYLAR = {
    "en": ["January", "February", "March", "April", "May", "June", "July",
           "August", "September", "October", "November", "December"],
    "tr": ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz",
           "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"],
}
T = {
    "en": dict(etal="et al.", ve="and", nd="n.d.", inpress="in press", p="p.", pp="pp.",
               ed1="Ed.", edn="Eds.", trans="Trans.", vol="Vol.", article="Article",
               aop="Advance online publication.", doctoral="Doctoral dissertation",
               masters="Master's thesis", unpub="Unpublished", pubno="Publication No.",
               reportno="Report No.", refs="References", anon="Anonymous"),
    "tr": dict(etal="vd.", ve="ve", nd="t.y.", inpress="baskıda", p="s.", pp="ss.",
               ed1="Ed.", edn="Ed.", trans="Çev.", vol="Cilt", article="",
               aop="Erken görünüm.", doctoral="Doktora tezi",
               masters="Yüksek lisans tezi", unpub="Yayımlanmamış", pubno="Tez No.",
               reportno="Rapor No.", refs="Kaynakça", anon="Anonim"),
}

# ---------------------------------------------------------------- Türkçe duyarlı harf işlemleri
def lower(s, lang):
    if lang == "tr":
        s = s.replace("I", "ı").replace("İ", "i")
    return s.replace("İ", "i").lower()


def upper_first(s, lang):
    if not s:
        return s
    c = s[0]
    if lang == "tr" and c == "i":
        c = "İ"
    elif lang == "tr" and c == "ı":
        c = "I"
    else:
        c = c.upper()
    return c + s[1:]


def detect_lang(text):
    t = " " + (text or "").lower() + " "  # Türkçe küçültme burada I'yı ı yapıp İngilizceyi Türkçe sanardı
    if re.search(r"[çğıışöüÇĞİŞÖÜ]", text or "") or re.search(r" (ve|bir|ile|için|bu|olarak|üzerine|ilişkin) ", t):
        return "tr"
    return "en"


MINOR_EN = {"a", "an", "the", "and", "as", "but", "for", "if", "nor", "or", "so", "yet",
            "at", "by", "in", "of", "off", "on", "per", "to", "up", "via"}
MINOR_TR = {"ve", "ile", "veya", "ya", "da", "de", "ki"}
WORD_RE = re.compile(r"^([^\w]*)([\w'’.\-]+?)([^\w]*)$", re.UNICODE)


def is_all_caps(text):
    letters = [c for c in text if c.isalpha()]
    return len(letters) > 3 and all(c.isupper() for c in letters)


def keep_capital(core, whole_caps):
    """Kısaltma (ADHD), iç büyük harf (iPad, McCauley) ya da rakamlı kod (DSM-5) korunur."""
    if whole_caps:
        return False
    if any(c.isdigit() for c in core) and any(c.isupper() for c in core):
        return True
    # "Cross-Linguistic" gibi tireli sözcüklerde her parça ayrı bakılır
    return any(any(c.isupper() for c in part[1:]) for part in re.split(r"[-–'’]", core))


def sentence_case(title, lang, keep=()):
    """Bölüm 6.17: ilk sözcük, alt başlığın ilk sözcüğü, numaralı adlar ve özel adlar büyük kalır.
    Döner: (yeni başlık, büyük harfi küçültülen sözcükler)."""
    if not title:
        return title, []
    words = title.split()
    caps_mid = [w for w in words[1:] if w[:1].isupper()]
    long_mid = [w for w in words[1:] if len(w) >= 4]
    whole_caps = is_all_caps(title)
    # Başlık zaten cümle düzenindeyse dokunma (ortadaki büyük harfler özel addır).
    # 0.5: uzun sözcüklerin yarıdan azı büyük harfliyse başlık zaten cümle düzenindedir
    if not whole_caps and long_mid and len([w for w in long_mid if w[:1].isupper()]) / len(long_mid) < 0.5:
        return title, []
    keep_l = {lower(k, lang) for k in keep}
    title = re.sub(r"\s*—\s*", "— ", title)  # uzun tireden sonraki sözcük ayrı başlar (Bölüm 6.6)
    words = title.split()
    out, lowered, start = [], [], True
    for i, w in enumerate(words):
        m = WORD_RE.match(w)
        pre, core, post = m.groups() if m else ("", w, "")
        nxt = words[i + 1] if i + 1 < len(words) else ""
        if lower(core.strip(".’'"), lang) in keep_l or lower(core, lang) in keep_l:  # keep_caps her zaman yazıldığı gibi
            new = next((k for k in keep if lower(k, lang) in (lower(core, lang), lower(core.strip(".’'"), lang))), core)
        elif start:
            new = core if keep_capital(core, whole_caps) else upper_first(lower(core, lang), lang)
        elif keep_capital(core, whole_caps):
            new = core
        elif core[:1].isupper() and not post and re.match(r"^\(?\d+|^[A-Z]\b", nxt):  # Bölüm 6.19: Study 2, Wave 26
            new = core if not whole_caps else upper_first(lower(core, lang), lang)
        else:
            new = lower(core, lang)
            if core[:1].isupper() and lower(core, lang) not in MINOR_EN | MINOR_TR:
                lowered.append(core)
        out.append(pre + new + post)
        start = bool(re.search(r"[:?!—]$|\.$", w)) and not re.search(r"\b[A-Z]\.$", w)
    return " ".join(out).replace("— ", "—"), lowered


def title_case(title, lang):
    """Bölüm 6.17: dergi adı ve metin içi başlık için."""
    words, out, start = title.split(), [], True
    minor = MINOR_TR if lang == "tr" else MINOR_EN
    for w in words:
        m = WORD_RE.match(w)
        pre, core, post = m.groups() if m else ("", w, "")
        base = lower(core, lang) if is_all_caps(title) else core
        if not start and lower(base, lang) in minor:
            new = lower(base, lang)
        elif keep_capital(core, is_all_caps(title)):
            new = core
        else:
            new = "-".join(upper_first(p, lang) for p in base.split("-"))  # Bölüm 6.17: "Self-Report", "Follow-Up"
        out.append(pre + new + post)
        start = bool(re.search(r"[:?!—]$", w))
    return " ".join(out)


# ---------------------------------------------------------------- yazar biçimi
def initials(given, lang):
    """Bölüm 9.8: 'Ai-Jun' -> 'A.-J.', 'Lee-ann' -> 'L.', 'J.K.' -> 'J. K.'."""
    parts = []
    for tok in re.split(r"\s+|(?<=\.)(?=\w)", given.strip()):
        tok = tok.strip(".")
        if not tok:
            continue
        hy = tok.split("-")
        if len(hy) > 1 and hy[1][:1].isupper():
            parts.append("-".join(upper_first(h[:1], lang) + "." for h in hy if h))
        else:
            parts.append(upper_first(tok[:1], lang) + ".")
    return " ".join(parts)


def name_caps(s):
    """Adlarda kısa soyadı da (LI, GÜL) büyük harfli sayılır; nokta varsa baş harftir (J.K.)."""
    letters = [c for c in s if c.isalpha()]
    return len(letters) >= 2 and all(c.isupper() for c in letters) and "." not in s


def fix_caps_name(name, lang):
    # lang: kaynağın dili (çıktı dili değil). Türkçe harf varsa her zaman Türkçe kural: IŞIK -> Işık
    if re.search(r"[ÇĞİŞÖÜçğışöü]", name):
        lang = "tr"
    if name_caps(name) or name.islower() and len(name) > 3 and " " not in name:
        return " ".join("-".join(upper_first(lower(h, lang), lang) for h in w.split("-")) for w in name.split())
    return name


def person(a, lang):
    if "name" in a:
        return a["name"]
    fam = fix_caps_name(a.get("family", ""), lang)
    ini = initials(fix_caps_name(a.get("given", ""), lang), lang) if a.get("given") else ""
    s = f"{fam}, {ini}" if ini else fam
    if a.get("suffix"):
        s += ", " + a["suffix"]
    if a.get("username"):
        s += f" [{a['username']}]"
    return s


def person_plain(a, lang):
    """Editör adları kaynak ögesinde çevrilmeden yazılır: 'E. E. Editor'."""
    if "name" in a:
        return a["name"]
    ini = initials(fix_caps_name(a.get("given", ""), lang), lang) if a.get("given") else ""
    return (ini + " " if ini else "") + fix_caps_name(a.get("family", ""), lang)


def join_names(names, groups_only=False, conj="&"):
    if len(names) == 1:
        return names[0]
    if len(names) >= 21:  # Bölüm 9.8: 21 ve üzeri yazarda ilk 19, üç nokta, son yazar
        return ", ".join(names[:19]) + ", . . . " + names[-1]
    if conj != "&":  # Türkçe "ve": öncesine virgül konmaz (TDK)
        return ", ".join(names[:-1]) + f" {conj} " + names[-1]
    if len(names) == 2 and groups_only:
        return f"{names[0]} & {names[1]}"
    return ", ".join(names[:-1]) + ", & " + names[-1]


def end_dot(s):
    s = s.rstrip()
    if not s:
        return ""
    return s if s.endswith((".", "?", "!")) else s + "."


# ---------------------------------------------------------------- tarih
def date_parts(r):
    y = r.get("year")
    if y in (None, "", "n.d.", "t.y."):
        return ("nd", None, None, None)
    if str(y).lower() in ("in press", "baskıda"):
        return ("press", None, None, None)
    return ("y", str(y), r.get("month"), r.get("day"))


def year_label(r, L):
    kind, y, _, _ = date_parts(r)
    base = {"nd": L["nd"], "press": L["inpress"]}.get(kind, y)
    letter = r.get("_letter", "")
    if letter:
        base += ("-" + letter) if kind != "y" else letter
    return base


def date_elem(r, L, lang):
    if r.get("date_text"):
        return "(" + re.sub(r"^(\d{4})", r"\g<1>" + r.get("_letter", ""), r["date_text"], count=1) + ")."
    kind, y, mo, d = date_parts(r)
    s = year_label(r, L)
    if kind == "y" and (mo or r.get("season")):
        if r.get("season"):
            s += ", " + r["season"]
        elif lang == "tr":
            s += ", " + (f"{d} " if d else "") + AYLAR["tr"][int(mo) - 1]
        else:
            s += ", " + AYLAR["en"][int(mo) - 1] + (f" {d}" if d else "")
    return f"({s})."


def retrieved(r, L, lang):
    y, m, d = (int(x) for x in r["retrieved"].split("-"))
    if lang == "tr":
        return f"{d} {AYLAR['tr'][m - 1]} {y} tarihinde {r['url']} adresinden erişildi"
    return f"Retrieved {AYLAR['en'][m - 1]} {d}, {y}, from {r['url']}"


# ---------------------------------------------------------------- tek kaynak
STANDALONE = {"book", "report", "thesis", "webpage", "preprint", "dataset", "software", "conference"}
BIZ = re.compile(r",?\s+(Inc\.?|Ltd\.?|LLC|A\.Ş\.|Ltd\. Şti\.)$")


def norm_doi(doi):
    doi = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", doi.strip(), flags=re.I)
    return "https://doi.org/" + doi


def ordinal(n):
    n = int(n)
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def edition(ed, L, lang):
    if not ed:
        return ""
    if str(ed).isdigit():
        return f"{ed}. baskı" if lang == "tr" else f"{ordinal(ed)} ed."
    return str(ed)


def pages(pg):
    return re.sub(r"(?<=\w)\s*[-‐‑–—]\s*(?=\w)", "–", str(pg))  # Bölüm 9.25: en dash


def build(r, lang, notes, ceviri=True, ampersand=False):
    L = T[lang]
    conj = "ve" if lang == "tr" and not ampersand else "&"
    if r.get("kontrol_edildi"):  # Claude kaydı denetledi: uyarıları bir daha gösterme
        notes = []
    rid = r.get("id", "?")
    if r.get("type") == "hazir":
        return r["ref"]
    t = r.get("type", "article")
    src_lang = r.get("lang") or detect_lang(r.get("title", ""))  # Crossref'in dil alanı dergi düzeyinde, güvenilmez
    title, lowered = sentence_case(r.get("title", ""), src_lang, r.get("keep_caps", []))
    title = re.sub(r"(?<![A-Z])\.$", "", title)  # Crossref bazen sonda nokta verir; "U.S." korunur
    if lowered and "keep_caps" not in r:
        notes.append(f"{rid}: başlık cümle düzenine çevrildi; küçülen özel ad varsa keep_caps alanına yaz")
    if ceviri and r.get("translated_title") is None and src_lang != lang and (r.get("alt_titles") or {}).get(lang):
        r["translated_title"] = sentence_case(r["alt_titles"][lang], lang, r.get("keep_caps", []))[0]
    if ceviri and r.get("translated_title") is None and src_lang != lang and r.get("title"):
        notes.append(("ceviri", rid))
    italic = t in STANDALONE
    authors = r.get("authors") or []
    editors = r.get("editors") or []

    # Başlık ögesi: başlık [çeviri] (ek bilgi) [tanım].
    par = []
    if t in ("book", "report", "dataset", "software", "thesis"):
        if r.get("translators"):
            par.append(join_names([person_plain(a, lang) for a in r["translators"]], True, conj) + ", " + L["trans"])
        if r.get("book_editors"):  # Bölüm 10.2 Örnek 23
            par.append(join_names([person_plain(a, lang) for a in r["book_editors"]], True, conj) + ", " +
                       (L["ed1"] if len(r["book_editors"]) == 1 else L["edn"]))
        ed_vol = ", ".join(x for x in [edition(r.get("edition"), L, lang),
                                       f"{L['vol']} {r['volume']}" if r.get("volume") and t == "book" else ""] if x)
        if ed_vol:
            par.append(ed_vol)
        if r.get("report_no"):
            rn = str(r["report_no"])  # harf içeriyorsa ("NCES 2020-144") önek zaten vardır
            par.append(rn if re.search(r"[^\W\d_]", rn) else f"{L['reportno']} {rn}")
        if r.get("publication_no"):
            par.append(f"{L['pubno']} {r['publication_no']}")
    tt = f"*{title}*" if italic else title
    if ceviri and r.get("translated_title"):
        tt += f" [{r['translated_title']}]"
    if par:
        tt += " (" + "; ".join(par) + ")"
    desc = r.get("description")
    if t == "thesis":
        kind = L["doctoral"] if r.get("thesis_kind", "doctoral") == "doctoral" else L["masters"]
        if r.get("published", True):
            desc = ", ".join(x for x in [kind, r.get("institution")] if x)
            if not r.get("institution"):
                notes.append(f"{rid}: tezin üniversitesi yok")
        else:
            desc = f"{L['unpub']} {lower(kind[:1], lang) + kind[1:]}"
    if desc:
        tt += f" [{desc}]"
    title_elem = end_dot(tt) if r.get("title") else (f"[{desc}]." if desc else "")
    if desc and r.get("title") is None:
        title_elem = f"[{desc}]."

    if src_lang == "tr" and any(name_caps(x.get("family", "")) and "I" in x.get("family", "")
                                and not re.search(r"[ÇĞİŞÖÜ]", x.get("family", "")) for x in authors):
        notes.append(f"{rid}: soyadı büyük harfle ve Türkçe harfsiz geldi; I harfi ı mı i mi, eserden bak")
    # Yazar ögesi (Bölüm 9.8, 9.10, 9.12)
    if authors:
        names = [person(a, lang) for a in authors]
        auth = join_names(names, all("name" in a for a in authors), conj)
        if r.get("author_role"):
            auth += f" ({r['author_role']})"
        auth = end_dot(auth)
    elif editors and t != "chapter":
        names = [person(a, lang) for a in editors]
        auth = join_names(names, False, conj) + f" ({L['ed1'] if len(editors) == 1 else L['edn']})."
    else:
        auth = title_elem  # yazar yoksa başlık yazar yerine geçer
        title_elem = ""
        notes.append(f"{rid}: yazar yok; kurum yazar olabilir mi bak (Bölüm 9.11-9.12)")

    # Kaynak ögesi
    src = ""
    group_name = authors[0].get("name") if len(authors) == 1 and "name" in authors[0] else None
    pubs = [BIZ.sub("", p) for p in (r.get("publisher") or []) if p and p != group_name]
    if t == "article":
        cont = r.get("container", "")
        if is_all_caps(cont) and len(cont.split()) >= 3:  # PLOS ONE, JAMA gibi kısa resmi adlar korunur (Bölüm 9.25)
            cont = title_case(cont, src_lang)
            notes.append(f"{rid}: dergi adı büyük harfle gelmişti, düzeltildi: {cont}")
        if not cont:
            notes.append(f"{rid}: dergi adı yok")
        elif src_lang == "tr" and detect_lang(cont) == "en":
            notes.append(f"{rid}: Türkçe makale, dergi adı İngilizce geldi ({cont}); eserdeki adı yaz (Bölüm 9.25)")
        src = f"*{cont}*" if cont else ""
        if r.get("volume"):
            src += f", *{r['volume']}*"
            if r.get("issue"):
                src += f"({r['issue']})"
        if r.get("article_number"):  # Türkçede yalnızca numara: e0209899
            src += ", " + (f"{L['article']} " if L["article"] else "") + str(r["article_number"])
        elif r.get("pages"):  # cildi olmayan gazete: *The New York Times*, C1
            src += f", {pages(r['pages'])}"
        src = end_dot(src.lstrip(", "))
        if r.get("advance_online"):
            src += " " + L["aop"]
        if not r.get("volume") and not r.get("advance_online") and date_parts(r)[0] == "y" and not r.get("month"):
            notes.append(f"{rid}: cilt/sayı yok; erken görünüm ise advance_online: true yaz")
    elif t == "chapter":
        eds = r.get("container_editors") or editors
        book = f"*{sentence_case(r.get('container', ''), src_lang, r.get('keep_caps', []))[0]}*"
        inpar = ", ".join(x for x in [edition(r.get("edition"), L, lang),
                                      f"{L['vol']} {r['volume']}" if r.get("volume") else "",
                                      (f"{L['pp'] if re.search(r'[-–]', str(r.get('pages', ''))) else L['p']} {pages(r['pages'])}"
                                       if r.get("pages") else "")] if x)
        book_part = book + (f" ({inpar})" if inpar and lang == "en" else "")
        if eds:
            e = join_names([person_plain(a, lang) for a in eds], True, conj)  # iki editör arasında virgül yok
            e += f" ({L['ed1'] if len(eds) == 1 else L['edn']})"
            src = f"In {e}, {book_part}" if lang == "en" else f"{e}, {book} içinde" + (f" ({inpar})" if inpar else "")
        else:
            notes.append(f"{rid}: kitap editörü bulunamadı; varsa container_editors alanına ekle")
            src = f"In {book_part}" if lang == "en" else f"{book} içinde" + (f" ({inpar})" if inpar else "")
        src = end_dot(src) + (" " + end_dot("; ".join(pubs)) if pubs else "")
    elif t == "thesis":
        src = end_dot(r["archive"]) if r.get("archive") else (end_dot(r.get("institution", "")) if not r.get("published", True) else "")
    elif t == "conference":
        src = end_dot(", ".join(x for x in [r.get("conference"), r.get("location")] if x))
    elif t == "webpage":
        site = r.get("container")
        src = end_dot(site) if site and site != group_name else ""
    elif t == "preprint":
        src = end_dot(r.get("container") or "; ".join(pubs))
    else:  # book, report, dataset, software
        src = end_dot("; ".join(pubs)) if pubs else ""

    link = ""
    if r.get("doi"):
        link = norm_doi(r["doi"])
    elif r.get("url") and r.get("retrieved"):
        link = retrieved(r, L, lang)
    elif r.get("url"):
        link = r["url"]
    parts = [auth, date_elem(r, L, lang), title_elem, src, link]
    ref = " ".join(p for p in parts if p)
    if r.get("original_year"):
        ref += (f" (Orijinal eser {r['original_year']} yılında yayımlandı)" if lang == "tr"
                else f" (Original work published {r['original_year']})")
    for need in (["volume", "pages"] if t == "article" and not r.get("advance_online") and not r.get("article_number") else []):
        if not r.get(need) and r.get("volume") != "":
            notes.append(f"{rid}: '{need}' eksik")
    if r.get("_source") == "web-meta":
        notes.append(f"{rid}: künye sayfanın meta etiketlerinden okundu; yazar, tarih ve başlığı sayfadan doğrula")
    if not (r.get("doi") or r.get("url")) and t in ("webpage",):
        notes.append(f"{rid}: web sayfasının bağlantısı yok")
    return ref


# ---------------------------------------------------------------- sıralama (Bölüm 9.44-9.49)
TR_ORDER = "aâbcçdefgğhıiîjklmnoöpqrsştuûüvwxyz"  # q, w, x Latin sırasındaki yerlerine


def coll(s, lang):
    s = lower(re.sub(r"[\s'’\-.,()\[\]]", "", s), "tr" if lang == "tr" else "en")
    if lang == "tr":
        s = [c if c in TR_ORDER else unicodedata.normalize("NFKD", c)[0] for c in s]  # é -> e
        return [TR_ORDER.index(c) if c in TR_ORDER else 100 + ord(c) for c in s]
    s = unicodedata.normalize("NFKD", s.replace("ı", "i"))
    return [ord(c) for c in s if not unicodedata.combining(c)]


def strip_article(s):
    return re.sub(r"^(a|an|the)\s+", "", s.strip(), flags=re.I)


def people(r):
    """Yazar ögesindeki kişiler; bölümde kitap editörleri yazar sayılmaz."""
    return r.get("authors") or ([] if r.get("type") == "chapter" else r.get("editors")) or []


def author_keys(r, lang):
    if not people(r):
        return [(coll(strip_article(r.get("title", "")), lang), [])]
    keys = []
    for a in people(r):
        if "name" in a:
            keys.append((coll(a["name"], lang), []))
        else:
            keys.append((coll(fix_caps_name(a.get("family", ""), lang), lang),
                         coll(initials(a.get("given", ""), lang), lang)))
    return keys


def date_key(r):
    kind, y, mo, d = date_parts(r)
    if kind == "nd":
        return (0,)
    if kind == "press":
        return (2,)
    yn = re.search(r"\d+", y)  # "ca. 350 B.C.E." gibi yıllar
    return (1, int(yn.group()) if yn else 0, 1 if mo else 0, int(mo or 0), int(d or 0))


def same_authors(a, b):
    # "Stewart M." ile "S. M." aynı kişidir: ham veri değil biçimlenmiş ad karşılaştırılır
    pa, pb = people(a), people(b)
    if not pa or not pb:  # yazarsız eserler başlıkla ayrılır, a/b almaz
        return False
    return [person(x, "en") for x in pa] == [person(x, "en") for x in pb]


def order(recs, lang):
    for r in recs:
        r.pop("_letter", None)
    recs.sort(key=lambda r: (author_keys(r, lang), date_key(r), coll(strip_article(r.get("title", "")), lang)))
    # Bölüm 9.47: aynı yazar(lar) + aynı yıl -> a, b, c
    i = 0
    while i < len(recs):
        j = i
        while j + 1 < len(recs) and same_authors(recs[i], recs[j + 1]) and \
                date_key(recs[i])[:2] == date_key(recs[j + 1])[:2]:
            j += 1
        if j > i:
            for k in range(i, j + 1):
                recs[k]["_letter"] = "abcdefghijklmnopqrstuvwxyz"[k - i]
        i = j + 1
    return recs


# ---------------------------------------------------------------- metin içi atıf (Bölüm 8.10-8.21)
def fam(a, lang):
    return a["name"] if "name" in a else fix_caps_name(a.get("family", ""), lang)


def citations(recs, lang, ampersand=False):
    L = T[lang]
    out = {}
    firsts = {}
    for r in recs:
        ppl = people(r)
        if ppl and "name" not in ppl[0]:
            firsts.setdefault(fam(ppl[0], lang), set()).add(initials(ppl[0].get("given", ""), lang))
    # Bölüm 8.18: üç ve daha çok yazarlı, aynı kısa biçime düşen kaynaklar
    def lead(a):  # Bölüm 8.20: aynı soyadlı farklı ilk yazarlar baş harfle ayrılır
        n = fam(a, lang)
        return initials(a.get("given", ""), lang) + " " + n if "name" not in a and len(firsts.get(n, ())) > 1 else n
    groups = {}
    for r in recs:
        ppl = people(r)
        if len(ppl) >= 3:
            groups.setdefault((lead(ppl[0]), year_label(r, L)), []).append(r)
    expand = {}
    for g in groups.values():
        lists = {json.dumps([fam(a, lang) for a in people(x)], ensure_ascii=False) for x in g}
        if len(lists) < 2:
            continue
        for r in g:
            mine = [fam(a, lang) for a in people(r)]
            others = [[fam(a, lang) for a in people(x)] for x in g if x is not r]
            k = 1
            while any(o[:k] == mine[:k] for o in others) and k < len(mine):
                k += 1
            expand[id(r)] = len(mine) if k >= len(mine) - 1 else k
    for r in recs:
        ppl = people(r)
        yr = year_label(r, L)
        if r.get("original_year"):
            yr = f"{r['original_year']}/{yr}"
        if not ppl:
            t = title_case(re.split(r":\s", r.get("title", ""))[0], r.get("lang") or detect_lang(r.get("title", "")))
            italic = r.get("type") in STANDALONE
            np_ = f"*{t}*" if italic else f"“{t}”"
            # Türkçede virgül tırnağın dışında, İngilizcede içinde
            pp_ = f"({np_}, {yr})" if italic else (f"(“{t}”, {yr})" if lang == "tr" else f"(“{t},” {yr})")
            out[r["id"]] = (pp_, f"{np_} ({yr})")
            continue
        names = [fam(a, lang) for a in ppl]
        a0 = ppl[0]
        names[0] = lead(a0)
        k = expand.get(id(r))
        if len(names) <= 2 or k == len(names):
            par = join_names(names, True, "ve" if lang == "tr" and not ampersand else "&")
            nar = join_names(names, True, "ve") if lang == "tr" else \
                names[0] if len(names) == 1 else ", ".join(names[:-1]) + (", and " if len(names) > 2 else " and ") + names[-1]
        else:
            head = ", ".join(names[:k or 1])
            par = nar = head + ("," if k and k > 1 else "") + f" {L['etal']}"
        abbr = r.get("abbr")
        if abbr:
            first = (f"({par} [{abbr}], {yr})", f"{nar} ({abbr}, {yr})")
            out[r["id"]] = first + ((f"({abbr}, {yr})", f"{abbr} ({yr})"),)
        else:
            out[r["id"]] = (f"({par}, {yr})", f"{nar} ({yr})")
    return out


# ---------------------------------------------------------------- çıktı
def normalize_names(r):
    """Büyük harfli adları kaynağın diline göre bir kez düzelt; sonraki adımlar çıktı dilinden etkilenmez."""
    src = r.get("lang") or detect_lang(r.get("title", ""))
    for key in ("authors", "editors", "container_editors", "translators", "book_editors"):
        for a in r.get(key) or []:
            for f in ("family", "given"):
                if a.get(f):
                    a[f] = fix_caps_name(a[f], src)


def plain(s):
    return re.sub(r"\s+", " ", (s or "").replace("*", "")).strip()


def render(recs, lang, html_path=None, ceviri=True, ampersand=False, sadece_hatali=False):
    notes, refs, shown = [], [], []
    for i, r in enumerate(recs):
        r.setdefault("id", f"k{i + 1}")
        normalize_names(r)
    order(recs, lang)  # harfler (2020a/b) tüm liste üzerinden verilir; süzme yalnızca yazdırırken
    for r in recs:
        n0 = len(notes)
        ref = build(r, lang, notes, ceviri, ampersand)
        # Gösterilecek: kullanıcının elindeki metinden (son çıktı ya da yapıştırdığı satır) farklıysa ya da uyarısı varsa
        before = r.get("_son") if r.get("_son") is not None else r.get("_input")
        if not sadece_hatali or len(notes) > n0 or plain(ref) != plain(before):
            shown.append(r["id"])
        r["_son"] = ref
        refs.append(ref)
    if sadece_hatali:
        notes = [n for n in notes if (n[1] if isinstance(n, tuple) else n.split(":")[0]) in shown]
    cev = [n[1] for n in notes if isinstance(n, tuple)]
    notes = [n for n in notes if not isinstance(n, tuple)]
    if cev:
        notes.insert(0, "Başlık çevirisi gerekenler (Bölüm 9.38; translated_title alanına yaz): " + ", ".join(cev))
    cites = citations(recs, lang, ampersand)
    if sadece_hatali:
        lines = [f"Düzeltilecek ya da yeni kaynaklar: {len(shown)}/{len(recs)}", ""]
        if not shown:
            lines.append("Hatalı kaynak yok.")
    else:
        lines = [f"**{T[lang]['refs']}**", ""]
    lines += [x + "\n" for r, x in zip(recs, refs) if r["id"] in shown]
    if shown:
        lines += ["", "| Kaynak | Ayraç içi | Anlatı içi |", "|---|---|---|"]
    for r in recs:
        if r["id"] not in shown:
            continue
        c = cites[r["id"]]
        lines.append(f"| {r['id']} | {c[0]} | {c[1]} |")
        if len(c) > 2:
            lines.append(f"| {r['id']} (sonraki) | {c[2][0]} | {c[2][1]} |")
    if notes:
        lines += ["", "Kontrol edilecekler:"] + [f"- {n}" for n in notes]
    if html_path:
        body = "".join("<p>" + re.sub(r"\*(.+?)\*", r"<i>\1</i>", html.escape(x, quote=False)) + "</p>" for x in refs)
        with open(html_path, "w", encoding="utf-8") as f:
            f.write("<!DOCTYPE html><meta charset='utf-8'><style>body{font:12pt 'Times New Roman';line-height:2}"
                    "p{margin:0 0 0 .5in;text-indent:-.5in}h1{font-size:12pt;text-align:center}</style>"
                    f"<h1>{T[lang]['refs']}</h1>{body}")
    return "\n".join(lines)


# ---------------------------------------------------------------- toplama: Crossref, PDF, bağlantı
DOI_RE = re.compile(r"10\.\d{4,9}/[^\s\"<>]+", re.I)
UA = {"User-Agent": "apa7-kaynakca-skill/1.0"}


def get(url, as_json=True):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as resp:  # 20 sn: Crossref yavaş olabilir, takılı kalmasın
        data = resp.read()
    return json.loads(data) if as_json else data.decode("utf-8", "replace")


def clean(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


CR_TYPES = {"journal-article": "article", "book": "book", "monograph": "book", "edited-book": "book",
            "reference-book": "book", "book-chapter": "chapter", "book-section": "chapter",
            "reference-entry": "chapter", "proceedings-article": "chapter", "report": "report",
            "dissertation": "thesis", "posted-content": "preprint", "dataset": "dataset"}


def from_crossref(m):
    def ppl(lst):
        res = []
        for a in lst or []:
            if a.get("family"):
                res.append({k: a[k] for k in ("family", "given", "suffix") if a.get(k)})
            elif a.get("name"):
                res.append({"name": a["name"]})
        return res
    t = CR_TYPES.get(m.get("type"), "article")
    titles = [clean(x) for x in (m.get("title") or [""])]
    lang0 = (m.get("language") or "")[:2] or None
    title = next((x for x in titles if lang0 and detect_lang(x) == lang0), titles[0])
    alt = {detect_lang(x): x for x in titles if x != title}  # iki dilli başlık: çeviri başlığı hazır gelir
    sub = clean((m.get("subtitle") or [""])[0])
    if sub and sub.lower() not in title.lower():
        title = f"{title} {sub}" if title.endswith(("?", "!")) else f"{title}: {sub}"
    pp = m.get("published-print") or m.get("journal-issue", {}).get("published-print")
    online_only = not pp and m.get("published-online")
    dp = (pp or m.get("issued") or {}).get("date-parts", [[None]])[0]
    r = {"type": t, "authors": ppl(m.get("author")), "editors": ppl(m.get("editor")),
         "year": str(dp[0]) if dp and dp[0] else None, "title": title,
         "container": next((clean(x) for x in (m.get("container-title") or []) if detect_lang(clean(x)) == detect_lang(title)),
                           clean((m.get("container-title") or [""])[0])),
         "volume": m.get("volume"), "issue": m.get("issue"), "pages": m.get("page"),
         "article_number": m.get("article-number"), "publisher": [m["publisher"]] if m.get("publisher") else [],
         "doi": m.get("DOI"), "edition": m.get("edition-number"), "_lang": lang0, "alt_titles": alt,
         "_source": "crossref"}
    if t == "article" and online_only and not m.get("volume"):
        r["advance_online"] = True
    pg = r.get("pages") or ""
    if t == "article" and not r.get("article_number") and pg and not re.search(r"[-–]", pg) and \
            (re.match(r"^[A-Za-z]", pg) or len(pg) >= 5):  # Crossref makale numarasını sayfa alanına koyabiliyor
        r["article_number"] = r.pop("pages")
    if t == "chapter":
        r["container_editors"] = r.pop("editors")
        ed = re.search(r"\s*\((\d+)(?:st|nd|rd|th)\.? ed\.?\)\.?$", r.get("container", ""))
        if ed:
            r["container"] = r["container"][:ed.start()]
            r["edition"] = r.get("edition") or ed.group(1)
    if t == "article":
        r.pop("publisher")
    if t == "preprint":
        r["container"] = m.get("institution", [{}])[0].get("name") or m.get("publisher")
    return {k: v for k, v in r.items() if v not in (None, "", [])}


CSL_TYPES = {"article-journal": "journal-article", "book": "book", "chapter": "book-chapter",
             "paper-conference": "proceedings-article", "report": "report", "thesis": "dissertation",
             "dataset": "dataset", "article": "posted-content"}


def crossref_doi(doi):
    doi = re.sub(r"[.,;)\]]+$", "", doi)
    try:
        return from_crossref(get("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/"))["message"])
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
    # Crossref'te yoksa (DataCite, mEDRA vb.) doi.org'dan CSL-JSON iste
    req = urllib.request.Request("https://doi.org/" + doi, headers={**UA, "Accept": "application/vnd.citationstyles.csl+json"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        c = json.loads(resp.read())
    c["type"] = CSL_TYPES.get(c.get("type"), "journal-article" if c.get("container-title") else "report")
    for k in ("title", "container-title"):
        if isinstance(c.get(k), str):
            c[k] = [c[k]]
    c["page"] = c.get("page")
    r = from_crossref(c)
    r["_source"] = "doi.org"
    return r


def fold(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s.replace("ı", "i").replace("İ", "I").lower())
                   if not unicodedata.combining(c))


def words(s):
    return set(re.findall(r"\w{4,}", lower(s, "tr")))


def match_score(title, text):
    """Başlığın anlamlı sözcüklerinin metinde geçme oranı; ana başlık (iki nokta öncesi) da denenir."""
    best = 0
    for t in (title, re.split(r"[:?]", title)[0]):
        w = words(t)
        if len(w) >= 3:
            best = max(best, len(w & words(text)) / len(w))
    return best


def crossref_search(line):
    q = urllib.parse.urlencode({"query.bibliographic": line[:400], "rows": 3})
    items = get("https://api.crossref.org/works?" + q)["message"]["items"]
    yr = re.search(r"\b(1[89]\d\d|20\d\d)\b", line)
    for m in items:
        r = from_crossref(m)
        a0 = (r.get("authors") or r.get("editors") or [{}])[0]
        surname = fold(a0.get("family") or a0.get("name") or "")
        # 0.8: başlığın en az beşte dördü satırda geçmeli; soyadı ve yıl da tutmalı, yoksa yanlış makale gelebilir
        if match_score(r.get("title", ""), line) >= 0.8 and (not yr or r.get("year") == yr.group(1)) \
                and surname and surname in fold(line):
            return r
    return None


def pdf_text(path, pages=2):  # DOI makalenin ilk iki sayfasında yer alır
    try:
        import pypdf
        rd = pypdf.PdfReader(path)
        return "\n".join((rd.pages[i].extract_text() or "") for i in range(min(pages, len(rd.pages))))
    except Exception:
        pass
    try:
        try:
            import pymupdf as fitz
        except ImportError:
            import fitz
        doc = fitz.open(path)
        return "\n".join(doc[i].get_text() for i in range(min(pages, doc.page_count)))
    except Exception:
        pass
    try:
        return subprocess.run(["pdftotext", "-l", str(pages), "-enc", "UTF-8", path, "-"],
                              capture_output=True, text=True, encoding="utf-8").stdout
    except Exception:
        return ""


ORG_RE = re.compile(r"derne|bakanl|üniversite|universit|enstit|institut|associat|society|organi[sz]ation|ministry|"
                    r"council|foundation|vakf|kurum|başkanl|cent(er|re)|agency|department|news|staff|editor", re.I)


def meta_people(s):
    """Meta yazar alanı: kurum adı, 'Ad Soyad, Ad Soyad' listesi ya da 'Soyad, Ad'."""
    if ORG_RE.search(s):
        return [{"name": s.strip()}]
    out = []
    for chunk in re.split(r";|\s+(?:and|ve|&)\s+", s):
        bits = [b.strip() for b in chunk.split(",") if b.strip()]
        if len(bits) == 2 and " " not in bits[0]:  # "Yılmaz, Ali Rıza"
            out.append({"family": bits[0], "given": bits[1]})
            continue
        for b in bits:
            w = b.rsplit(" ", 1)
            out.append({"family": w[-1], "given": w[0] if len(w) > 1 else ""})
    return out


def from_url(url):
    m = DOI_RE.search(urllib.parse.unquote(url))
    if m:
        return crossref_doi(m.group())
    page = get(url, as_json=False)

    def meta(name):
        x = re.search(r'<meta[^>]+(?:name|property)=["\']%s["\'][^>]+content=["\']([^"\']+)' % re.escape(name), page, re.I)
        return html.unescape(x.group(1)).strip() if x else None
    if meta("citation_doi") or meta("dc.identifier"):
        d = DOI_RE.search(meta("citation_doi") or meta("dc.identifier") or "")
        if d:
            return crossref_doi(d.group())
    date = meta("citation_publication_date") or meta("article:published_time") or ""
    dm = re.match(r"(\d{4})[-/](\d{1,2})[-/](\d{1,2})", date)
    auth = meta("citation_author") or meta("author")
    r = {"type": "webpage", "title": meta("citation_title") or meta("og:title") or clean(
        (re.search(r"<title>(.*?)</title>", page, re.S | re.I) or [None, ""])[1]),
        "container": meta("og:site_name"), "url": url, "_source": "web-meta"}
    if r["container"] and r["title"]:  # "Başlık - Site Adı" sonekini at
        r["title"] = re.sub(r"\s*[-|–]\s*%s\s*$" % re.escape(r["container"]), "", r["title"])
    if dm:
        r.update(year=dm.group(1), month=int(dm.group(2)), day=int(dm.group(3)))
    if auth:
        r["authors"] = meta_people(auth)
    return {k: v for k, v in r.items() if v}


def collect(inputs):
    found, todo = [], []
    items = []
    for x in inputs:
        if x.lower().endswith(".txt") and os.path.isfile(x):
            with open(x, encoding="utf-8") as f:
                items += [ln.strip() for ln in f if ln.strip()]
        else:
            items.append(x)
    for x in items:
        try:
            if os.path.isfile(x) and x.lower().endswith(".pdf"):
                text = pdf_text(x)
                rec = None
                for d in dict.fromkeys(m.group() for m in DOI_RE.finditer(text)):
                    try:
                        cand = crossref_doi(d)
                    except Exception:
                        continue
                    # 0.7: PDF metninde satır bölünmeleri olur; başlığın büyük kısmı geçiyorsa PDF'in kendi DOI'sidir
                    if match_score(cand.get("title", ""), text) >= 0.7:
                        rec = cand
                        break
                if rec:
                    rec["_input"] = os.path.basename(x)
                    found.append(rec)
                else:
                    todo.append({"input": os.path.basename(x), "neden": "PDF'te doğrulanan DOI yok",
                                 "ilk_sayfa": re.sub(r"\s+", " ", text)[:1200]})  # 1200 karakter künyeye yeter, token az
            elif re.match(r"https?://", x) and not DOI_RE.search(urllib.parse.unquote(x)) or x.startswith("www."):
                rec = from_url(x if x.startswith("http") else "https://" + x)
                rec["_input"] = x
                found.append(rec)
            elif DOI_RE.search(x) and len(x) < 120 and not re.search(r"\(\d{4}\)", x):
                rec = crossref_doi(DOI_RE.search(x).group())
                rec["_input"] = x
                found.append(rec)
            else:
                d = DOI_RE.search(x)
                rec = crossref_doi(d.group()) if d else crossref_search(x)
                if rec:
                    rec["_input"] = x
                    found.append(rec)
                else:
                    todo.append({"input": x, "neden": "Crossref'te güvenilir eşleşme yok"})
        except Exception as e:
            todo.append({"input": x[:200], "neden": f"hata: {e}"})
    for i, r in enumerate(found):
        r["id"] = f"k{i + 1}"
    return {"kayitlar": found, "elle_tamamlanacak": todo}


def merge(path, res):
    with open(path, encoding="utf-8") as f:
        old = json.load(f)
    recs = old["kayitlar"] if isinstance(old, dict) else old
    by_doi = {r["doi"].lower(): r for r in recs if r.get("doi")}
    n = max([int(re.sub(r"\D", "", r.get("id", "")) or 0) for r in recs] + [0])
    added = updated = 0
    for r in res["kayitlar"]:
        same = by_doi.get((r.get("doi") or "").lower())
        if same:  # kullanıcının güncel satırıyla karşılaştırılsın
            same["_input"] = r.get("_input")
            same.pop("_son", None)
            updated += 1
        else:
            n += 1
            r["id"] = f"k{n}"
            recs.append(r)
            added += 1
    return ({"kayitlar": recs, "elle_tamamlanacak": res["elle_tamamlanacak"]},
            f"{added} yeni kayıt eklendi, {updated} kayıt zaten vardı -> {path}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("topla")
    a.add_argument("girdi", nargs="+")
    a.add_argument("-o", "--out", default="kayitlar.json")
    b = sub.add_parser("yaz")
    b.add_argument("dosya")
    b.add_argument("--dil", choices=["tr", "en"], default="tr")
    b.add_argument("--html")
    b.add_argument("--ampersand", action="store_true", help="Türkçede atıfta ve kaynakçada 've' yerine '&'")
    b.add_argument("--onyayin", action="store_true", help="Türkçede 'Erken görünüm.' yerine 'Çevrim içi ön yayın.'")
    b.add_argument("--sadece-hatali", action="store_true", help="yalnızca değişen, yeni ya da uyarılı kaynakları yaz")
    b.add_argument("--ceviri", action="store_true", help="başka dildeki başlıklara [çeviri] ekle (APA 9.38); varsayılan: ekleme")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if args.cmd == "topla":
        res = collect(args.girdi)
        msg = f"{len(res['kayitlar'])} kayıt bulundu -> {args.out}"
        if os.path.isfile(args.out):  # önceki düzeltmeler kaybolmasın: yeni kayıtlar eklenir
            res, msg = merge(args.out, res)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
        print(msg)
        for t in res["elle_tamamlanacak"]:
            print("ELLE:", json.dumps(t, ensure_ascii=False))
    else:
        with open(args.dosya, encoding="utf-8") as f:
            data = json.load(f)
        recs = data["kayitlar"] if isinstance(data, dict) else data
        if args.onyayin:
            T["tr"]["aop"] = "Çevrim içi ön yayın."
        print(render(recs, args.dil, args.html, args.ceviri, args.ampersand, args.sadece_hatali))
        with open(args.dosya, "w", encoding="utf-8") as f:  # _son: bir sonraki denetim bununla karşılaştırır
            json.dump(data, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
