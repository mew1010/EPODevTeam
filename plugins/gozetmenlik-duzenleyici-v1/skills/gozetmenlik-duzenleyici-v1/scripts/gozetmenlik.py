#!/usr/bin/env python3
"""Karışık gözetmenlik listesinden bir kişinin görevlerini çıkarır.

  python gozetmenlik.py incele  LISTE.xlsx [--kisi "Ad Soyad"]
  python gozetmenlik.py olustur LISTE.xlsx --ad "Ad" [--ad "Başka yazım"]
                                --kaldir hepsi|"Sütun; Sütun" --cikti SONUC.xlsx

Sonuçlar JSON olarak yazdırılır. Gönderilen liste hiçbir zaman değiştirilmez.
"""
import argparse
import datetime as dt
import difflib
import json
import os
import re
import sys
from collections import Counter

try:
    from openpyxl import Workbook, load_workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.page import PageMargins
except ImportError:
    sys.exit("openpyxl bulunamadı. Kurmak için: python -m pip install openpyxl")

GUNLER = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
AYLAR = {a: i + 1 for i, a in enumerate(
    "ocak subat mart nisan mayis haziran temmuz agustos eylul ekim kasim aralik".split())}
ROLLER = {
    "gozetmen": r"(?!.*\b(sayi|sayisi|adedi|ucreti?|imza|imzasi)\b)(.*gozetmen.*|gorevli(ler)?( \d+)?)",
    "tarih": r"(sinav(in)? )?(gun ve )?tarih(i|leri)?( gun)?( ve)?( saati?)?",
    "saat": r"(sinav(in)? )?(baslangic |baslama )?saat(i|leri)?( araligi)?",
    "derslik": r"(?!.*\b(sayi|sayisi|kapasite|kapasitesi)\b)(.*\b(derslik|salon).*|(sinav )?yeri?)",
    "ders": r"ders(in)?( adi)?",
    "bolum": r"program(i)?|bolum(u)?|anabilim dali",
    "sube": r"sb|sube(si)?|grup|grubu",
    "hoca": r"(dersin )?(ogretim (elemani|uyesi|gorevlisi)|hocasi?|sorumlusu)|dersi veren.*",
}
ZORUNLU = ("gozetmen", "tarih")
BEKLENEN = ("saat", "derslik", "ders", "bolum", "hoca")
BASLIKLAR = {"ders": "Ders", "bolum": "Bölüm / Şube", "hoca": "Öğretim Elemanı", "derslik": "Derslik"}
# Yalnızca adın başında aranır; "Aras" gibi gerçek adlar silinmesin.
UNVAN = re.compile(r"^(\d+|(ars|aras|arastirma) gor(evlisi)?|(ogr|ogretim) (gor(evlisi)?|uyesi|elemani)"
                   r"|uzm|uzman|prof|doc|docent|dr|yrd)(?= )")
TARIH_METNI = r"\b\d{1,2}\s*([./-])\s*\d{1,2}\s*\1\s*\d{2,4}\b|\b\d{4}-\d{1,2}-\d{1,2}"
PARANTEZ = re.compile(r"\([^()]*\)")
GOREVSIZ = re.compile(r"istenmedi|istenmiyor|istemiyor|gerekmiyor|gerekmez|gozetmensiz|^yok$|^-*$")


def sade(s):
    """Türkçe harf ve büyük/küçük farkını yok sayan karşılaştırma biçimi."""
    s = str(s or "").replace("İ", "i").replace("I", "i").lower().replace("i̇", "i")
    s = s.translate(str.maketrans("çğıöşüâîû", "cgiosuaiu"))
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def yazi(v):
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    if isinstance(v, dt.datetime):
        return v.strftime("%d.%m.%Y")
    if isinstance(v, dt.time):
        return v.strftime("%H:%M")
    return re.sub(r"[ \t]+", " ", str(v)).strip()


def derslik_sade(s):
    return re.sub(r"(?<=[a-z]) (?=\d)", "", sade(s))  # "AMFİ 1" ile "AMFİ1" aynı yer


