#!/usr/bin/env python3
"""Oluşturulan gözetmenlik Excel'ini ilk listeyle karşılaştırır.

  python kontrol.py LISTE.xlsx SONUC.xlsx --ad "Ad" [--ad "Başka yazım"]

gozetmenlik.py ile bilerek ortak kod kullanmaz: oradaki bir hata burada yinelenmesin.
Adı listenin bütün sayfalarında ve bütün hücrelerinde arar. Sonuç dosyasına her görevin
listedeki satır numaralarını gösteren bir "Kontrol" sayfası ekler.
Çıkış kodu: 0 tamam, 1 hata var, 2 kullanıcıya sorulacak bir şey var.
"""
import argparse
import datetime as dt
import difflib
import json
import re
import sys
import unicodedata
from collections import Counter
from types import SimpleNamespace

try:
    from openpyxl import load_workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
except ImportError:
    sys.exit("openpyxl bulunamadı. Kurmak için: python -m pip install openpyxl")

GUN = ("Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar")
GUN_SADE = ("pazartesi", "sali", "carsamba", "persembe", "cuma", "cumartesi", "pazar")
AY = ("ocak", "subat", "mart", "nisan", "mayis", "haziran", "temmuz", "agustos",
      "eylul", "ekim", "kasim", "aralik")
UNVAN = {"ars", "aras", "arastirma", "ogr", "ogretim", "gor", "gorevlisi", "uyesi", "uzm", "uzman",
         "prof", "doc", "docent", "dr", "yrd"}
TARIH = re.compile(r"(?<!\d)(\d{1,2})([./-])(\d{1,2})\2(\d{4}|\d{2})(?!\d)")


PARANTEZ = re.compile(r"\([^()]*\)")
NOT_SOR = {"yedek", "iptal", "ertelendi", "degisti", "degisecek", "yerine"}


def kelimeler(v):
    """Hücredeki kelimeler; büyük/küçük ve Türkçe harf farkı yok sayılır."""
    if v is None:
        return ()
    if isinstance(v, float) and v == int(v):
        v = int(v)
    m = unicodedata.normalize("NFKD", str(v).replace("ı", "i").replace("İ", "I"))
    m = "".join(h for h in m if not unicodedata.combining(h)).casefold()
    return tuple(re.findall(r"[a-z0-9]+", m))


def adlar_ayri(v):
    """Hücredeki her ad, unvanı ve parantez içi notu atılmış kelimeler olarak."""
    sonuc = []
    for parca in re.split(r"[-–—,;/+&\n\r]|\b[vV][eE]\b", PARANTEZ.sub(" ", str(v or ""))):
        k = list(kelimeler(parca))
        while len(k) > 1 and (k[0] in UNVAN and not (k[0] == "aras" and k[1] != "gor") or k[0].isdigit()):
            k.pop(0)
        if k:
            sonuc.append(tuple(k))
    return sonuc


def tarihler(v):
    """Hücredeki tarihler: (yıl ya da None, ay, gün)."""
    if isinstance(v, (dt.datetime, dt.date)):
        return {(v.year, v.month, v.day)}
    if isinstance(v, (int, float)) and 40000 < v < 60000:
        t = dt.date(1899, 12, 30) + dt.timedelta(int(v))
        return {(t.year, t.month, t.day)}
    if not isinstance(v, str):
        return set()
    bulunan = {(int(y) + 2000 * (len(y) == 2), int(a), int(g)) for g, _, a, y in TARIH.findall(v)}
    bulunan |= {tuple(map(int, t)) for t in re.findall(r"(\d{4})-(\d{1,2})-(\d{1,2})", v)}
    if not bulunan:  # "08;06;2026" gibi ayracı yanlış yazılmış tarih
        bulunan = {(int(y), int(a), int(g)) for g, a, y in
                   re.findall(r"(?<!\d)(\d{1,2})[^\w()]+(\d{1,2})[^\w()]+(20\d\d)(?!\d)", v)}
    k = kelimeler(v)
    for i, s in enumerate(k[1:], 1):
        if s in AY and k[i - 1].isdigit():
            yil = int(k[i + 1]) if i + 1 < len(k) and re.fullmatch(r"20\d\d", k[i + 1]) else None
            bulunan.add((yil, AY.index(s) + 1, int(k[i - 1])))
    if not bulunan:
        bulunan = {(None, int(a), int(g)) for g, a in re.findall(r"^\s*(\d{1,2})[./](\d{1,2})(?!\d)", v)
                   if 1 <= int(a) <= 12 and 1 <= int(g) <= 31}
    return bulunan


