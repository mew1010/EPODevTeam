#!/usr/bin/env python3
"""MEÜ muafiyet formları doldurucu.

İki form vardır; kayıttaki "form" alanı seçer:
  "muafiyet" (varsayılan)  Ders Muafiyet Raporu (MEÜ.EÖ.FR-034/02): yatay/dikey geçiş,
                           başka üniversiteden gelen öğrenci.
  "af"                     Af Öğrencisi Sorumluluk Belirleme Formu.

Komutlar:
  kontrol KAYIT.json            Eksik ya da hatalı alanları listeler.
  doldur  KAYIT.json -o X.docx  Şablonu doldurup Word dosyası yazar.
  not     --dortluk 3.10        YÖK tablosuyla 4'lük notun 100'lük karşılığı.
          --yuzluk 79           100'lük notun 4'lük karşılığı (tablodan geriye).

Kayıtta değeri bilinmeyen alan null bırakılır ya da hiç yazılmaz; betik bunu
eksik sayar ve Word üretmez. Bütün değerler metin ("3.50", "3 / 7") olmalıdır.
Boş dizgi ("") yalnız BOS_OLABILIR alanlarında kabul edilir, öbürlerinde eksik sayılır.
"""
import argparse
import copy
import json
import os
import random
import re
import sys
import zipfile
from fractions import Fraction

from lxml import etree

BURASI = os.path.dirname(os.path.abspath(__file__))
SABLON = os.path.join(BURASI, "..", "assets", "muafiyet_sablon.docx")
AF_SABLON = os.path.join(BURASI, "..", "assets", "af_sablon.docx")
FORMLAR = ("muafiyet", "af")

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W14 = "http://schemas.microsoft.com/office/word/2010/wordml"
XML = "http://www.w3.org/XML/1998/namespace"


def w(etiket):
    return "{%s}%s" % (W, etiket)


GECIS_TURLERI = ["yatay", "dikey", "yeni_kayit"]  # şablondaki kutu sırası
OGRENCI_ALANLARI = [
    # (json anahtarı, formdaki etiket)
    ("ad_soyad", "ADI SOYADI"),
    ("ogrenci_no", "ÖĞRENCİ NO"),
    ("bolum", "BÖLÜM"),
    ("program", "PROGRAM"),
    ("ogretim", "ÖRGÜN/İKİNCİ ÖĞRETİM"),
    ("intibak_sinifi", "İNTİBAKININ YAPILACAĞI SINIF"),
    ("oss_puani_ortalama", "ÖSS PUANI VE NOT ORTALAMASI"),
]
DERS_ALANLARI = ["yy", "kod", "ad", "kredi_akts", "harf", "rakam"]
EN_AZ_DERS_SATIRI = 4  # örnek formdaki gövde satırı sayısı (3 ders + 1 boş)
VARSAYILAN_EN_FAZLA_DERS = 3
# Kullanıcı onayıyla "" yazılabilen alanlar: ÖSS örnek formda boş; yeni kayıtta
# numara çoğu zaman henüz belli değildir, formda elle doldurulur.
BOS_OLABILIR = {"oss_puani_ortalama", "ogrenci_no"}
# "Rakam" sütununa harf notunun katsayısı yazılır (kullanıcı kararı).
# Katsayılar MEÜ Başarı Takip Çizelgesi'ndeki harf notu tablosundandır.
KATSAYI = {"AA": "4.00", "BA": "3.50", "BB": "3.00", "CB": "2.50", "CC": "2.00",
           "DC": "1.50", "DD": "1.00", "FD": "0.50", "FF": "0.00"}