def ad_sade(s):
    """Unvansız, sadeleştirilmiş ad. Parantez içindeki not ada dahil değildir."""
    s = sade(PARANTEZ.sub(" ", str(s))) or sade(s)
    while m := UNVAN.match(s):
        s = s[m.end():].strip()
    return s


def adlari_ayir(hucre):
    notlar = PARANTEZ.findall(yazi(hucre))  # "Ayşe (D1-D2)" gibi notlar bölünmesin
    parcalar = re.split(r"[-–—,;/+&\n\r]+|\s+[vV][eE]\s+", PARANTEZ.sub("\0", yazi(hucre)))
    parcalar = [re.sub("\0", lambda _: notlar.pop(0), p).strip() for p in parcalar]
    return [p for p in parcalar if p and not GOREVSIZ.search(sade(p))]


def yil_coz(s):
    """"2026" ya da öğretim yılı "2026-2027" -> (güz yılı, bahar yılı)."""
    if not (m := re.fullmatch(r"(20\d\d)(?:-(20\d\d))?", s)):
        raise argparse.ArgumentTypeError("2026 ya da 2026-2027 biçiminde olmalı")
    return int(m[1]), int(m[2] or m[1])


def tarih_coz(v, yil=None):
    """yil: yılı yazmayan tarihler için yil_coz sonucu; ağustos ve sonrası ilk yıldır."""
    if isinstance(v, dt.datetime):
        return v.date()
    if isinstance(v, dt.date):
        return v
    if isinstance(v, (int, float)) and not isinstance(v, bool) and 30000 < v < 80000:
        return dt.date(1899, 12, 30) + dt.timedelta(days=int(v))
    s = str(v or "").strip()
    if re.search(r"\d\s*[-–]\s*\d{1,2}\s*[./]\s*\d{1,2}\s*[./]\s*\d{2,4}", s):
        return None  # "1-2.11.2026" gibi gün aralığı tek tarih değildir
    if len({m[0] for m in re.finditer(TARIH_METNI, s)}) > 1:
        return None  # hücrede birden çok tarih var
    try:
        if m := re.search(r"\b(\d{4})-(\d{1,2})-(\d{1,2})", s):
            return dt.date(*map(int, m.groups()))
        if m := re.search(r"\b(\d{1,2})\s*([./-])\s*(\d{1,2})\s*\2\s*(\d{4}|\d{2})\b", s):
            g, a, y = int(m[1]), int(m[3]), int(m[4])
            return dt.date(y + 2000 if y < 100 else y, a, g)
        # "08;06;2026" ve "05::01.2026" gibi ayracı yanlış yazılmış tarihler
        if m := re.search(r"\b(\d{1,2})[\s.,;:/-]+(\d{1,2})[\s.,;:/-]+(20\d\d)\b", s):
            return dt.date(int(m[3]), int(m[2]), int(m[1]))
        if m := re.search(r"\b(\d{1,2}) ([a-z]+)(?: (\d{4}))?", sade(s)):
            if m[2] in AYLAR and (m[3] or yil):
                ay = AYLAR[m[2]]
                return dt.date(int(m[3] or yil[ay < 8]), ay, int(m[1]))
        if yil and isinstance(v, str) and (m := re.search(r"\b(\d{1,2})\s*[./]\s*(\d{1,2})\b", s)):
            return dt.date(yil[int(m[2]) < 8], int(m[2]), int(m[1]))
    except ValueError:
        pass
    return None