def saatler(v):
    """Hücredeki saatler, gece yarısından itibaren dakika olarak."""
    if isinstance(v, dt.datetime) and not (v.hour or v.minute):
        return set()  # yalnızca tarih
    if isinstance(v, (dt.datetime, dt.time)):
        return {round((v.hour * 3600 + v.minute * 60 + v.second) / 60)}
    if isinstance(v, dt.timedelta):
        return {round(v.total_seconds() / 60)}
    if isinstance(v, (int, float)):
        if 0 < v < 1:
            return {round(v * 1440)}
        saat, dakika = divmod(round(v * 100), 100)
        return {saat * 60 + dakika} if 1 <= saat < 24 and dakika < 60 else set()
    if not isinstance(v, str):
        return set()
    return {int(s) * 60 + int(d) for s, d in
            re.findall(r"(?<!\d)([01]?\d|2[0-3])[.:]([0-5]\d)(?!\d)", TARIH.sub(" ", v))}


def satir_tarihleri(hucreler):
    """Satırdaki farklı tarihler; yılı yazan bir tarih varsa yılsızlar sayılmaz."""
    metin = {t for v in hucreler.values() if not isinstance(v, (int, float)) for t in tarihler(v)}
    hepsi = metin or {t for v in hucreler.values() for t in tarihler(v)}
    return {t for t in hepsi if t[0]} or hepsi


def satir_saatleri(hucreler):
    """Saat yazan hücrelerin saat kümeleri. Şube no, kredi gibi sayılar, satırda açıkça
    yazılmış bir saat varken saat sayılmaz."""
    duzey = [[], [], []]
    for v in hucreler.values():
        if s := saatler(v):
            sayi = isinstance(v, (int, float)) and v >= 1
            duzey[(2 if v == int(v) else 1) if sayi else 0].append(frozenset(s))
    return set(next((d for d in duzey if d), []))


def birlesimler(alan):
    """Alandaki ardışık satırların bütün birleşimleri: (ilk, son, kelimeler)."""
    p = str(alan or "").split("\n")
    return [(i, j, kelimeler(" ".join(p[i:j + 1]))) for i in range(len(p)) for j in range(i, len(p))]


def icerir(hucre, ad):
    return any(hucre[i:i + len(ad)] == ad for i in range(len(hucre) - len(ad) + 1))


def baslik_altindakiler(hucreler, baslik, kok, coz):
    """Başlığında bu kelime geçen sütunlar; orada okunabilir değer yoksa bütün hücreler.
    Excel "12/12" gibi kontenjanları tarihe çevirebildiği için gerekir."""
    secilen = {c: v for c, v in hucreler.items()
               if any(k.startswith(kok) for k in kelimeler(baslik.get(c)))}
    return secilen if any(map(coz, secilen.values())) else hucreler


def listeyi_oku(yol):
    """Her satır: sayfa, no, h {sütun: değer}, baslik {sütun: üstündeki en yakın başlık},
    cizili, notlar. Gizli sayfa ve satırlar dahildir. İkinci değer: boş görünen formül sayısı."""
    satirlar, bos_formul = [], 0
    degerler = load_workbook(yol, data_only=True)
    for asil in load_workbook(yol).worksheets:
        ws, tablo, cizili, notlar = degerler[asil.title], {}, set(), {}
        bos_formul += sum(h.data_type == "f" and ws[h.coordinate].value is None
                          for r in asil.iter_rows() for h in r)
        for satir in ws.iter_rows():
            for h in satir:
                if h.value is not None:
                    tablo.setdefault(h.row, {})[h.column] = h.value
                    if h.font and h.font.strike:
                        cizili.add(h.row)
                if h.comment:
                    notlar.setdefault(h.row, []).append(" ".join(h.comment.text.split())[:150])
        for b in ws.merged_cells.ranges:
            ust = tablo.get(b.min_row, {}).get(b.min_col)
            for r in range(b.min_row + 1, b.max_row + 1):
                if ust is not None:
                    tablo.setdefault(r, {})[b.min_col] = ust
        baslik = {}
        for no in sorted(tablo):
            h = tablo[no]
            yazilar = [kelimeler(v) for v in h.values() if isinstance(v, str)]
            if len(yazilar) > 2 and any("gozetmen" in p for k in yazilar for p in k) \
                    and any(p.startswith("tarih") for k in yazilar for p in k) \
                    and not any(tarihler(v) or saatler(v) for v in h.values()):
                yeni = {c: " ".join(str(v).split()) for c, v in h.items()}
                # Bölüm aralarında yalnızca son sütunlarda yinelenen başlık yeni bir tablo değildir
                if any(yeni[c] != baslik.get(c) for c in yeni
                       if any("gozetmen" in p or p.startswith("tarih") for p in kelimeler(yeni[c]))):
                    baslik = yeni
                continue
            satirlar.append(SimpleNamespace(
                sayfa=ws.title, no=no, yer=f"{ws.title}!{no}", h=h, baslik=baslik,
                cizili=no in cizili, notlar=notlar.get(no, []),
                tarihler=satir_tarihleri(baslik_altindakiler(h, baslik, "tarih", tarihler)),
                saatler=satir_saatleri(baslik_altindakiler(h, baslik, "saat", saatler))))
    return satirlar, bos_formul


