"""Uydurma listelerle uçtan uca deneme: gozetmenlik.py + kontrol.py. Çalıştır: python test_gozetmenlik.py

Her satır: deneme adı, beklenen kontrol sonucu, beklenen görev sayısı, listenin satırları.
"""
import datetime as dt
import json
import os
import subprocess
import sys
import tempfile

import openpyxl
from openpyxl.comments import Comment
from openpyxl.styles import Font

BURASI = os.path.dirname(os.path.abspath(__file__))
KLASOR = tempfile.mkdtemp()
LISTE, SONUC = os.path.join(KLASOR, "liste.xlsx"), os.path.join(KLASOR, "sonuc.xlsx")
TAMAM, SOR, HATA = "TAMAM", "SORULACAK VAR", "HATA"
kalan = []


def calistir(betik, *secenek):
    r = subprocess.run([sys.executable, "-B", os.path.join(BURASI, betik), *secenek],
                       capture_output=True, encoding="utf8")
    return json.loads(r.stdout) if r.stdout.startswith("{") else {"cokme": r.stderr[-400:]}


def yaz(sayfalar, stil=None):
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for ad, satirlar in sayfalar.items():
        ws = wb.create_sheet(ad)
        for s in satirlar:
            ws.append(s)
    if stil:
        stil(wb.worksheets[0])
    wb.save(LISTE)


def dene(ad, durum, gorev, satirlar, kisi="Ece", ek=(), sayfa=None, sayfalar=None, stil=None, icinde="", boz=None):
    yaz({"S": satirlar, **(sayfalar or {})}, stil)
    ortak = [x for k in ([kisi] if isinstance(kisi, str) else kisi) for x in ("--ad", k)]
    ortak += ["--sayfa", sayfa] if sayfa else []
    x = calistir("gozetmenlik.py", "olustur", LISTE, *ortak, *ek, "--kaldir", "hepsi",
                 "--cikti", SONUC, "--uzerine-yaz")
    if boz and "cokme" not in x:
        wb = openpyxl.load_workbook(SONUC)
        boz(wb.worksheets[0])
        wb.save(SONUC)
    y = x if "cokme" in x else calistir("kontrol.py", LISTE, SONUC, *ortak)
    if "cokme" in y or (y["durum"], x["gorev"]) != (durum, gorev) or icinde not in json.dumps([x, y], ensure_ascii=False):
        kalan.append(ad)
        print("BAŞARISIZ", ad, json.dumps([x, y], ensure_ascii=False, indent=1))


P, S = dt.datetime(2027, 1, 11), dt.datetime(2027, 1, 12)  # pazartesi, salı
B = ["Ders", "Tarih", "Saat", "Derslik", "Gözetmen"]
# Sistemden alınan listelerin başlık düzeni
G = ["Şb._2074", "Ders Kodu_2074", "Ders Adı_2074", "Program_2074", "Öğretim Elemanı_2074", "SINAV",
     "Tarih", "Saat", "DERSLİK", "GÖZETMEN"]


def satir(tarih=P, saat="09.00", derslik="A1", goz="Ece-Can", ders="Ders A", hoca="Dr. Su Ak", tur="SINAV"):
    return [1, 101, ders, "Bölüm X", hoca, tur, tarih, saat, derslik, goz]


# Temel düzen
dene("şubeler birleşir", TAMAM, 1, [G, satir(), satir()])
dene("ayrı görevler", TAMAM, 3, [G, satir(), satir(S), satir(derslik="A2", goz="Ece")], icinde="09:00 A2")
dene("Alt+Enter", TAMAM, 1, [B, ["MAT101\nMatematik", P, "9:00", "A1", "Ece"], ["FİZ101\nFizik", P, "9:00", "A1", "Ece"]])
dene("hocası yazılmamış satır", TAMAM, 1, [G, satir(), satir(hoca=None)])
dene("derslik boş", SOR, 1, [B, ["B", P, "9:00", None, "Ece"]], icinde="derslik boş")
dene("derslik boşluğu", TAMAM, 1, [G, satir(derslik="AMFİ 1"), satir(derslik="AMFİ1")])
dene("benzer derslikler", TAMAM, 2, [G, satir(derslik="D1-2"), satir(derslik="D12")])