def saat_coz(v, tarihli=False):
    """(sıralama dakikası, gösterilecek yazı); okunamazsa (None, özgün yazı).

    tarihli: saat, tarihle aynı hücrede yazıyor.
    """
    dk = None
    if tarihli and not isinstance(v, str):
        if not isinstance(v, dt.datetime) or not (v.hour or v.minute):
            return None, ""
    if isinstance(v, (dt.datetime, dt.time)):
        dk = round(v.hour * 60 + v.minute + v.second / 60)
    elif isinstance(v, dt.timedelta):
        dk = round(v.total_seconds() / 60)
    elif isinstance(v, (int, float)) and not isinstance(v, bool):
        if 0 < v < 1:
            dk = round(v * 1440)
        elif 1 <= v < 24 and round((v - int(v)) * 100) < 60:  # 13.2 -> 13:20
            dk = int(v) * 60 + round((v - int(v)) * 100)
    if dk is not None:
        return dk, f"{dk // 60:02d}:{dk % 60:02d}"
    s = yazi(v)
    kalan = re.sub(TARIH_METNI, " ", s)
    if tarihli and kalan == s:  # yılsız "12.11 09:00"
        kalan = re.sub(r"^\s*\d{1,2}\s*[./]\s*\d{1,2}\b", " ", s)
    bulunan = [(int(a), int(b)) for a, b in re.findall(r"\b(\d{1,2})\s*[.:]\s*(\d{2})\b", kalan)]
    bulunan = [(a, b) for a, b in bulunan if a < 24 and b < 60]
    if not bulunan:
        return None, s
    aralik = re.search(r"\d\s*[-–—]\s*\d", kalan)
    if len(bulunan) > 2 or (len(bulunan) == 2 and not aralik):
        return bulunan[0][0] * 60 + bulunan[0][1], s  # birden çok oturum: özgün yazı kalsın
    return bulunan[0][0] * 60 + bulunan[0][1], "-".join(f"{a:02d}:{b:02d}" for a, b in bulunan)


def rol_bul(baslik):
    # Sistemden alınan listelerde başlıklar "Ders Adı_2074", "Sınav Tarihi2" gibi bitebilir.
    b = re.sub(r"\s*\d+$", "", sade(baslik))
    return next((r for r, k in ROLLER.items() if b and re.fullmatch(k, b)), None)


def baslik_mi(satir):
    if any(isinstance(v, (dt.date, dt.time)) for v in satir):
        return False
    roller = {rol_bul(v) for v in satir if isinstance(v, str) and not GOREVSIZ.search(sade(v))} - {None}
    return len(roller) >= 3 and set(ZORUNLU) <= roller


def ayni_duzen(yeni, eski):
    """Bölüm aralarında yinelenen başlık, yalnızca son sütunlarda da yazılmış olabilir."""
    return all(rol_bul(v) in (None, rol_bul(e)) for v, e in zip(yeni, eski))


def sayfa_oku(ws, secim):
    """Sayfadaki tabloları okur. Listenin altına başka sütun düzeniyle ikinci bir tablo
    eklenmiş olabilir; her başlık satırı yeni bir tablo başlatır."""
    satirlar = [list(r) for r in ws.iter_rows(values_only=True)]
    for a in ws.merged_cells.ranges:  # dikey birleşik hücrelerde değeri aşağı taşı
        for r in range(a.min_row + 1, a.max_row + 1):
            if r <= len(satirlar):
                satirlar[r - 1][a.min_col - 1] = satirlar[a.min_row - 1][a.min_col - 1]
    basliklar = [i for i, r in enumerate(satirlar) if baslik_mi(r)]
    if secim or not basliklar:  # tam tanınmayan ilk başlık: en çok sütunu tanınan satır
        ilk = basliklar[0] if basliklar else len(satirlar)
        sayi = [len({rol_bul(v) for v in r} - {None}) for r in satirlar[:min(40, ilk)]]
        if sayi and max(sayi) >= 2:
            basliklar.insert(0, sayi.index(max(sayi)))
        elif not basliklar and set(ZORUNLU) <= set(secim):
            basliklar = [-1]  # başlık satırı hiç yok
    tablolar = []
    for bas, son in zip(basliklar, basliklar[1:] + [len(satirlar)]):
        baslik = satirlar[bas] if bas >= 0 else [None] * max(map(len, satirlar))
        govde = [(i + 1, satirlar[i]) for i in range(bas + 1, son)]
        if tablolar and ayni_duzen(baslik, tablolar[-1][1]):  # tablo sürüyor
            tablolar[-1][2].extend(govde)
        else:
            tablolar.append((bas, baslik, govde))
    okunan = []
    for n, (bas, baslik, govde) in enumerate(tablolar):
        yer = ws.title if n == 0 else f"{ws.title} ({bas + 1}. satırdaki tablo)"
        if t := tablo_kur(ws.title, yer, baslik, govde, secim if n == 0 else {}):
            okunan.append(t)
    return okunan