def gozetmen_hucresi(v, g):
    return set(kelimeler(v)) - {"ve"} <= set(kelimeler(g.get("Gözetmenler")))


def ayni_an(g, x):
    """Görevin tarihi ve saati listedeki satırda da var mı: (tarih, saat)."""
    t, s = g.get("Tarih"), saatler(g.get("Saat"))
    hucre = [kelimeler(v) for v in x.h.values()]
    metin = lambda v: not kelimeler(v) or kelimeler(v) in hucre
    return (bool({(t.year, t.month, t.day), (None, t.month, t.day)} & x.tarihler)
            if isinstance(t, dt.datetime) else metin(t),
            s in x.saatler if s else metin(g.get("Saat")))


def uyusmazlik(g, x, ad_sutunlari):
    """Sonuçtaki görev ile listedeki satırın uyuşmayan alanları."""
    hucreler = x.h
    kelime = [kelimeler(v) for v in hucreler.values()]
    fark = [ad for ad, uydu in zip(("tarih", "saat"), ayni_an(g, x)) if not uydu]
    derslik = lambda k: re.sub(r"([a-z]) (\d)", r"\1\2", " ".join(k))  # "AMFİ 1" ile "AMFİ1" aynı yer
    if kelimeler(g.get("Derslik")) and derslik(kelimeler(g["Derslik"])) not in map(derslik, kelime):
        fark.append("derslik")
    for alan, basliklar in (("Ders", {"ders", "dersin"}), ("Öğretim Elemanı", {"ogretim", "hoca", "hocasi"})):
        sutunlar = [c for c, b in x.baslik.items() if basliklar & set(kelimeler(b))]
        if sutunlar and not any(kelimeler(hucreler.get(c)) for c in sutunlar):
            continue  # listenin bu satırında yazılmamış, bilgi görevin başka satırından geliyor
        # Listedeki tek hücre de birden çok satır olabilir, o yüzden birleşimler denenir.
        if kelimeler(g.get(alan)) and not any(k and k in kelime for *_, k in birlesimler(g.get(alan))):
            fark.append(alan.lower())
    # Kişi aynı satırda dersin hocası da olabilir; adın geçtiği hücrelerden biri uymalı.
    sonucta = set(kelimeler(g.get("Gözetmenler")))
    if not any(gozetmen_hucresi(hucreler[c], g) for c in ad_sutunlari) \
            or not sonucta <= {k for h in kelime for k in h}:
        fark.append("gözetmenler")
    return fark


def ozet(h):
    return " | ".join(" ".join((f"{v:%d.%m.%Y}" if isinstance(v, dt.datetime) else str(v)).split())
                      for _, v in sorted(h.items()) if str(v).strip())


