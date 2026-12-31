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


class Deneme(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.k = Path(self._t.name)
        pdf(self.k / "kitap.pdf", [
            "", "Örnek Kitap\nISBN: 978-000\n2026", "İÇİNDEKİLER\nBaşka Konu 1\nÖĞRETİMDE IŞIK: İLK ÇERÇEVE 3\nAYŞE YILMAZ",
            "BÖLÜM 1\nBaşka Konu\nAli Kaya", "devam",
            "BÖLÜM 2\nÖĞRETİMDE IŞIK:\nİLK ÇERÇEVE\nAYŞE YILMAZ", "metin", "",
            "BÖLÜM 3\nSon Konu"])
        pdf(self.k / "davet.pdf", ["Ayşe Yılmaz\nÖrnek Kitap adlı kitaba davetlisiniz"])
        pdf(self.k / "kabul.pdf", [f"Ayşe Yılmaz\n{BASLIK} bölümü Örnek Kitap için kabul edildi"])
        pdf(self.k / "bos.pdf", ["Ayşe Yılmaz\n%book_name% adlı kitaba davetlisiniz"])
        pdf(self.k / "belge.pdf", ["Uluslararası yayınevi belgesi"])

    def tearDown(self):
        self._t.cleanup()

    def calistir(self, *a):
        s = subprocess.run([sys.executable, str(BETIK), *map(str, a)], capture_output=True, text=True, encoding="utf-8")
        return s.returncode, s.stdout

    def kayit(self, **degisen):
        k = {"yazar": "Ayşe Yılmaz", "bolum_basligi": BASLIK, "kitap_adi": "Örnek Kitap", "yil": 2026,
             "kitap_pdf": "kitap.pdf",
             "sayfalar": {"kapak": [1], "kunye": [2], "icindekiler": [3], "bolum": [6, 7]},
             "mektuplar": [{"tur": "kabul", "dosya": "kabul.pdf"}, {"tur": "davet", "dosya": "davet.pdf"}],
             "yayinevi_belgesi": "belge.pdf", "cikti": "sonuc.pdf", **degisen}
        y = self.k / "kayit.json"
        y.write_text(json.dumps(k, ensure_ascii=False), encoding="utf-8")
        return y

    def test_sayfalari_bulur_ve_bos_sayfayi_atar(self):
        kod, c = self.calistir("bul", self.k / "kitap.pdf", "--baslik", BASLIK)
        self.assertEqual(kod, 0)
        self.assertEqual(json.loads(c)["sayfalar"], {"kapak": [1], "kunye": [2], "icindekiler": [3], "bolum": [6, 7]})

    def test_olmayan_baslikta_uyarir(self):
        _, c = self.calistir("bul", self.k / "kitap.pdf", "--baslik", "Yok Böyle Bölüm")
        self.assertEqual(json.loads(c)["sayfalar"]["bolum"], [])
        self.assertTrue(json.loads(c)["uyarilar"])

    def test_sirayla_birlestirir(self):
        kod, c = self.calistir("birlestir", self.kayit())
        self.assertEqual(kod, 0, c)
        with pymupdf.open(self.k / "sonuc.pdf") as d:
            self.assertEqual([x[1:] for x in d.get_toc()], [["Kapak", 1], ["Künye", 2], ["İçindekiler", 3], ["Bölüm", 4],
                             ["Davet mektubu", 5], ["Kabul mektubu", 6], ["Yayınevi belgesi", 7]])
            self.assertEqual(len(d), 7)

    def test_tam_bolum_ve_secilen_yayinevi_sayfalari(self):
        pdf(self.k / "uzun.pdf", [f"liste {i}" for i in range(1, 13)])
        kod, c = self.calistir("birlestir", self.kayit(tam_bolum=True, yayinevi_belgesi="uzun.pdf", yayinevi_sayfalari=[1, 5]))
        self.assertEqual(kod, 0, c)
        self.assertNotIn("UYARI: Yayınevi", c)
        with pymupdf.open(self.k / "sonuc.pdf") as d:
            self.assertEqual(len(d), 9)
            self.assertIn("liste 5", d[8].get_text())

    def test_uzun_yayinevi_belgesinde_uyarir(self):
        pdf(self.k / "uzun.pdf", ["liste"] * 12)
        _, c = self.calistir("kontrol", self.kayit(yayinevi_belgesi="uzun.pdf"))
        self.assertIn("Yayınevi belgesi 12 sayfa", c)

    def test_ortak_yazar_pdfinde_mektup_yok(self):
        kod, c = self.calistir("birlestir", self.kayit(), "--mektupsuz")
        self.assertEqual(kod, 0, c)
        self.assertFalse((self.k / "sonuc.pdf").exists())
        with pymupdf.open(self.k / "sonuc_ortak-yazar.pdf") as d:
            self.assertEqual([x[1] for x in d.get_toc()], ["Kapak", "Künye", "İçindekiler", "Bölüm", "Yayınevi belgesi"])

    def test_bos_mektupta_durur(self):
        kod, c = self.calistir("birlestir", self.kayit(mektuplar=[{"tur": "davet", "dosya": "bos.pdf"}]))
        self.assertEqual(kod, 1)
        self.assertIn("%book_name%", c)
        self.assertFalse((self.k / "sonuc.pdf").exists())

    def test_davetsiz_ve_yanlis_yilda_durur(self):
        kod, c = self.calistir("kontrol", self.kayit(yil=2025, mektuplar=[{"tur": "kabul", "dosya": "kabul.pdf"}]))
        self.assertEqual(kod, 1)
        self.assertIn("2025", c)
        self.assertIn("Davet mektubu ya da sözleşme yok", c)

    def test_eksik_alan(self):
        kod, c = self.calistir("kontrol", self.kayit(kitap_adi=""))
        self.assertEqual(kod, 2)
        self.assertIn("kitap_adi", c)


if __name__ == "__main__":
    unittest.main()