def tablo_kur(sayfa, yer, baslik, govde, secim):
    sutunlar, gorulen, uyarilar = [], Counter(), []
    for c, b in enumerate(baslik):
        ad = yazi(b).replace("\n", " ")
        degerler = [yazi(r[c]) for _, r in govde if yazi(r[c])]
        if not ad and not degerler:
            continue
        harf = get_column_letter(c + 1)
        ad = ad or f"(başlıksız {harf})"
        gorulen[ad] += 1
        if gorulen[ad] > 1:
            ad = f"{ad} ({harf})"
        sutunlar.append({"c": c, "harf": harf, "ad": ad, "rol": rol_bul(b), "degerler": degerler})
    for rol, harfler in secim.items():
        for s in sutunlar:
            if s["harf"] in harfler:
                s["rol"] = rol
            elif s["rol"] == rol:
                s["rol"] = None
    for rol in {"tarih", "saat"} - set(secim):  # "Saat" ile "Sınav Saati" birlikteyse ikincisi
        ayni = [s for s in sutunlar if s["rol"] == rol]
        sinav = [s for s in ayni if "sinav" in sade(s["ad"])]
        if len(sinav) == 1:
            sutunlar.remove(sinav[0])
            sutunlar.insert(0, sinav[0])
    ilk = {}
    coz = {"tarih": tarih_coz, "saat": saat_coz, "derslik": lambda v: derslik_sade(yazi(v))}
    for s in sutunlar:  # gözetmen dışındaki rollerde ilk sütun geçerli
        rol = s["rol"]
        if rol and rol != "gozetmen" and ilk.setdefault(rol, s) is not s:
            s["rol"] = None
            # "Ders Saati" = 3 gibi saat olmayan ya da aynı bilgiyi yineleyen sütun sorun değildir
            if rol in coz and any(
                    yazi(r[s["c"]]) and yazi(r[ilk[rol]["c"]]) and not isinstance(r[s["c"]], int)
                    and coz[rol](r[s["c"]]) != coz[rol](r[ilk[rol]["c"]]) for _, r in govde):
                uyarilar.append(f"{yer}: birden çok {rol} sütunu var, {ilk[rol]['harf']} kullanıldı. "
                                f"Kullanılmayan: {s['harf']}. Yan yana iki tablo olabilir.")
    sutunlar.sort(key=lambda s: s["c"])
    if not set(ZORUNLU) <= {s["rol"] for s in sutunlar}:
        return None
    return {"sayfa": sayfa, "yer": yer, "sutunlar": sutunlar, "satirlar": govde, "uyarilar": uyarilar}


def liste_oku(a):
    yol = a.liste
    if not os.path.isfile(yol):
        sys.exit(f"Dosya bulunamadı: {yol}")
    if not yol.lower().endswith((".xlsx", ".xlsm")):
        sys.exit("Yalnızca .xlsx ve .xlsm okunabiliyor. Dosyayı Excel'de .xlsx olarak kaydedin.")
    secim = {}
    for s in a.sutun or []:
        rol, _, harf = s.partition("=")
        harfler = {h.strip().upper() for h in harf.split(",") if h.strip()}
        if rol not in ROLLER or not harfler or (rol != "gozetmen" and len(harfler) > 1):
            sys.exit("--sutun rol=HARF biçiminde olmalı, birden çok harf yalnızca gozetmen için "
                     f"verilebilir (gozetmen=M,N). Roller: {', '.join(ROLLER)}")
        secim.setdefault(rol, set()).update(harfler)
    wb = load_workbook(yol, data_only=True)
    if a.sayfa and a.sayfa not in wb.sheetnames:
        sys.exit(f"Sayfa yok: {a.sayfa}. Sayfalar: {', '.join(wb.sheetnames)}")
    tablolar, atlanan = [], []
    for ws in wb.worksheets:
        if a.sayfa and ws.title != a.sayfa:
            continue
        okunan = sayfa_oku(ws, secim) if a.sayfa or ws.sheet_state == "visible" else None
        if okunan:
            tablolar += okunan
        else:
            atlanan.append(ws.title)
    if not tablolar:
        sys.exit("Gözetmen ve tarih sütunları bulunamadı. Sütunları elle belirtin, "
                 "ör. --sutun gozetmen=M --sutun tarih=J")
    return tablolar, atlanan