# Af formu ------------------------------------------------------------------
AF_OGRENCI_ALANLARI = [
    # (json anahtarı, formdaki etiket); öğrenci no ayrıca: eski_no + yeni_no
    ("enstitu", "Enstitü / Fakülte / Yüksekokul"),
    ("anabilim_dali", "Anabilim Dalı / Bölüm"),
    ("program", "Program"),
    ("sinif_seviye", "Sınıf / Seviye"),
    ("tc_kimlik_no", "TC Kimlik No / Yabancı No"),
    ("ad_soyad", "Adı Soyadı"),
]
AF_NO_ETIKETI = "Eski / Yeni Öğrenci No"
AF_ESKI_ALANLARI = ["bim_kodu", "kod", "ad"]
AF_YENI_ALANLARI = ["bim_kodu", "kod", "ad", "puan", "not"]
AF_EN_AZ_DERS_SATIRI = 5  # formdaki satır sayısı
# Kullanıcı onayıyla "" olabilenler (TC ve numaralar bilinmeyebilir; BİM kodu
# yeni müfredatta görünmeyebilir, formda elle yazılır).
AF_BOS_OLABILIR = {"eski_no", "yeni_no", "tc_kimlik_no"}
AF_DERS_BOS_OLABILIR = {"bim_kodu"}


def form_turu(kayit):
    return kayit.get("form", "muafiyet") if isinstance(kayit, dict) else "muafiyet"


# --------------------------------------------------------------- kontrol
def rakamlari_tamamla(kayit):
    """rakam null ise ve harf katsayı tablosundaysa katsayıyı yazar. Yazılanları döndürür."""
    yazilan = []
    if form_turu(kayit) != "muafiyet":
        return yazilan
    dersler = kayit.get("dersler") if isinstance(kayit, dict) else None
    if not isinstance(dersler, list):
        return yazilan
    for i, ders in enumerate(dersler, 1):
        if not isinstance(ders, dict):
            continue
        for taraf in ("onceki", "meu"):
            bilgi = ders.get(taraf)
            if not isinstance(bilgi, dict) or bilgi.get("rakam") is not None:
                continue
            harf = bilgi.get("harf")
            if isinstance(harf, str) and harf.strip().upper() in KATSAYI:
                bilgi["rakam"] = KATSAYI[harf.strip().upper()]
                yazilan.append("%d. ders, %s: %s -> %s" % (i, taraf, harf, bilgi["rakam"]))
    return yazilan


def _alan_denetcisi(sorunlar):
    def alan(deger, ad, bos_olabilir=False):
        if deger is None or (deger == "" and not bos_olabilir):
            sorunlar.append(ad + " eksik")
        elif not isinstance(deger, str):
            sorunlar.append("%s metin olmalı (tırnak içinde), şu an: %r" % (ad, deger))
    return alan


def _ders_listesi(kayit, en_fazla, sorunlar):
    dersler = kayit.get("dersler")
    if dersler is None:
        sorunlar.append("'dersler' listesi yok (saydırılacak ders yoksa [] yazın).")
        return []
    if not isinstance(dersler, list):
        sorunlar.append("'dersler' bir liste olmalı.")
        return None
    if len(dersler) > en_fazla:
        sorunlar.append(
            "En fazla %d ders saydırılabilir, kayıtta %d ders var." % (en_fazla, len(dersler))
        )
    return dersler


def af_eksikleri_bul(kayit, en_fazla=VARSAYILAN_EN_FAZLA_DERS):
    sorunlar = []
    alan = _alan_denetcisi(sorunlar)
    ogr = kayit.get("ogrenci")
    if not isinstance(ogr, dict):
        return ["'ogrenci' bölümü yok."]
    for anahtar, etiket in AF_OGRENCI_ALANLARI + [("eski_no", "Eski Öğrenci No"),
                                                   ("yeni_no", "Yeni Öğrenci No")]:
        alan(ogr.get(anahtar), "Öğrenci bilgisi: %s (%s)" % (etiket, anahtar),
             anahtar in AF_BOS_OLABILIR)
    dersler = _ders_listesi(kayit, en_fazla, sorunlar)
    if dersler is None:
        return sorunlar
    for i, ders in enumerate(dersler, 1):
        if not isinstance(ders, dict):
            sorunlar.append("%d. ders bir JSON nesnesi olmalı" % i)
            continue
        for taraf, ad, alanlar in (("eski", "eski ders", AF_ESKI_ALANLARI),
                                   ("yeni", "yeni ders", AF_YENI_ALANLARI)):
            bilgi = ders.get(taraf)
            if not isinstance(bilgi, dict):
                sorunlar.append("%d. ders: %s bilgisi yok" % (i, ad))
                continue
            for a in alanlar:
                alan(bilgi.get(a), "%d. ders, %s: %s" % (i, ad, a),
                     taraf == "yeni" and a in AF_DERS_BOS_OLABILIR)
    imza = kayit.get("imza")
    if imza is not None:
        if not isinstance(imza, dict):
            sorunlar.append("'imza' bir JSON nesnesi olmalı")
        else:
            for a in ("ad", "unvan"):
                if imza.get(a) is not None and not isinstance(imza[a], str):
                    sorunlar.append("imza %s metin olmalı" % a)
    return sorunlar


