"""Uydurma bir kitapla tesvik.py'yi dener. Çalıştır: python test_tesvik.py"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pymupdf

BETIK = Path(__file__).with_name("tesvik.py")
BASLIK = "Öğretimde Işık: İlk Çerçeve"


def pdf(yol, sayfalar):
    d = pymupdf.open()
    for s in sayfalar:
        sayfa = d.new_page()
        if s:
            sayfa.insert_htmlbox(pymupdf.Rect(50, 50, 550, 780), "".join(f"<p>{x}</p>" for x in s.split("\n")))
    d.save(yol)


def mektup(tur, yazar, dosya):
    return {"tur": tur, "yazar": yazar, "dosya": dosya}


class Deneme(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.k = Path(self._t.name)
        pdf(self.k / "kitap.pdf", [
            "", "Örnek Kitap\nISBN: 978-000\n2026", "İÇİNDEKİLER\nBaşka Konu 1\nÖĞRETİMDE IŞIK: İLK ÇERÇEVE 3\nAYŞE YILMAZ, ALİ IŞIK",
            "BÖLÜM 1\nBaşka Konu\nAli Kaya", "devam",
            "BÖLÜM 2\nÖĞRETİMDE IŞIK:\nİLK ÇERÇEVE\nAYŞE YILMAZ\nALİ IŞIK", "metin", "",
            "BÖLÜM 3\nSon Konu"])
        pdf(self.k / "davet.pdf", ["Ayşe Yılmaz\nÖrnek Kitap adlı kitaba davetlisiniz"])
        pdf(self.k / "kabul.pdf", [f"Ayşe Yılmaz\n{BASLIK} bölümü Örnek Kitap için kabul edildi"])
        pdf(self.k / "davet2.pdf", ["Ali Işık\nÖrnek Kitap adlı kitaba davetlisiniz"])
        pdf(self.k / "kabul2.pdf", [f"Ali Işık\n{BASLIK} bölümü Örnek Kitap için kabul edildi"])
        pdf(self.k / "bos.pdf", ["Ayşe Yılmaz\n%book_name% adlı kitaba davetlisiniz"])
        pdf(self.k / "belge.pdf", ["Uluslararası yayınevi belgesi"])

    def tearDown(self):
        self._t.cleanup()

    def calistir(self, *a):
        s = subprocess.run([sys.executable, str(BETIK), *map(str, a)], capture_output=True, text=True, encoding="utf-8")
        return s.returncode, s.stdout

    def kayit(self, **degisen):
        k = {"yazarlar": ["Ayşe Yılmaz", "Ali Işık"], "bolum_basligi": BASLIK, "kitap_adi": "Örnek Kitap", "yil": 2026,
             "kitap_pdf": "kitap.pdf",
             "sayfalar": {"kapak": [1], "kunye": [2], "icindekiler": [3], "bolum": [6, 7]},
             "mektuplar": [mektup("davet", "Ayşe Yılmaz", "davet.pdf"), mektup("kabul", "Ayşe Yılmaz", "kabul.pdf"),
                           mektup("davet", "Ali Işık", "davet2.pdf"), mektup("kabul", "Ali Işık", "kabul2.pdf")],
             "yayinevi": "Örnek", "yayinevi_belgesi": "belge.pdf", "cikti": "sonuc", **degisen}
        y = self.k / "kayit.json"
        y.write_text(json.dumps(k, ensure_ascii=False), encoding="utf-8")
        return y

    def dosyalar(self):
        return {p.name: len(pymupdf.open(p)) for p in (self.k / "sonuc").glob("*.pdf")}

    def test_sayfalari_bulur_ve_bos_sayfayi_atar(self):
        kod, c = self.calistir("bul", self.k / "kitap.pdf", "--baslik", BASLIK)
        self.assertEqual(kod, 0)
        self.assertEqual(json.loads(c)["sayfalar"], {"kapak": [1], "kunye": [2], "icindekiler": [3], "bolum": [6, 7]})

    def test_olmayan_baslikta_uyarir(self):
        _, c = self.calistir("bul", self.k / "kitap.pdf", "--baslik", "Yok Böyle Bölüm")
        self.assertEqual(json.loads(c)["sayfalar"]["bolum"], [])
        self.assertTrue(json.loads(c)["uyarilar"])

    def test_numarali_ayri_dosyalar_yazar(self):
        kod, c = self.calistir("hazirla", self.kayit())
        self.assertEqual(kod, 0, c)
        self.assertEqual(self.dosyalar(), {
            "1.1 Kapak Sayfası.pdf": 1, "1.2 AYŞE YILMAZ DAVET.pdf": 1, "1.2 ALİ IŞIK DAVET.pdf": 1,
            "1.3 AYŞE YILMAZ KABUL.pdf": 1, "1.3 ALİ IŞIK KABUL.pdf": 1, "1.5 ISBN.pdf": 2,
            "1.6 Kitap Bölümü.pdf": 1, "1.7 Örnek Uluslararası Yayınevi Belgesi.pdf": 1})

    def test_ortak_yazarin_mektubu_eksikse_soyler_ama_kalani_yazar(self):
        kod, c = self.calistir("hazirla", self.kayit(mektuplar=[
            mektup("davet", "Ayşe Yılmaz", "davet.pdf"), mektup("kabul", "Ayşe Yılmaz", "kabul.pdf")]))
        self.assertEqual(kod, 1)
        self.assertIn("EKSİK: Ali Işık adına davet mektubu yok.", c)
        self.assertIn("EKSİK: Ali Işık adına kabul mektubu yok.", c)
        self.assertEqual(len(self.dosyalar()), 6)

    def test_hic_mektup_yokken_kalani_yazar(self):
        kod, c = self.calistir("hazirla", self.kayit(mektuplar=[]))
        self.assertEqual((kod, c.count("EKSİK:"), len(self.dosyalar())), (1, 4, 4))

    def test_baskasinin_mektubunu_yakalar(self):
        kod, c = self.calistir("hazirla", self.kayit(mektuplar=[mektup("davet", "Ali Işık", "davet.pdf")]))
        self.assertEqual(kod, 1)
        self.assertIn("Ali Işık adına değil", c)
        self.assertFalse((self.k / "sonuc").exists())

    def test_sozlesme_ve_tam_bolum(self):
        pdf(self.k / "uzun.pdf", [f"liste {i}" for i in range(1, 13)])
        pdf(self.k / "sozlesme.pdf", [f"Bölümün adı: {BASLIK}"])
        y = self.kayit(tam_bolum=True, yayinevi_belgesi="uzun.pdf", yayinevi_sayfalari=[1, 5])
        k = json.loads(y.read_text(encoding="utf-8"))
        k["mektuplar"].append({"tur": "sozlesme", "dosya": "sozlesme.pdf"})
        y.write_text(json.dumps(k), encoding="utf-8")
        kod, c = self.calistir("hazirla", y)
        self.assertEqual(kod, 0, c)
        self.assertNotIn("UYARI: Yayınevi", c)
        d = self.dosyalar()
        self.assertEqual((d["1.4 Sözleşme.pdf"], d["1.6 Kitap Bölümü.pdf"], d["1.7 Örnek Uluslararası Yayınevi Belgesi.pdf"]), (1, 2, 2))

    def test_baska_bolumun_sozlesmesini_yakalar(self):
        pdf(self.k / "sozlesme.pdf", ["Bölümün adı: Başka Konu"])
        _, c = self.calistir("kontrol", self.kayit(mektuplar=[{"tur": "sozlesme", "dosya": "sozlesme.pdf"}]))
        self.assertIn("başka bölümün sözleşmesi", c)

    def test_uzun_yayinevi_belgesinde_uyarir(self):
        pdf(self.k / "uzun.pdf", ["liste"] * 12)
        _, c = self.calistir("kontrol", self.kayit(yayinevi_belgesi="uzun.pdf"))
        self.assertIn("Yayınevi belgesi 12 sayfa", c)

    def test_bos_mektupta_durur(self):
        kod, c = self.calistir("hazirla", self.kayit(mektuplar=[mektup("davet", "Ayşe Yılmaz", "bos.pdf")]))
        self.assertEqual(kod, 1)
        self.assertIn("%book_name%", c)
        self.assertFalse((self.k / "sonuc").exists())

    def test_yanlis_yilda_durur(self):
        kod, c = self.calistir("kontrol", self.kayit(yil=2025))
        self.assertEqual(kod, 1)
        self.assertIn("2025", c)

    def test_eksik_alan(self):
        kod, c = self.calistir("kontrol", self.kayit(kitap_adi=""))
        self.assertEqual(kod, 2)
        self.assertIn("kitap_adi", c)


if __name__ == "__main__":
    unittest.main()