def ek_sutunlar(tablolar):
    """Rolü olmayan sütunlar, ilk görülme sırasıyla."""
    ekler = {}
    for t in tablolar:
        for s in t["sutunlar"]:
            if not s["rol"]:
                ekler.setdefault(s["ad"], []).extend(s["degerler"])
    return ekler


def benzer(a, b):
    return difflib.SequenceMatcher(None, a, b).ratio() >= 0.8


def kisi_adaylari(kisi, sayac):
    k = ad_sade(kisi)
    kp = k.split()
    tam, olasi = [], []
    for ad in sayac:
        s = ad_sade(ad)
        sp = s.split()
        if s == k:
            tam.append(ad)
        elif sp and kp and (
                set(sp) <= set(kp) or set(kp) <= set(sp)
                or (len(sp) == len(kp) and all(x[0] == y[0] and (x == y or 1 in (len(x), len(y)))
                                               for x, y in zip(sp, kp)))
                or benzer(s, k)
                or (len(sp) == 1 and any(benzer(s, p) for p in kp))
                or (len(kp) == 1 and any(benzer(k, p) for p in sp))):
            olasi.append(ad)
    return tam, olasi


def gozetmenler(tablo, satir):
    adlar = []
    for s in tablo["sutunlar"]:
        if s["rol"] == "gozetmen":
            for ad in adlari_ayir(satir[s["c"]]):
                ekle(adlar, ad)
    return adlar


def an(tablo, satir, yil=None):
    """Satırın (tarih, saatin dakikası, saatin yazısı) bilgisi."""
    rol = {s["rol"]: s["c"] for s in tablo["sutunlar"]}
    tarih = tarih_coz(satir[rol["tarih"]], yil)
    return (tarih, *(saat_coz(satir[rol["saat"]]) if "saat" in rol else saat_coz(satir[rol["tarih"]], True)))


def sayfa_karsilastir(tablolar, aranan):
    """Aynı dosyada bölümün listesi ile kişilerin kendi kopyaları ayrı sayfalarda olabilir.
    Kişinin geçtiği sayfaları ve hangisinin ana liste göründüğünü verir."""
    sayfalar = {}
    for t in tablolar:
        d = sayfalar.setdefault(t["sayfa"], {"satir": 0, "herkes": set(), "anlar": set()})
        for _, r in t["satirlar"]:
            adlar = {ad_sade(x) for x in gozetmenler(t, r)}
            d["herkes"] |= adlar
            if adlar & aranan:
                d["satir"] += 1
                d["anlar"].add(an(t, r)[:2])
    sayfalar = {k: d for k, d in sayfalar.items() if d["satir"]}
    sonuc = {"sayfalar": {k: {"satir": d["satir"], "farkli_tarih_saat": len(d["anlar"]),
                              "listedeki_kisi_sayisi": len(d["herkes"])} for k, d in sayfalar.items()}}
    if len(sayfalar) > 1:
        ana = max(sayfalar, key=lambda k: (len(sayfalar[k]["herkes"]), sayfalar[k]["satir"]))
        diger = [d["anlar"] for k, d in sayfalar.items() if k != ana]
        kopya = all(len(x & sayfalar[ana]["anlar"]) >= len(x) / 2 for x in diger)
        sonuc["ana_liste_gorunen_sayfa"] = ana if kopya else None
    return sonuc