def eksikleri_bul(kayit, en_fazla=VARSAYILAN_EN_FAZLA_DERS):
    """Eksik ve hatalı alanları Türkçe satırlar olarak döndürür."""
    if not isinstance(kayit, dict):
        return ["Kayıt bir JSON nesnesi ({...}) olmalı."]
    form = form_turu(kayit)
    if form not in FORMLAR:
        return ["Form türü geçersiz: %r (muafiyet | af)" % form]
    if form == "af":
        return af_eksikleri_bul(kayit, en_fazla)
    sorunlar = []
    ogr = kayit.get("ogrenci")
    if not isinstance(ogr, dict):
        return ["'ogrenci' bölümü yok."]

    alan = _alan_denetcisi(sorunlar)

    for anahtar, etiket in OGRENCI_ALANLARI:
        alan(ogr.get(anahtar), "Öğrenci bilgisi: %s (%s)" % (etiket, anahtar),
             anahtar in BOS_OLABILIR)
    tur = ogr.get("gecis_turu")
    if tur is None:
        sorunlar.append("Geçiş türü eksik (gecis_turu: yatay | dikey | yeni_kayit)")
    elif tur not in GECIS_TURLERI:
        sorunlar.append("Geçiş türü geçersiz: %r (yatay | dikey | yeni_kayit)" % tur)

    dersler = _ders_listesi(kayit, en_fazla, sorunlar)
    if dersler is None:
        return sorunlar
    for i, ders in enumerate(dersler, 1):
        if not isinstance(ders, dict):
            sorunlar.append("%d. ders bir JSON nesnesi olmalı" % i)
            continue
        alan(ders.get("universite_birim"), "%d. ders: üniversite ve birim adı" % i)
        for taraf, ad in (("onceki", "önceki üniversite"), ("meu", "MEÜ karşılığı")):
            bilgi = ders.get(taraf)
            if not isinstance(bilgi, dict):
                sorunlar.append("%d. ders: %s bilgisi yok" % (i, ad))
                continue
            for a in DERS_ALANLARI:
                alan(bilgi.get(a), "%d. ders, %s: %s" % (i, ad, a))
    komisyon = kayit.get("komisyon")
    if komisyon is not None:
        if not isinstance(komisyon, dict):
            sorunlar.append("'komisyon' bir JSON nesnesi olmalı")
        else:
            for a in ("baskan", "uye1", "uye2"):
                if komisyon.get(a) is not None and not isinstance(komisyon[a], str):
                    sorunlar.append("komisyon %s metin olmalı" % a)
    return sorunlar


# --------------------------------------------------------------- XML yardımcıları
def metin(el):
    return "".join(el.itertext())


KONTROL_KARAKTERI = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


def run_metni_yaz(run, deger):
    deger = KONTROL_KARAKTERI.sub("", deger)  # OCR artığı; XML'de geçersiz
    for t in run.findall(w("t")):
        run.remove(t)
    t = etree.SubElement(run, w("t"))
    t.text = deger
    if deger != deger.strip() or "  " in deger:
        t.set("{%s}space" % XML, "preserve")


