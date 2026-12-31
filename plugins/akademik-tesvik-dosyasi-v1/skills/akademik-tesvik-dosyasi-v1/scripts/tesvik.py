"""Kitap bölümü için akademik teşvik kanıtlarını numaralı ayrı PDF'ler olarak hazırlar.

  tesvik.py bul KITAP.pdf --baslik "Bölüm başlığı"   sayfa aralıklarını önerir
  tesvik.py kontrol KAYIT.json                       belgeleri denetler
  tesvik.py hazirla KAYIT.json                       denetler, sonra dosyaları klasöre yazar

Çıkış kodu: 0 tamam, 1 hata ya da eksik belge var, 2 yanlış kullanım ya da okunamayan dosya.
Gerekli paket: pymupdf
"""
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

try:
    import pymupdf
except ImportError:
    sys.exit("pymupdf bulunamadı. Kurmak için: python -m pip install pymupdf")

# Künye ve içindekiler kitabın başındadır; uzun ön bölümlü kitaplar için pay bırakıldı.
ON_SAYFA = 30
# Bundan uzun yayınevi belgeleri genellikle bütün alanların kitap listesini taşır.
UZUN_BELGE = 10
BOLUM_BASI = re.compile(r"^\s*(BÖLÜM|CHAPTER)\s+(\d+|[IVXL]+)\s*$", re.I | re.M)
ICINDEKILER = re.compile(r"^\s*(içindekiler|İÇİNDEKİLER|contents|table of contents)\s*$", re.I | re.M)
# Yayınevi şablonundan doldurulmadan kalan alanlar: %book_name%, {{ad}}, {ad}, [KİTAP ADI]
BOS_ALAN = re.compile(r"%\s*\w+\s*%|\{\{?\s*[\w .]+\s*\}?\}|\[[A-ZÇĞİÖŞÜ _]{4,}\]")
ZORUNLU = ("yazarlar", "bolum_basligi", "kitap_adi", "yil", "kitap_pdf", "sayfalar", "mektuplar", "yayinevi", "yayinevi_belgesi", "cikti")
MEKTUP = {"davet": ("1.2", "DAVET"), "kabul": ("1.3", "KABUL"), "sozlesme": ("1.4", "Sözleşme")}


class Hata(Exception):
    pass


def sade(metin):
    """Büyük/küçük harf, Türkçe karakter, boşluk ve noktalama farkını yok sayar."""
    metin = metin.replace("ı", "i").replace("İ", "i")
    metin = unicodedata.normalize("NFKD", metin).casefold()
    return "".join(c for c in metin if c.isalnum())


def buyuk(metin):
    return metin.replace("i", "İ").replace("ı", "I").upper()


def ac(yol):
    try:
        belge = pymupdf.open(yol)
    except Exception as e:
        raise Hata(f"PDF açılamadı: {yol} ({e})")
    if not belge.is_pdf or belge.needs_pass:
        raise Hata(f"PDF değil ya da parolalı: {yol}")
    return belge


def bul(yol, baslik):
    metinler = [s.get_text() for s in ac(yol)]
    aranan = sade(baslik)
    if not aranan:
        raise Hata("Bölüm başlığı boş.")
    on = metinler[:ON_SAYFA]
    uyari = []

    kunye = next((i for i, m in enumerate(on) if "ISBN" in m.upper()), None)
    icindekiler = next((i for i, m in enumerate(on) if ICINDEKILER.search(m)), None)
    # Başlık içindekilerde de geçer; bölüm, "BÖLÜM n" satırı olan sayfada başlar.
    baslar = [i for i, m in enumerate(metinler) if BOLUM_BASI.search(m) and i != icindekiler]
    ilk = next((i for i in baslar if aranan in sade(metinler[i])), None)
    son = None
    if ilk is None:
        uyari.append("Bölümün ilk sayfası bulunamadı; sayfaları elle belirle.")
    else:
        son = next((i for i in baslar if i > ilk), len(metinler)) - 1
        while son > ilk and not metinler[son].strip():
            son -= 1
        if ilk == baslar[-1]:
            uyari.append("Bu, kitabın son bölümü; bitiş sayfasını elle doğrula (dizin ya da arka kapak girmiş olabilir).")

    ic_sayfalar = []
    if icindekiler is None:
        uyari.append("İçindekiler bulunamadı.")
    else:
        sinir = min(baslar[0] if baslar else len(metinler), icindekiler + 6)
        ic_sayfalar = [icindekiler]
        if aranan not in sade(metinler[icindekiler]):
            devam = next((i for i in range(icindekiler + 1, sinir)
                          if aranan in sade("".join(metinler[icindekiler:i + 1]))), None)
            if devam is None:
                uyari.append("Bölüm başlığı içindekilerde bulunamadı.")
            else:
                ic_sayfalar = list(range(icindekiler, devam + 1))
    if kunye is None:
        uyari.append("Künye (ISBN sayfası) bulunamadı.")

    return {
        "sayfalar": {
            "kapak": [1],
            "kunye": [] if kunye is None else [kunye + 1],
            "icindekiler": [i + 1 for i in ic_sayfalar],
            "bolum": [] if ilk is None else [ilk + 1, son + 1],
        },
        "uyarilar": uyari,
    }