def incele(a):
    tablolar, atlanan = liste_oku(a)
    sayac, dolu, gorevsiz = Counter(), 0, 0
    for t in tablolar:
        goz = [s["c"] for s in t["sutunlar"] if s["rol"] == "gozetmen"]
        for _, r in t["satirlar"]:
            adlar = gozetmenler(t, r)
            sayac.update(adlar)
            dolu += bool(adlar)
            gorevsiz += not adlar and any(yazi(r[c]) for c in goz)
    sonuc = {
        "taninan_sutunlar": {t["yer"]: {s["harf"] + ": " + s["ad"]: s["rol"]
                                        for s in t["sutunlar"] if s["rol"]} for t in tablolar},
        "bulunamayan_sutunlar": {t["yer"]: eksik for t in tablolar if (
            eksik := [r for r in BEKLENEN if r not in {s["rol"] for s in t["sutunlar"]}])},
        "uyarilar": [u for t in tablolar for u in t["uyarilar"]],
        "atlanan_sayfalar": atlanan,
        "kaldirilmasi_onerilen_sutunlar": {
            ad: [v for v, _ in Counter(d).most_common(4)] for ad, d in ek_sutunlar(tablolar).items()},
        "gozetmenli_satir": dolu,
        "gozetmen_istenmeyen_satir": gorevsiz,
        "gozetmenler": dict(sayac.most_common()),
    }
    if a.kisi:
        tam, olasi = kisi_adaylari(a.kisi, sayac)
        sonuc["kisi"] = {"tam_eslesen": tam, "sorulmasi_gereken": olasi,
                         **sayfa_karsilastir(tablolar, {ad_sade(x) for x in tam or olasi})}
    print(json.dumps(sonuc, ensure_ascii=False, indent=1))


def ekle(liste, deger):
    if deger and deger not in liste:
        liste.append(deger)


def bitis(g):
    m = re.fullmatch(r"\d\d:\d\d-(\d\d):(\d\d)", g["saat"])
    return int(m[1]) * 60 + int(m[2]) if m else g["dk"]