def hucreye_yaz(tc, deger):
    """Hücrenin ilk paragrafındaki ilk run'a yazar. Run yoksa paragrafın
    biçimiyle (pPr/rPr) yeni bir run açar."""
    p = tc.find(w("p"))
    run = p.find(w("r"))
    if run is None:
        run = etree.SubElement(p, w("r"))
        ppr_rpr = p.find(w("pPr") + "/" + w("rPr"))
        if ppr_rpr is not None:
            rpr = copy.deepcopy(ppr_rpr)
            # Paragraf işaretine özgü öğeler run rPr'ında geçersizdir.
            for ad in ("ins", "del", "moveFrom", "moveTo", "rPrChange"):
                for el in rpr.findall(w(ad)):
                    rpr.remove(el)
            run.insert(0, rpr)
    run_metni_yaz(run, str(deger))


def bosluk_birlestir(yazi):
    return " ".join(yazi.split())


def kimlikleri_yenile(el, kullanilan):
    for p in el.iter():  # w:p ve w:tr ikisi de w14:paraId taşır
        for ad in ("paraId", "textId"):
            anahtar = "{%s}%s" % (W14, ad)
            if p.get(anahtar) is not None:
                while True:
                    yeni = "%08X" % random.randint(1, 0x7FFFFFFF)
                    if yeni not in kullanilan:
                        break
                kullanilan.add(yeni)
                p.set(anahtar, yeni)


# --------------------------------------------------------------- doldurma
def belgeyi_doldur(kok, kayit):
    ogr = kayit["ogrenci"]
    tablolar = kok.findall(".//" + w("tbl"))
    bilgi, ders_tablosu, imza = tablolar[0], tablolar[1], tablolar[2]

    # 1) Öğrenci bilgileri: etikete göre satırı bul, değer run'ına yaz.
    satirlar = bilgi.findall(w("tr"))
    for anahtar, etiket in OGRENCI_ALANLARI:
        for tr in satirlar:
            hucreler = tr.findall(w("tc"))
            if metin(hucreler[0]).strip() == etiket:
                runlar = hucreler[1].find(w("p")).findall(w("r"))
                run_metni_yaz(runlar[1], str(ogr[anahtar]))
                break
        else:
            raise RuntimeError("Şablonda etiket bulunamadı: " + etiket)

    # 2) Geçiş türü kutuları.
    kutular = bilgi.findall(".//" + w("checkBox"))
    if len(kutular) != 3:
        raise RuntimeError("Şablonda 3 onay kutusu bekleniyordu, %d bulundu." % len(kutular))
    for tur, kutu in zip(GECIS_TURLERI, kutular):
        isaret = "1" if ogr["gecis_turu"] == tur else "0"
        for ad in ("default", "checked"):
            el = kutu.find(w(ad))
            if el is not None:
                kutu.remove(el)
        etree.SubElement(kutu, w("default")).set(w("val"), isaret)

    # 3) Ders satırları: şablondaki tek model satırı çoğalt.
    govde = ders_tablosu.findall(w("tr"))[3:]
    model = govde[0]
    for tr in govde:
        ders_tablosu.remove(tr)
    kullanilan = set(kok.xpath("//@w14:paraId | //@w14:textId", namespaces={"w14": W14}))
    dersler = kayit["dersler"]
    satir_sayisi = max(EN_AZ_DERS_SATIRI, len(dersler) + 1)
    for i in range(satir_sayisi):
        tr = copy.deepcopy(model)
        kimlikleri_yenile(tr, kullanilan)
        if i < len(dersler):
            d = dersler[i]
            degerler = [d["universite_birim"]]
            degerler += [d["onceki"][a] for a in DERS_ALANLARI]
            degerler += [d["meu"][a] for a in DERS_ALANLARI]
            for tc, deger in zip(tr.findall(w("tc")), degerler):
                hucreye_yaz(tc, deger)
        ders_tablosu.append(tr)

    # 4) Komisyon adları (isteğe bağlı; verilmezse "Adı Soyadı" kalır).
    komisyon = kayit.get("komisyon") or {}
    ad_satiri = imza.findall(w("tr"))[1].findall(w("tc"))
    for tc, anahtar in zip(ad_satiri, ("baskan", "uye1", "uye2")):
        if komisyon.get(anahtar):
            hucreye_yaz(tc, komisyon[anahtar])