def kayit_oku(yol):
    yol = Path(yol)
    try:
        k = json.loads(yol.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as e:
        raise Hata(f"Kayıt okunamadı: {e}")
    # Mektup listesi boş olabilir; hangilerinin eksik olduğunu denetle() söyler.
    eksik = [a for a in ZORUNLU if not k.get(a) and not (a == "mektuplar" and k.get(a) == [])]
    if eksik:
        raise Hata("Kayıtta eksik alan: " + ", ".join(eksik))
    if not isinstance(k["yazarlar"], list):
        raise Hata("yazarlar bir liste olmalı.")
    for m in k["mektuplar"]:
        if m.get("tur") not in MEKTUP or not m.get("dosya"):
            raise Hata("Her mektupta dosya ve tur (davet, kabul, sozlesme) olmalı.")
        if m["tur"] != "sozlesme" and m.get("yazar") not in k["yazarlar"]:
            raise Hata(f"{m['dosya']}: yazar alanı yazarlar listesindeki bir adla aynı olmalı.")
    k["_kok"] = yol.resolve().parent
    return k


def sayfa_listesi(k, ad):
    s = k["sayfalar"].get(ad) or []
    if ad == "bolum":
        if len(s) != 2 or s[0] > s[1]:
            raise Hata("sayfalar.bolum [ilk, son] biçiminde olmalı.")
        return list(range(s[0], s[1] + 1)) if k.get("tam_bolum") else [s[0]]
    if not s:
        raise Hata(f"sayfalar.{ad} boş.")
    return s


def yayinevi_sayfalari(k, belge):
    s = k.get("yayinevi_sayfalari") or list(range(1, len(belge) + 1))
    if min(s) < 1 or max(s) > len(belge):
        raise Hata(f"yayinevi_sayfalari: belgede {len(belge)} sayfa var.")
    return s


def denetle(k):
    """hatalar dosya yazmayı durdurur; eksikler bildirilir, eldeki belgeler yine yazılır."""
    hatalar, eksikler, uyarilar = [], [], []
    kitap = ac(k["_kok"] / k["kitap_pdf"])

    def metin(ad):
        sayfalar = sayfa_listesi(k, ad)
        if min(sayfalar) < 1 or max(sayfalar) > len(kitap):
            raise Hata(f"sayfalar.{ad}: kitapta {len(kitap)} sayfa var.")
        return "".join(kitap[i - 1].get_text() for i in sayfalar)

    metin("kapak")  # Kapak çoğu zaman resimdir; yalnızca sayfanın varlığı denetlenir.
    kunye, icindekiler, bolum = metin("kunye"), metin("icindekiler"), metin("bolum")
    baslik, kitap_adi = sade(k["bolum_basligi"]), sade(k["kitap_adi"])

    if str(k["yil"]) not in kunye:
        hatalar.append(f"Künyede {k['yil']} yazmıyor.")
    if "ISBN" not in kunye.upper():
        hatalar.append("Künyede ISBN yok.")
    if kitap_adi not in sade(kunye):
        hatalar.append("Künyedeki kitap adı kayıttakiyle aynı değil.")
    for ad, m in (("İçindekiler", icindekiler), ("Bölüm", bolum)):
        if baslik not in sade(m):
            hatalar.append(f"{ad} sayfalarında bölüm başlığı yok.")
        for yazar in k["yazarlar"]:
            if sade(yazar) not in sade(m):
                hatalar.append(f"{ad} sayfalarında {yazar} adı yok.")

    for m in k["mektuplar"]:
        t = "".join(s.get_text() for s in ac(k["_kok"] / m["dosya"]))
        ad = f"{m['tur']} belgesi ({Path(m['dosya']).name})"
        if not t.strip():
            uyarilar.append(f"{ad}: metin okunamadı (taranmış olabilir), gözle denetle.")
            continue
        bos = sorted(set(BOS_ALAN.findall(t)))
        if bos:
            hatalar.append(f"{ad}: doldurulmamış alan var: {', '.join(bos)}")
        if m.get("yazar") and sade(m["yazar"]) not in sade(t):
            hatalar.append(f"{ad}: {m['yazar']} adına değil.")
        if m["tur"] == "sozlesme":
            # Sözleşme başvuru sırasında yapılır; kitap adı henüz belli değildir, bölüm adı yazar.
            if baslik not in sade(t):
                hatalar.append(f"{ad}: bölüm başlığı yok, başka bölümün sözleşmesi olabilir.")
            continue
        if not bos and kitap_adi not in sade(t):
            hatalar.append(f"{ad}: kitap adı yok ya da farklı.")
        if baslik not in sade(t):
            uyarilar.append(f"{ad}: bölüm başlığı geçmiyor.")

    eldeki = {(m["tur"], m.get("yazar")) for m in k["mektuplar"]}
    for yazar in k["yazarlar"]:
        for tur in ("davet", "kabul"):
            if (tur, yazar) not in eldeki:
                eksikler.append(f"{yazar} adına {tur} mektubu yok.")

    belge = ac(k["_kok"] / k["yayinevi_belgesi"])
    sayi = len(yayinevi_sayfalari(k, belge))
    if not k.get("yayinevi_sayfalari") and sayi > UZUN_BELGE:
        uyarilar.append(f"Yayınevi belgesi {sayi} sayfa; yayinevi_sayfalari ile yalnızca yazıyı ve ilgili alanın listesini seç.")
    return hatalar, eksikler, uyarilar


def hazirla(k):
    hedef = k["_kok"] / k["cikti"]
    hedef.mkdir(parents=True, exist_ok=True)
    yazilan = []

    def yaz(ad, kaynak, sayfalar):
        cikti = pymupdf.open()
        for i in sayfalar:
            cikti.insert_pdf(kaynak, from_page=i - 1, to_page=i - 1)
        ad = re.sub(r'[<>:"/\\|?*]', "", ad) + ".pdf"
        if ad in [a for a, _ in yazilan]:
            raise Hata(f"Aynı adla iki belge var: {ad}")
        try:
            cikti.save(hedef / ad, garbage=4, deflate=True)
        except Exception as e:
            raise Hata(f"Yazılamadı: {hedef / ad} ({e}). Yol çok uzun ya da dosya açık olabilir.")
        yazilan.append((ad, len(cikti)))

    kitap = ac(k["_kok"] / k["kitap_pdf"])
    yaz("1.1 Kapak Sayfası", kitap, sayfa_listesi(k, "kapak"))
    for m in k["mektuplar"]:
        no, ad = MEKTUP[m["tur"]]
        d = ac(k["_kok"] / m["dosya"])
        yaz(f"{no} {buyuk(m['yazar'])} {ad}" if m.get("yazar") else f"{no} {ad}", d, range(1, len(d) + 1))
    yaz("1.5 ISBN", kitap, sayfa_listesi(k, "kunye") + sayfa_listesi(k, "icindekiler"))
    yaz("1.6 Kitap Bölümü", kitap, sayfa_listesi(k, "bolum"))
    d = ac(k["_kok"] / k["yayinevi_belgesi"])
    yaz(f"1.7 {k['yayinevi']} Uluslararası Yayınevi Belgesi", d, yayinevi_sayfalari(k, d))
    return hedef, sorted(yazilan)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Kitap bölümü teşvik dosyası")
    alt = p.add_subparsers(dest="komut", required=True)
    b = alt.add_parser("bul")
    b.add_argument("kitap")
    b.add_argument("--baslik", required=True)
    for ad in ("kontrol", "hazirla"):
        alt.add_parser(ad).add_argument("kayit")
    a = p.parse_args()
    try:
        if a.komut == "bul":
            print(json.dumps(bul(a.kitap, a.baslik), ensure_ascii=False, indent=2))
            return 0
        k = kayit_oku(a.kayit)
        hatalar, eksikler, uyarilar = denetle(k)
        for etiket, liste in (("HATA", hatalar), ("EKSİK", eksikler), ("UYARI", uyarilar)):
            for satir in liste:
                print(f"{etiket}: {satir}")
        if hatalar:
            print("Hata var, dosya yazılmadı.")
            return 1
        if a.komut == "hazirla":
            hedef, yazilan = hazirla(k)
            print(f"Yazıldı: {hedef}")
            for ad, sayi in yazilan:
                print(f"  {ad} ({sayi} s.)")
        print("Eksik belge var, başvuru tamam değil." if eksikler else "Belgeler tam.")
        return 1 if eksikler else 0
    except Hata as e:
        print("HATA:", e)
        return 2


if __name__ == "__main__":
    sys.exit(main())