def olustur(a):
    if os.path.abspath(a.cikti).lower() == os.path.abspath(a.liste).lower():
        sys.exit("Sonuç, gönderilen listenin üzerine yazılamaz. Başka bir ad verin.")
    if os.path.exists(a.cikti) and not a.uzerine_yaz:
        sys.exit(f"Dosya zaten var: {a.cikti}. Başka bir ad verin ya da --uzerine-yaz ekleyin.")
    if not a.cikti.lower().endswith(".xlsx"):
        sys.exit("--cikti .xlsx ile bitmeli.")
    tablolar, atlanan = liste_oku(a)
    aranan = {ad_sade(x) for x in a.ad} - {""}
    if not aranan:
        sys.exit("--ad boş olamaz.")
    ekler = ek_sutunlar(tablolar)
    kaldir = [x.strip() for x in (a.kaldir or "").split(";") if x.strip()]
    if sade(a.kaldir) == "hepsi":
        kaldir = list(ekler)
    if bilinmeyen := [x for x in kaldir if x not in ekler]:
        sys.exit(f"Kaldırılacak sütun bulunamadı: {'; '.join(bilinmeyen)}. "
                 f"Kaldırılabilecekler: {'; '.join(ekler) or 'yok'}")
    kalan = [x for x in ekler if x not in kaldir]

    gorevler, uyarilar, satir_sayisi, suphe = {}, [], 0, []
    roller, bulunan_sayfalar = set(), []
    for tablo in tablolar:
        sayfa, sutunlar, satirlar = tablo["sayfa"], tablo["sutunlar"], tablo["satirlar"]
        rol = {s["rol"]: s["c"] for s in sutunlar if s["rol"] and s["rol"] != "gozetmen"}
        goz = [s["c"] for s in sutunlar if s["rol"] == "gozetmen"]
        ek = {s["ad"]: s["c"] for s in sutunlar if not s["rol"]}
        taranan = goz + list(ek.values())
        kullanildi = False
        for no, r in satirlar:
            al = lambda x: r[rol[x]] if x in rol else None
            adlar = gozetmenler(tablo, r)
            if not aranan & {ad_sade(x) for x in adlar}:
                gecen = [yazi(r[c]) for c in taranan
                         if any(f" {x} " in f" {sade(yazi(r[c]))} " for x in aranan)]
                if gecen:
                    suphe.append(f"{sayfa}!{no}: {' / '.join(gecen)}")
                continue
            satir_sayisi += 1
            kullanildi = True
            tarih, dk, saat = an(tablo, r, a.yil)
            derslik = yazi(al("derslik"))
            if not tarih:
                uyarilar.append(f"{sayfa}!{no}: tarih okunamadı: '{yazi(al('tarih'))}'")
            if dk is None:
                uyarilar.append(f"{sayfa}!{no}: saat okunamadı: '{saat}'")
            # Tarihi ya da saati okunamayan satır başka satırla birleştirilmez.
            anahtar = (tarih, saat, derslik_sade(derslik), frozenset(map(ad_sade, adlar)))
            if not tarih or dk is None:
                anahtar += (sayfa, no)
            elif not derslik:  # derslik bilinmiyorsa farklı dersler aynı görev sayılmaz
                anahtar += (sade(al("ders")),)
            g = gorevler.setdefault(anahtar, {
                "tarih": tarih, "tarih_ham": yazi(al("tarih")), "dk": dk, "saat": saat,
                "derslik": derslik, "adlar": adlar, "ders": [], "hoca": [], "bolum": {},
                "ek": {x: [] for x in kalan}, "satir": 0})
            g["satir"] += 1
            ekle(g["ders"], yazi(al("ders")))
            ekle(g["hoca"], yazi(al("hoca")))
            ekle(g["bolum"].setdefault(yazi(al("bolum")), []), yazi(al("sube")))
            for x in kalan:
                if x in ek:
                    ekle(g["ek"][x], yazi(r[ek[x]]))
        if kullanildi:
            roller |= set(rol)
            ekle(bulunan_sayfalar, sayfa)
            uyarilar += tablo["uyarilar"]
            if "saat" not in rol:
                uyarilar.append(f"{tablo['yer']}: saat sütunu bulunamadı, saat tarih hücresinde arandı.")
            if "derslik" not in rol:
                uyarilar.append(f"{tablo['yer']}: derslik sütunu bulunamadı.")
    if len(bulunan_sayfalar) > 1:
        uyarilar.append(f"Görevler birden çok sayfadan toplandı: {', '.join(bulunan_sayfalar)}. Biri ana liste, "
                        "diğerleri eski kopyalar olabilir; öyleyse --sayfa ile yalnızca ana listeyi seçin.")
    if not gorevler:
        sys.exit(f"Bu adla görev bulunamadı: {', '.join(a.ad)}")

    sirali = sorted(gorevler.values(), key=lambda g: (
        g["tarih"] or dt.date.max, 1441 if g["dk"] is None else g["dk"], g["derslik"]))
    cakisan, kume = [], []
    for g in [g for g in sirali if g["tarih"] and g["dk"] is not None] + [None]:
        if g and kume and g["tarih"] == kume[0]["tarih"] and (
                g["dk"] == kume[-1]["dk"] or g["dk"] < max(map(bitis, kume))):
            kume.append(g)
            continue
        if len(kume) > 1:
            cakisan.append(kume)
        kume = [g]

    excel_yaz(a.cikti, sirali, roller, kalan, {id(g) for v in cakisan for g in v})
    print(json.dumps({
        "cikti": os.path.abspath(a.cikti),
        "listede_satir": satir_sayisi,
        "gorev": len(sirali),
        "ilk": str(sirali[0]["tarih"] or ""),
        "gun_bazinda": {f"{t:%d.%m.%Y} {GUNLER[t.weekday()]}": n for t, n in
                        Counter(g["tarih"] for g in sirali if g["tarih"]).items()},
        "cakismalar": [f"{v[0]['tarih']:%d.%m.%Y}: " + " | ".join(
            f"{g['saat']} {g['derslik']} {', '.join(g['ders'])}" for g in v) for v in cakisan],
        "okunamayanlar": uyarilar,
        "adin_gectigi_ama_alinmayan_satirlar": suphe,
        "atlanan_sayfalar": atlanan,
    }, ensure_ascii=False, indent=1))