def kontrol(a):
    adlar = [k for x in a.ad for k in adlar_ayri(x)]
    if not adlar:
        sys.exit("--ad boş olamaz.")
    wb = load_workbook(a.sonuc)
    ws = wb.worksheets[0]
    basliklar = [h.value for h in ws[1]]
    if not {"Tarih", "Gözetmenler"} <= set(basliklar):
        sys.exit("Sonuç dosyası gozetmenlik.py ile oluşturulmuş görünmüyor.")
    gorevler = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        g = {}
        for b, v in zip(basliklar, r):
            g.setdefault(b, v)
        gorevler.append(g)

    kaynak = [[] for _ in gorevler]  # görev başına listedeki satırlar
    hatalar, sorulacak, bilgi = [], [], []
    satirlar, bos_formul = listeyi_oku(a.liste)
    gozetmen_basligi = lambda x, c: any("gozetmen" in k for k in kelimeler(x.baslik.get(c)))
    if a.sayfa:
        if a.sayfa not in {x.sayfa for x in satirlar}:
            sys.exit(f"Sayfa yok ya da boş: {a.sayfa}")
        farkli = {}  # diğer sayfalarda kişiye yazılmış, ama sonuçta tarihi ve saati bulunmayan satırlar
        for x in satirlar:
            if x.sayfa != a.sayfa and x.tarihler and not any(all(ayni_an(g, x)) for g in gorevler) and any(
                    ad in adlar_ayri(v) for c, v in x.h.items() for ad in adlar
                    if gozetmen_basligi(x, c) or not x.baslik):
                farkli.setdefault(x.sayfa, []).append(x)
        for sayfa, liste in farkli.items():
            sorulacak.append(
                f"{sayfa} sayfasında adınızın geçtiği {len(liste)} satırın tarih ve saati {a.sayfa} sayfasındaki "
                "görevlerinizde yok. Eski bir kopya ya da eksik görev olabilir: "
                + "; ".join(f"{x.yer}: {ozet(x.h)}" for x in liste[:5]) + (" ..." if len(liste) > 5 else ""))
        satirlar = [x for x in satirlar if x.sayfa == a.sayfa]
    if bos_formul:
        sorulacak.append(f"Listede değeri okunamayan {bos_formul} formül hücresi var. "
                         "Dosyayı Excel'de açıp kaydedin, sonra yeniden deneyin.")

    sutun = lambda x, c: (x.sayfa, c, x.baslik.get(c, ""))
    adaylar, bagsiz, gorev_sutunlari = {}, [], set()
    for x in satirlar:
        yer = [c for c, v in x.h.items() if any(icerir(kelimeler(v), ad) for ad in adlar)]
        if not yer:
            continue
        adaylar[x.yer] = x
        uyan = [i for i, g in enumerate(gorevler) if not uyusmazlik(g, x, yer)]
        if uyan:
            gorev_sutunlari |= {sutun(x, c) for c in yer if any(
                gozetmen_hucresi(x.h[c], gorevler[i]) for i in uyan)}
            for i in uyan:
                kaynak[i].append(x)
        else:
            bagsiz.append((x, yer))

    diger, farkli_yazim = Counter(), {}
    for x, yer in bagsiz:
        gorevde = [c for c in yer if not gorev_sutunlari or sutun(x, c) in gorev_sutunlari
                   or gozetmen_basligi(x, c)]
        if gorevde and not any(k in adlar for c in gorevde for k in adlar_ayri(x.h[c])):
            for c in gorevde:  # parantez içindeki ad ya da aynı adı taşıyan başka biri
                farkli_yazim.setdefault(str(x.h[c]).strip(), []).append(x.yer)
        elif gorevde:
            en_yakin = min((uyusmazlik(g, x, yer) for g in gorevler), key=len, default=[])
            hatalar.append(f"EKSİK ya da YANLIŞ: listede {x.yer} sonuçta karşılık bulmadı "
                           f"(en yakın görevde farklı olan: {', '.join(en_yakin)}): {ozet(x.h)}")
        else:
            for c in yer:
                diger[sutun(x, c)] += 1
    for (sayfa, c, baslik), n in diger.items():
        k = set(kelimeler(baslik))
        hoca = {"ogretim", "hoca", "hocasi"} & k and not {"gorevli", "sinav", "yedek"} & k
        (bilgi if hoca else sorulacak).append(
            f"Ad, {sayfa} sayfasının {get_column_letter(c)} sütununda "
            f"(başlık: {baslik!r}) {n} satırda daha geçiyor.")

    for yazim, yerler in farkli_yazim.items():
        sorulacak.append(f"Ad farklı bir yazımla geçiyor, aynı kişi mi: {yazim!r} ({', '.join(yerler)})")
    for alan in ("Derslik", "Ders", "Saat"):
        if alan not in basliklar:
            sorulacak.append(f"Sonuçta {alan} sütunu yok. Listede bu bilgi başka bir başlık altında olabilir.")

    yilsiz = set()
    for i, g in enumerate(gorevler):
        t, yer = g["Tarih"], f"Sonuçta {i + 2}. satır"
        if not kaynak[i]:
            hatalar.append(f"FAZLA ya da YANLIŞ: {yer} listede karşılık bulmadı: "
                           + " | ".join(str(v) for v in g.values() if v))
            continue
        bagli = {kelimeler(v) for x in kaynak[i] for v in x.h.values()}
        for alan in ("Ders", "Öğretim Elemanı"):
            tamam = {n for x, y, k in birlesimler(g.get(alan)) if k in bagli for n in range(x, y + 1)}
            for n, p in enumerate(str(g.get(alan) or "").split("\n")):
                if kelimeler(p) and n not in tamam:
                    hatalar.append(f"{yer}: {alan} listede yok: {p}")
        for alan in ("Derslik", "Ders"):
            if alan in basliklar and not kelimeler(g.get(alan)):
                sorulacak.append(f"{yer}: {alan.lower()} boş. Listeden bakın: "
                                 + ", ".join(x.yer for x in kaynak[i]))
        for x in kaynak[i]:
            for ad, kume in (("tarih", x.tarihler), ("saat", x.saatler)):
                if len(kume) > 1:
                    sorulacak.append(f"{x.yer} satırında birden çok {ad} var, {yer.lower()} "
                                     f"doğru olmayabilir: {ozet(x.h)}")
            if isinstance(t, dt.datetime):
                if not any(z[0] for z in x.tarihler):
                    yilsiz.add(t.year)
                gunler = {p for v in x.h.values() if isinstance(v, str)
                          and (tarihler(v) or len(kelimeler(v)) == 1) for p in kelimeler(v)} & set(GUN_SADE)
                if gunler and GUN_SADE[t.weekday()] not in gunler:
                    hatalar.append(f"{x.yer}: listede gün {', '.join(gunler)} yazıyor, ama {t:%d.%m.%Y} "
                                   f"{GUN[t.weekday()]}. Tarih ya da yıl yanlış olabilir.")
            if x.cizili:
                sorulacak.append(f"{x.yer} satırının üstü çizili, iptal edilmiş olabilir: {ozet(x.h)}")
            if ("odev",) in map(kelimeler, x.h.values()):
                sorulacak.append(f"{x.yer} satırında ödev yazıyor, gözetmenlik gerekmeyebilir: {ozet(x.h)}")
            for n in x.notlar:
                bilgi.append(f"{x.yer} satırında hücre notu var: {n}")
            for c, v in x.h.items():
                if sutun(x, c) in gorev_sutunlari and (NOT_SOR & set(kelimeler(v)) or PARANTEZ.search(str(v))):
                    (sorulacak if NOT_SOR & set(kelimeler(v)) else bilgi).append(
                        f"{x.yer} satırında gözetmen hücresinde not var: {v}")
        if isinstance(t, dt.datetime):
            if g.get("Gün") != GUN[t.weekday()]:
                hatalar.append(f"{yer}: gün yanlış: {g.get('Gün')}")
        else:
            sorulacak.append(f"{yer}: tarih okunamadı: {t!r}")
        if not saatler(g.get("Saat")):
            sorulacak.append(f"{yer}: saat okunamadı: {g.get('Saat')!r}")

    if yilsiz:
        sorulacak.append(f"Listede yıl yazmıyor, {', '.join(map(str, sorted(yilsiz)))} kabul edildi. Doğru mu?")

    an = [(g["Tarih"], min(saatler(g.get("Saat")), default=1441)) for g in gorevler
          if isinstance(g["Tarih"], dt.datetime)]
    if an != sorted(an):
        hatalar.append("Görevler tarih ve saate göre sıralı değil.")

    # Gözetmeni boş, ama üstündeki görevle aynı tarih ve saatte olan satırlar
    satir_bul = {(x.sayfa, x.no): x for x in satirlar}
    for ust in sorted({x.yer: x for k in kaynak for x in k}.values(), key=lambda x: (x.sayfa, x.no)):
        alt = satir_bul.get((ust.sayfa, ust.no + 1))
        if alt and ("odev",) not in map(kelimeler, alt.h.values()) and alt.saatler and alt.saatler == ust.saatler and alt.tarihler == ust.tarihler \
                and not any(sutun(alt, c) in gorev_sutunlari for c in alt.h):
            sorulacak.append(f"{alt.yer}: gözetmen boş, ama üstteki görevinizle aynı tarih ve saatte. "
                             f"Size ait olabilir: {ozet(alt.h)}")

    parcalar = {p for ad in adlar for p in ad if len(p) > 2}
    benzer, kismi = Counter(), Counter()
    for x in satirlar:
        for c, v in x.h.items():
            if (sutun(x, c) in gorev_sutunlari or gozetmen_basligi(x, c)) \
                    and not any(icerir(kelimeler(v), ad) for ad in adlar):
                for ad in adlar_ayri(v):
                    if set(ad) & parcalar:
                        kismi[" ".join(ad)] += 1
                for k in set(kelimeler(v)) - parcalar:
                    if any(sorted(k) == sorted(p) or difflib.SequenceMatcher(None, k, p).ratio() >= 0.8
                           for p in parcalar):
                        benzer[k] += 1
    if kismi:
        sorulacak.append("Gözetmen sütununda adın yalnızca bir parçası geçiyor, aynı kişi mi: "
                         + ", ".join(f"{k} ({n} satır)" for k, n in kismi.items()))
    if benzer:
        sorulacak.append("Gözetmen sütununda benzer yazımlar var, yazım hatası olabilir: "
                         + ", ".join(f"{k} ({n} satır)" for k, n in benzer.items()))

    durum = "HATA" if hatalar else "SORULACAK VAR" if sorulacak else "TAMAM"
    bagli = {x.yer for k in kaynak for x in k}
    kontrol_sayfasi(wb, gorevler, kaynak, durum, len(bagli), hatalar + sorulacak + bilgi)
    wb.save(a.sonuc)
    print(json.dumps({
        "durum": durum, "goreve_baglanan_satir": len(bagli),
        "gorev": len(gorevler), "hatalar": hatalar, "sorulacaklar": sorulacak, "bilgi": bilgi,
    }, ensure_ascii=False, indent=1))
    sys.exit({"TAMAM": 0, "HATA": 1}.get(durum, 2))