def af_belgeyi_doldur(kok, kayit):
    ogr = kayit["ogrenci"]
    bilgi, muaf_tablosu = kok.findall(".//" + w("tbl"))[:2]

    # 1) Öğrenci bilgileri: etikete göre satırı bul.
    degerler = {etiket: ogr[anahtar] for anahtar, etiket in AF_OGRENCI_ALANLARI}
    eski, yeni = ogr["eski_no"], ogr["yeni_no"]
    degerler[AF_NO_ETIKETI] = "%s / %s" % (eski, yeni) if (eski or yeni) else ""
    bulunan = set()
    for tr in bilgi.findall(w("tr")):
        hucreler = tr.findall(w("tc"))
        if len(hucreler) != 2:
            continue
        etiket = bosluk_birlestir(metin(hucreler[0]))
        if etiket in degerler:
            hucreye_yaz(hucreler[1], degerler[etiket])
            bulunan.add(etiket)
    eksik = set(degerler) - bulunan
    if eksik:
        raise RuntimeError("Şablonda etiket bulunamadı: " + ", ".join(sorted(eksik)))

    # 2) Muaf sayılan dersler. "Başarısız olduğu dersler" tablosu boş kalır
    #    (kullanıcı kararı).
    govde = muaf_tablosu.findall(w("tr"))[3:]
    dersler = kayit["dersler"]
    kullanilan = set(kok.xpath("//@w14:paraId | //@w14:textId", namespaces={"w14": W14}))
    while len(govde) < max(AF_EN_AZ_DERS_SATIRI, len(dersler)):
        tr = copy.deepcopy(govde[-1])
        kimlikleri_yenile(tr, kullanilan)
        govde[-1].addnext(tr)
        govde.append(tr)
    for tr, d in zip(govde, dersler):
        degerler = [d["eski"][a] for a in AF_ESKI_ALANLARI]
        degerler += [d["yeni"][a] for a in AF_YENI_ALANLARI]
        for tc, deger in zip(tr.findall(w("tc")), degerler):
            hucreye_yaz(tc, deger)

    # 3) İmza (isteğe bağlı): ad ve unvan şablondakinin yerine yazılır.
    imza = kayit.get("imza") or {}
    paragraflar = list(kok.iter(w("p")))
    for i, p in enumerate(paragraflar[:-1]):
        if "Anabilim Dalı Başkanı" in metin(paragraflar[i + 1]):
            if imza.get("ad"):
                run_metni_yaz(p.findall(w("r"))[-1], imza["ad"])
            if imza.get("unvan"):
                run_metni_yaz(paragraflar[i + 1].findall(w("r"))[-1], imza["unvan"])
            break
    else:
        if imza.get("ad") or imza.get("unvan"):
            raise RuntimeError("Şablonda imza paragrafı bulunamadı.")


def doldur(kayit, cikti, sablon=None):
    af = form_turu(kayit) == "af"
    if sablon is None:
        sablon = AF_SABLON if af else SABLON
    with zipfile.ZipFile(sablon) as zin:
        kok = etree.fromstring(zin.read("word/document.xml"))
        (af_belgeyi_doldur if af else belgeyi_doldur)(kok, kayit)
        yeni = etree.tostring(kok, xml_declaration=True, encoding="UTF-8", standalone=True)
        with zipfile.ZipFile(cikti, "w", zipfile.ZIP_DEFLATED) as zout:
            for bilgi in zin.infolist():  # sıra korunur: [Content_Types].xml önde
                veri = yeni if bilgi.filename == "word/document.xml" else zin.read(bilgi.filename)
                zout.writestr(bilgi, veri)


# --------------------------------------------------------------- not dönüşümü
def not_sayisi(deger):
    """'3,10' ya da '3.10' -> tam kesir. Virgülden sonra en fazla 2 hane."""
    yazi = str(deger).strip().replace(",", ".")
    if not re.fullmatch(r"\d+(\.\d{1,2})?", yazi):
        raise ValueError("Not sayısı anlaşılamadı (en fazla 2 ondalık hane): %r" % deger)
    return Fraction(yazi)