def excel_yaz(yol, gorevler, roller, kalan, cakisan):
    wb = Workbook()
    ws = wb.active
    ws.title = "Gözetmenliklerim"
    sutunlar = [("Tarih", 12), ("Gün", 12), ("Saat", 12)]
    for rol, gen in (("derslik", 20), ("ders", 42), ("bolum", 40), ("hoca", 36)):
        if rol in roller or (rol == "bolum" and "sube" in roller):
            sutunlar.append((BASLIKLAR[rol], gen))
    sutunlar += [("Gözetmenler", 34)] + [(x, 18) for x in kalan]
    cizgi = Border(*[Side(style="thin", color="BFBFBF")] * 4)
    for c, (ad, gen) in enumerate(sutunlar, 1):
        h = ws.cell(1, c)
        h.value = ad
        h.font = Font(name="Arial", size=10, bold=True, color="FFFFFF")
        h.fill = PatternFill("solid", fgColor="1F4E78")
        h.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        h.border = cizgi
        ws.column_dimensions[get_column_letter(c)].width = gen
    renk, onceki = False, object()
    for i, g in enumerate(gorevler, 2):
        if g["tarih"] != onceki:
            renk, onceki = not renk, g["tarih"]
        bolum = []
        for b, subeler in g["bolum"].items():
            ekle(bolum, " / ".join(x for x in (b, ", ".join(sorted(subeler, key=sade))) if x))
        deger = {
            "Tarih": g["tarih"] or g["tarih_ham"],
            "Gün": GUNLER[g["tarih"].weekday()] if g["tarih"] else "",
            "Saat": dt.time(g["dk"] // 60, g["dk"] % 60)
            if re.fullmatch(r"\d\d:\d\d", g["saat"]) else g["saat"],
            "Derslik": g["derslik"], "Ders": "\n".join(g["ders"]), "Bölüm / Şube": "\n".join(bolum),
            "Öğretim Elemanı": "\n".join(g["hoca"]), "Gözetmenler": ", ".join(g["adlar"])}
        satir = 1
        for c, (ad, gen) in enumerate(sutunlar, 1):
            # Ek sütunun adı hazır bir başlıkla aynı olabilir; konumuna göre ayır.
            v = "\n".join(g["ek"][ad]) if c > len(sutunlar) - len(kalan) else deger[ad]
            h = ws.cell(i, c)
            h.value = v
            if isinstance(v, str):
                h.data_type = "s"  # "=" ile başlayan metin formüle dönüşmesin
                satir = max(satir, sum(-(-max(len(p), 1) // (gen - 4)) for p in v.split("\n")))
            elif isinstance(v, dt.date):
                h.number_format = "dd.mm.yyyy"
            elif isinstance(v, dt.time):
                h.number_format = "hh:mm"
            h.font = Font(name="Arial", size=10)
            h.alignment = Alignment(vertical="center", wrap_text=True,
                                    horizontal="center" if ad in ("Tarih", "Gün", "Saat", "Derslik") else "left")
            h.border = cizgi
            if id(g) in cakisan:
                h.fill = PatternFill("solid", fgColor="F8CBAD")
            elif renk:
                h.fill = PatternFill("solid", fgColor="EAF1F8")
        ws.row_dimensions[i].height = min(409, max(20, 14 * satir + 6))
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(sutunlar))}{len(gorevler) + 1}"
    ws.print_title_rows = "1:1"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = 9
    ws.page_setup.fitToHeight = 0
    ws.page_margins = PageMargins(left=0.3, right=0.3, top=0.4, bottom=0.4)
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    wb.save(yol)


def main():
    for akis in (sys.stdout, sys.stderr):
        akis.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    alt = p.add_subparsers(dest="komut", required=True)
    for ad, islev in (("incele", incele), ("olustur", olustur)):
        k = alt.add_parser(ad)
        k.set_defaults(islev=islev)
        k.add_argument("liste")
        k.add_argument("--sayfa", help="yalnızca bu sayfayı oku")
        k.add_argument("--sutun", action="append", metavar="ROL=HARF", help="sayfadaki ilk tablo için; ör. tarih=J ya da gozetmen=M,N")
        if ad == "incele":
            k.add_argument("--kisi", help="listede aranacak kişi")
        else:
            k.add_argument("--ad", action="append", required=True, help="listedeki yazım; yinelenebilir")
            k.add_argument("--kaldir", help="kaldırılacak sütunlar, noktalı virgülle; tümü için hepsi")
            k.add_argument("--yil", type=yil_coz, help="tarihlerde yıl yazmıyorsa: 2026 ya da 2026-2027")
            k.add_argument("--cikti", required=True)
            k.add_argument("--uzerine-yaz", action="store_true")
    a = p.parse_args()
    try:
        a.islev(a)
    except PermissionError as e:
        sys.exit(f"Dosya açılamadı ya da yazılamadı: {e.filename}. Excel'de açıksa kapatın.")


if __name__ == "__main__":
    main()