def kontrol_sayfasi(wb, gorevler, kaynak, durum, satir, notlar):
    if "Kontrol" in wb.sheetnames:
        del wb["Kontrol"]
    ws = wb.create_sheet("Kontrol")
    ws.append(["Durum", durum])
    ws.append(["Özet", f"Listedeki {satir} satır, {len(gorevler)} göreve bağlandı."])
    for n in notlar:
        ws.append(["Not", n])
    ws.append([])
    bas = ws.max_row + 2 if ws.cell(ws.max_row, 1).value else ws.max_row + 1
    for c, b in enumerate(("Tarih", "Saat", "Derslik", "Ders", "İlk listedeki satır numaraları"), 1):
        h = ws.cell(bas, c, b)
        h.font = Font(name="Arial", size=10, bold=True, color="FFFFFF")
        h.fill = PatternFill("solid", fgColor="1F4E78")
    for i, (g, k) in enumerate(zip(gorevler, kaynak), bas + 1):
        sayfalar = {}
        for x in k:
            sayfalar.setdefault(x.sayfa, []).append(str(x.no))
        nerede = "; ".join(f"{s}: {', '.join(n)}" for s, n in sayfalar.items()) or "BULUNAMADI"
        for c, v in enumerate((g["Tarih"], g.get("Saat"), g.get("Derslik"), g.get("Ders"), nerede), 1):
            h = ws.cell(i, c)
            h.value = v
            if isinstance(v, str):
                h.data_type = "s"
            elif isinstance(v, dt.datetime):
                h.number_format = "dd.mm.yyyy"
            elif isinstance(v, dt.time):
                h.number_format = "hh:mm"
    for satir_h in ws.iter_rows():
        for h in satir_h:
            if h.row != bas:
                h.font = Font(name="Arial", size=10, bold=h.row < bas and h.column == 1)
            h.alignment = Alignment(vertical="top", wrap_text=h.row >= bas, horizontal="left")
    for r in range(2, bas - 1):  # uzun notlar bütün genişliğe yayılsın
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=5)
        ws.cell(r, 2).alignment = Alignment(vertical="top", wrap_text=True)
        ws.row_dimensions[r].height = min(409, 14 * -(-len(str(ws.cell(r, 2).value)) // 110) + 4)
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    for harf, gen in zip("ABCDE", (12, 12, 24, 44, 44)):
        ws.column_dimensions[harf].width = gen


def main():
    for akis in (sys.stdout, sys.stderr):
        akis.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("liste")
    p.add_argument("sonuc")
    p.add_argument("--sayfa", help="gozetmenlik.py --sayfa ile çalıştırıldıysa aynı sayfa")
    p.add_argument("--ad", action="append", required=True, help="listedeki yazım; yinelenebilir")
    try:
        kontrol(p.parse_args())
    except PermissionError as e:
        sys.exit(f"Dosya açılamadı ya da yazılamadı: {e.filename}. Excel'de açıksa kapatın.")


if __name__ == "__main__":
    main()