def yok_100luk(dortluk):
    """YÖK '4'lük Sistemdeki Notların 100'lük Sistemdeki Karşılıkları' tablosu.

    Tablo 1,00 = 30 ile 4,00 = 100 arasında doğrusaldır ve değer virgülden sonra
    iki haneye kesilir (yuvarlanmaz). Tablo 1,00'ın altını vermez.
    """
    d = not_sayisi(dortluk)
    if not Fraction(1) <= d <= Fraction(4):
        raise ValueError("YÖK tablosu yalnızca 1,00 ile 4,00 arasını kapsar.")
    deger = 30 + (d - 1) * Fraction(70, 3)
    kesik = Fraction(int(deger * 100), 100)
    return "%.2f" % float(kesik)


def yok_4luk(yuzluk):
    """100'lük notun 4'lük karşılığı: 100'lük değeri bu notu geçmeyen en büyük 4'lük değer.

    YÖK ayrı bir 100->4 tablosu yayımlamaz; bu, 4->100 tablosunun geriye okunmasıdır.
    """
    y = not_sayisi(yuzluk)
    if not 30 <= y <= 100:
        raise ValueError("YÖK tablosu yalnızca 30 ile 100 arasını kapsar.")
    en_iyi = None
    for yuz in range(100, 401):
        dortluk = "%d.%02d" % divmod(yuz, 100)
        if Fraction(yok_100luk(dortluk)) <= y:
            en_iyi = dortluk
    return en_iyi


# --------------------------------------------------------------- komut satırı
def kayit_oku(yol):
    with open(yol, encoding="utf-8") as f:
        return json.load(f)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    alt = ap.add_subparsers(dest="komut", required=True)
    k = alt.add_parser("kontrol")
    k.add_argument("kayit")
    k.add_argument("--en-fazla", type=int, default=VARSAYILAN_EN_FAZLA_DERS)
    d = alt.add_parser("doldur")
    d.add_argument("kayit")
    d.add_argument("-o", "--cikti", required=True)
    d.add_argument("--en-fazla", type=int, default=VARSAYILAN_EN_FAZLA_DERS)
    n = alt.add_parser("not")
    g = n.add_mutually_exclusive_group(required=True)
    g.add_argument("--dortluk")
    g.add_argument("--yuzluk")
    a = ap.parse_args(argv)

    if a.komut == "not":
        try:
            if a.dortluk:
                sonuc = "4'lük %s = 100'lük %s (YÖK tablosu)" % (a.dortluk, yok_100luk(a.dortluk))
            else:
                sonuc = "100'lük %s = 4'lük %s (YÖK tablosundan geriye okuma; kullanıcıya onaylat)" % (
                    a.yuzluk, yok_4luk(a.yuzluk))
        except ValueError as hata:
            print("HATA: %s" % hata)
            return 1
        print(sonuc)
        return 0

    try:
        kayit = kayit_oku(a.kayit)
    except (OSError, json.JSONDecodeError) as hata:
        print("HATA: kayıt okunamadı: %s" % hata)
        return 1
    for satir in rakamlari_tamamla(kayit):
        print("Rakam harf katsayısından yazıldı: " + satir)
    sorunlar = eksikleri_bul(kayit, a.en_fazla)
    if sorunlar:
        print("EKSİK / HATALI (%d):" % len(sorunlar))
        for s in sorunlar:
            print("- " + s)
        if a.komut == "doldur":
            print("Word dosyası yazılmadı. Eksikleri kullanıcıya sorup kaydı tamamlayın.")
        return 1
    if a.komut == "kontrol":
        print("Kayıt tam (%s formu): %d ders." % (form_turu(kayit), len(kayit["dersler"])))
        return 0
    doldur(kayit, a.cikti)
    print("Yazıldı: %s (%s formu, %d ders)" % (a.cikti, form_turu(kayit), len(kayit["dersler"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