# Tarih ve saat
dene("saat biçimleri", TAMAM, 5, [B, ["A", P, "9.00", "A1", "Ece"], ["A", P, 0.5, "A1", "Ece"], ["A", P, 13.2, "A1", "Ece"],
                                 ["A", P, dt.time(15), "A1", "Ece"], ["A", P, "17:00-18.30", "A1", "Ece"]])
dene("tarih biçimleri", TAMAM, 4, [B, *[["A", t, "9.00", "A1", "Ece"] for t in (
    "11.01.2027", "12/01/27", "13 Ocak 2027 Çarşamba", "14;01;2027")]])
dene("tarih ve saat aynı hücrede", TAMAM, 2, [["Ders", "Tarih ve Saat", "Derslik", "Gözetmen"],
     ["A", "11.01.2027 09:00", "A1", "Ece"], ["B", dt.datetime(2027, 1, 11, 13, 30), "A1", "Ece"]])
dene("hücrede iki tarih", SOR, 1, [B, ["A", "11.01.2027 / 12.01.2027", "9.00", "A1", "Ece"]])
dene("hücrede iki oturum", TAMAM, 1, [B, ["A", P, "09:00-10:00, 11:00-12:00", "A1", "Ece"]])
dene("ders saati ve sınav saati", TAMAM, 1, [["Ders", "Saat", "Tarih", "Sınav Saati", "Derslik", "Gözetmen"],
                                             ["A", 3, P, "13:00", "A1", "Ece"]])
dene("kontenjan tarihe dönmüş", TAMAM, 1, [["KO/DO", *G], [dt.datetime(2026, 12, 12), *satir()]])
dene("yılsız", SOR, 2, [B, ["A", "28 Aralık Pazartesi", "9:00", "A1", "Ece"], ["B", "04.01", "9:00", "A1", "Ece"]],
     ek=["--yil", "2026-2027"], icinde="2026, 2027 kabul edildi")
dene("gün uymuyor", HATA, 1, [["Gün", *B], ["Salı", "A", P, "9:00", "A1", "Ece"]])
dene("uzun oturumla çakışma", TAMAM, 3, [G, satir(saat="09.00-17.00"), satir(saat="13.00", derslik="A2"),
                                         satir(saat="17.00", derslik="A3")], icinde="09:00-17:00 A1 Ders A | 13:00 A2 Ders A\"")

# Adlar
dene("unvan ve VE", TAMAM, 2, [B, ["A", P, "9:00", "A1", "Arş. Gör. Dr. ECE KAYA VE CAN"], ["B", S, "9:00", "A1", "Ece Kaya"]], "Arş. Gör. Ece Kaya")
dene("Aras addır", TAMAM, 2, [B, ["A", P, "9:00", "A1", "Deniz Aras-Can"], ["B", S, "9:00", "A1", "Arş. Gör. Deniz Aras"]], "Deniz Aras")
dene("adın parçası", SOR, 1, [B, ["A", P, "9:00", "A1", "Ece Kaya"], ["B", S, "9:00", "A1", "E. Kaya"]], "Ece Kaya", icinde="e kaya")
dene("aynı adlı başkası", SOR, 1, [G, satir(), satir(S, goz="Ece Demir")], icinde="Ece Demir")
dene("yazım hatası", SOR, 1, [G, satir(goz="Derya"), satir(S, goz="Deyra")], "Derya", icinde="deyra")
dene("parantezli not", TAMAM, 2, [G, satir(goz="Ece (kağıtlar bende)"), satir(S, goz="Can-Ece (D1-D2) + Su")], icinde="not var")
dene("ad parantez içinde", SOR, 1, [G, satir(), satir(S, goz="Can + Su hoca (D1- Ece)")], icinde="farklı bir yazım")
dene("yedek", SOR, 1, [G, satir(goz="Ece (yedek)")], icinde="yedek")
dene("ikinci gözetmen sütunu", TAMAM, 2, [[*B, "2. Gözetmen"], ["A", P, "9:00", "A1", "Ece", "Can"], ["B", S, "9:00", "A1", "Can", "Ece"]])
dene("tanınmayan gözetmen sütunu", SOR, 1, [[*B, "Görevli Öğretim Elemanı"], ["A", P, "9:00", "A1", "Ece", None], ["B", S, "9:00", "A1", "Can", "Ece"]])
dene("dersin hocası", TAMAM, 1, [G, satir(), satir(S, goz="Can", hoca="Dr. Ece Su")], icinde="Öğretim Elemanı_2074")
dene("alt satırda gözetmen boş", SOR, 1, [G, satir(), satir(derslik="A2", goz=None)], icinde="Size ait olabilir")

# Satırdaki işaretler
dene("üstü çizili", SOR, 1, [G, satir()], icinde="üstü çizili", stil=lambda w: setattr(w["J2"], "font", Font(strike=True)))
dene("hücre notu", TAMAM, 1, [G, satir()], icinde="hücre notu", stil=lambda w: setattr(w["J2"], "comment", Comment("saat değişebilir", "x")))
dene("ödev", SOR, 1, [G, satir(tur="ÖDEV")], icinde="ödev")
dene("formül", SOR, 1, [B, ["A", P, "9:00", "A1", "Ece"], ["B", S, "9:00", "A1", '="Ec"&"e"']], icinde="formül")

# Birden çok tablo ve sayfa
IKINCI = ["S.No", "Ders Kodu", "Ders Adı", "Öğretim Elemanı", "Sınav Tarihi", "Sınav Saati", "Sınav Yeri(Derslik)",
          "Sınav Tarihi2", "Sınav Saati3", "Gözetmen"]
dene("alta eklenen tablo", TAMAM, 2, [G, satir(), [], IKINCI, [1, "9001", "Ders O", "Dr. Su", S, "13.40", "Salon 1", S, "13.40", "Ece"]])
dene("alttaki tabloda çelişen tarih", SOR, 2, [G, satir(), [], IKINCI, [1, "9001", "Ders O", "Dr. Su", S, "13.40", "Salon 1", P, "13.40", "Ece"]])
dene("yan yana iki tablo", SOR, 1, [B + B, ["A", P, "9.00", "A1", "Can", "B", S, "11.00", "A2", "Ece"]], icinde="birden çok tarih")
dene("yinelenen başlık", TAMAM, 3, [G, satir(), G, satir(S), ["BÖLÜM Y", *[None] * 5, *G[6:]], satir(saat="13.00")])
dene("ders adında tarih", TAMAM, 2, [G, satir(), satir(None, None, None, "Gözetmen İstenmedi", "Sanat Tarihi", "Dr. Öğretim Üyesi Su"), satir(S)])
dene("aynı kopya sayfa", TAMAM, 2, [G, satir(), satir(S)], sayfa="S", sayfalar={"Ece": [G, satir(), satir(S)]})
dene("farklı kopya sayfa", SOR, 1, [G, satir()], sayfa="S", sayfalar={"Ece": [G, satir(), satir(S)]}, icinde="Ece sayfasında")
dene("sayfa seçilmemiş", TAMAM, 2, [G, satir()], sayfalar={"Devam": [G, satir(S)]}, icinde="birden çok sayfadan")
dene("başlıksız liste", SOR, 2, [satir(), satir(S)], icinde="Ders sütunu yok",
     ek=[x for r in ("gozetmen=J", "tarih=G", "saat=H", "derslik=I") for x in ("--sutun", r)])

# Sonucun bozulduğu durumlar yakalanmalı
IKI = [G, satir(), satir(S, "13.00", "A2", ders="Ders B")]
for ad, boz in {
    "görev silinmiş": lambda w: w.delete_rows(2),
    "saat değişmiş": lambda w: setattr(w["C2"], "value", dt.time(10)),
    "tarih kaymış": lambda w: setattr(w["A2"], "value", P + dt.timedelta(7)),
    "derslik değişmiş": lambda w: setattr(w["D2"], "value", "A9"),
    "ders değişmiş": lambda w: setattr(w["E2"], "value", "Ders Z"),
    "gözetmen eksilmiş": lambda w: setattr(w["H2"], "value", "Ece"),
    "uydurma görev": lambda w: w.append([S, "Salı", dt.time(16), "A1", "Ders C", "Bölüm X", "Dr. Su Ak", "Ece"]),
}.items():
    dene(ad, HATA, 2, IKI, boz=boz)

# Kişinin geçtiği sayfalar ve ana liste
yaz({"Tüm": [G, satir(), satir(S), satir(goz="Can-Ali")], "ECE": [G, satir()]})
if calistir("gozetmenlik.py", "incele", LISTE, "--kisi", "Ece")["kisi"]["ana_liste_gorunen_sayfa"] != "Tüm":
    kalan.append("ana liste")

print("BAŞARISIZ: " + ", ".join(kalan) if kalan else "Bütün denemeler geçti.")
sys.exit(bool(kalan))
