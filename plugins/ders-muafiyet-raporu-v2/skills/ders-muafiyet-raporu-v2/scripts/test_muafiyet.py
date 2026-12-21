import copy
import hashlib
import json
import os
import re
import zipfile

import pytest
from lxml import etree

import muafiyet as m

BURASI = os.path.dirname(os.path.abspath(__file__))
ORNEK = os.path.join(BURASI, "..", "ornek-kayit.json")
W = "{%s}" % m.W


@pytest.fixture
def kayit():
    with open(ORNEK, encoding="utf-8") as f:
        return json.load(f)


def belge(yol):
    with zipfile.ZipFile(yol) as z:
        return etree.fromstring(z.read("word/document.xml"))


def tablolar(yol):
    return belge(yol).findall(".//" + W + "tbl")


def test_ornek_kayit_tam(kayit):
    assert m.eksikleri_bul(kayit) == []


def test_ogrenci_bilgileri_ve_kutu(kayit, tmp_path):
    cikti = tmp_path / "a.docx"
    m.doldur(kayit, str(cikti))
    bilgi = tablolar(cikti)[0]
    yazi = "".join(bilgi.itertext())
    assert ": ÖRNEK ÖĞRENCİ" in yazi
    assert "Eğitim Programları ve Öğretim Tezli" in yazi
    kutular = [k.find(W + "default").get(W + "val") for k in bilgi.iter(W + "checkBox")]
    assert kutular == ["0", "0", "1"]


def test_ders_satirlari(kayit, tmp_path):
    cikti = tmp_path / "a.docx"
    m.doldur(kayit, str(cikti))
    govde = tablolar(cikti)[1].findall(W + "tr")[3:]
    assert len(govde) == 4  # 2 ders + 2 boş satır
    ilk = ["".join(tc.itertext()) for tc in govde[0].findall(W + "tc")]
    assert ilk[2] == "EPO501" and ilk[8] == "EPO5001" and ilk[12] == "3.50"
    assert "".join(govde[3].itertext()) == ""


def test_bos_tablo(kayit, tmp_path):
    kayit["dersler"] = []
    assert m.eksikleri_bul(kayit) == []
    cikti = tmp_path / "bos.docx"
    m.doldur(kayit, str(cikti))
    govde = tablolar(cikti)[1].findall(W + "tr")[3:]
    assert len(govde) == 4
    assert all("".join(tr.itertext()) == "" for tr in govde)


def test_en_fazla_uc_ders(kayit):
    d = kayit["dersler"][0]
    kayit["dersler"] = [copy.deepcopy(d) for _ in range(4)]
    assert any("En fazla 3" in s for s in m.eksikleri_bul(kayit))
    assert m.eksikleri_bul(kayit, en_fazla=4) == []


def test_eksik_alan_word_uretmez(kayit, tmp_path):
    kayit["ogrenci"]["ogrenci_no"] = None
    del kayit["dersler"][1]["meu"]["harf"]
    yol = tmp_path / "k.json"
    yol.write_text(json.dumps(kayit, ensure_ascii=False), encoding="utf-8")
    cikti = tmp_path / "x.docx"
    assert m.main(["doldur", str(yol), "-o", str(cikti)]) == 1
    assert not cikti.exists()
    sorunlar = m.eksikleri_bul(kayit)
    assert any("ÖĞRENCİ NO" in s for s in sorunlar)
    assert any("2. ders, MEÜ karşılığı: harf" in s for s in sorunlar)


def test_bilerek_bos_alan_kabul(kayit):
    kayit["ogrenci"]["oss_puani_ortalama"] = ""
    assert m.eksikleri_bul(kayit) == []


def test_bos_dizgi_eksik_sayilir(kayit):
    kayit["ogrenci"]["ad_soyad"] = ""
    kayit["dersler"][0]["meu"]["kod"] = ""
    sorunlar = m.eksikleri_bul(kayit)
    assert any("ADI SOYADI" in s for s in sorunlar)
    assert any("1. ders, MEÜ karşılığı: kod" in s for s in sorunlar)


def test_sayi_kabul_edilmez(kayit):
    kayit["dersler"][0]["meu"]["rakam"] = 3.5
    assert any("metin olmalı" in s for s in m.eksikleri_bul(kayit))


@pytest.mark.parametrize("bozuk", [[], {"ogrenci": {}, "dersler": {}}, {"ogrenci": {}, "dersler": ["x"]}])
def test_bozuk_yapi_cokmez(kayit, bozuk):
    if isinstance(bozuk, dict):
        bozuk["ogrenci"] = kayit["ogrenci"]
    assert m.eksikleri_bul(bozuk)


def test_kontrol_karakteri_temizlenir(kayit, tmp_path):
    kayit["ogrenci"]["ad_soyad"] = "ÖRNEK\x0cÖĞRENCİ"
    cikti = tmp_path / "a.docx"
    m.doldur(kayit, str(cikti))
    assert "ÖRNEKÖĞRENCİ" in "".join(tablolar(cikti)[0].itertext())


def test_gecersiz_gecis_turu(kayit):
    kayit["ogrenci"]["gecis_turu"] = "af"
    assert any("geçersiz" in s for s in m.eksikleri_bul(kayit))


def test_paraid_tekrarlanmaz(kayit, tmp_path):
    cikti = tmp_path / "a.docx"
    m.doldur(kayit, str(cikti))
    ids = belge(cikti).xpath("//@w14:paraId", namespaces={"w14": m.W14})
    assert len(ids) == len(set(ids))


# Şablonun üretildiği örnek formdaki kişisel bilgilerin SHA-256 özetleri
# (casefold). Bilgilerin kendisi bilerek repoya yazılmadı.
KISISEL_OZETLER = {
    "accba1e555a01c43cc10ec39da425133002bfbc7a34c28d6cb0f9f2e324cf8d2",
    "7b4b6db3e6e215d8563bc24cf5c129a0d20e86c3a9d9fcdbbeeed525f4db7a20",
    "5e19d4ff5d43d3e108ce5cb4702ab8688dfe5b63cb38e20d1ee74a4e5c2511fb",
    "df27db66f154f20a17930c4298a77d371f119c0b2b54c9de9e4d2a32bc76f94e",
    "d388feae3d4f5d6df506df2de18dc48ec1e1accfa1524270b009f8f9ce8c4265",
}


def test_sablonda_kisisel_bilgi_yok():
    with zipfile.ZipFile(m.SABLON) as z:
        assert "docProps/core0.xml" not in z.namelist()
        for ad in z.namelist():
            if not ad.endswith((".xml", ".rels")):
                continue
            v = z.read(ad).decode("utf-8")
            for iz in ("lastModifiedBy", "dc:creator"):
                assert iz not in v, (ad, iz)
            for kelime in set(re.findall(r"\w+", v)):
                ozet = hashlib.sha256(kelime.casefold().encode()).hexdigest()
                assert ozet not in KISISEL_OZETLER, ad


def test_paket_sirasi(kayit, tmp_path):
    cikti = tmp_path / "a.docx"
    m.doldur(kayit, str(cikti))
    with zipfile.ZipFile(cikti) as z:
        assert z.namelist()[0] == "[Content_Types].xml"
        assert "word/media/image1.png" in z.namelist()


@pytest.mark.parametrize(
    "dortluk,yuzluk",
    [("1.00", "30.00"), ("1.80", "48.66"), ("2.00", "53.33"), ("2.20", "58.00"),
     ("2.47", "64.30"), ("2.50", "65.00"), ("2.72", "70.13"), ("2.75", "70.83"),
     ("3.00", "76.66"), ("3.25", "82.50"), ("3.50", "88.33"), ("3.75", "94.16"),
     ("4.00", "100.00")],
)
def test_yok_tablosu(dortluk, yuzluk):
    assert m.yok_100luk(dortluk) == yuzluk


def test_yok_geriye():
    assert m.yok_4luk("76.66") == "3.00"
    assert m.yok_4luk("70") == "2.71"
    assert m.yok_4luk("100") == "4.00"
    with pytest.raises(ValueError):
        m.yok_100luk("0.50")


def test_virgullu_ve_fazla_haneli_not():
    assert m.yok_100luk("3,10") == "79.00"
    with pytest.raises(ValueError):
        m.yok_100luk("3.335")


def test_rakam_harf_katsayisindan(kayit):
    kayit["dersler"][0]["onceki"]["rakam"] = None
    kayit["dersler"][0]["meu"]["rakam"] = None
    kayit["dersler"][0]["meu"]["harf"] = "BA"
    yazilan = m.rakamlari_tamamla(kayit)
    assert len(yazilan) == 2
    assert kayit["dersler"][0]["meu"]["rakam"] == "3.50"
    assert m.eksikleri_bul(kayit) == []


def test_bilinmeyen_harf_rakam_eksik_kalir(kayit):
    kayit["dersler"][0]["onceki"]["harf"] = "G"
    kayit["dersler"][0]["onceki"]["rakam"] = None
    assert m.rakamlari_tamamla(kayit) == []
    assert any("önceki üniversite: rakam" in s for s in m.eksikleri_bul(kayit))


def test_ogrenci_no_bos_olabilir(kayit):
    kayit["ogrenci"]["ogrenci_no"] = ""
    assert m.eksikleri_bul(kayit) == []


# --------------------------------------------------------------- af formu
AF_ORNEK = os.path.join(BURASI, "..", "ornek-af-kayit.json")


@pytest.fixture
def af_kayit():
    with open(AF_ORNEK, encoding="utf-8") as f:
        return json.load(f)


def test_af_ornek_tam(af_kayit):
    assert m.eksikleri_bul(af_kayit) == []


def test_af_doldur(af_kayit, tmp_path):
    cikti = tmp_path / "af.docx"
    m.doldur(af_kayit, str(cikti))
    bilgi, muaf, basarisiz = tablolar(cikti)
    satirlar = {m.bosluk_birlestir("".join(tr.findall(W + "tc")[0].itertext())):
                "".join(tr.findall(W + "tc")[1].itertext())
                for tr in bilgi.findall(W + "tr") if len(tr.findall(W + "tc")) == 2}
    assert satirlar["Adı Soyadı"] == "ÖRNEK ÖĞRENCİ"
    assert satirlar["Eski / Yeni Öğrenci No"] == "00000000000 / "
    assert satirlar["Sınıf / Seviye"] == "Yüksek Lisans / 1. Sınıf"
    govde = muaf.findall(W + "tr")[3:]
    assert len(govde) == 5
    ilk = ["".join(tc.itertext()) for tc in govde[0].findall(W + "tc")]
    assert ilk == ["EPÖ 501", "010201710019", "Öğrenme - Öğretme Süreçleri", "",
                   "010201710019", "Öğrenme - Öğretme Süreçleri", "90", "AA"]
    assert "".join(govde[2].itertext()) == ""
    # Başarısız dersler tablosu boş kalır.
    assert all("".join(tr.itertext()) == "" for tr in basarisiz.findall(W + "tr")[3:])
    # Yazılan run, hücrenin biçimini (Arial) taşır.
    run = govde[0].findall(W + "tc")[0].find(".//" + W + "r")
    assert run.find(W + "rPr/" + W + "rFonts").get(W + "ascii") == "Arial"


def test_af_bos_tablo(af_kayit, tmp_path):
    af_kayit["dersler"] = []
    cikti = tmp_path / "af.docx"
    m.doldur(af_kayit, str(cikti))
    assert all("".join(tr.itertext()) == "" for tr in tablolar(cikti)[1].findall(W + "tr")[3:])


def test_af_eksik_alanlar(af_kayit):
    af_kayit["ogrenci"]["sinif_seviye"] = None
    af_kayit["ogrenci"]["ad_soyad"] = ""
    del af_kayit["dersler"][0]["yeni"]["puan"]
    sorunlar = m.eksikleri_bul(af_kayit)
    assert any("Sınıf / Seviye" in s for s in sorunlar)
    assert any("Adı Soyadı" in s for s in sorunlar)
    assert any("1. ders, yeni ders: puan" in s for s in sorunlar)


def test_af_en_fazla_uc(af_kayit):
    af_kayit["dersler"] = [copy.deepcopy(af_kayit["dersler"][0]) for _ in range(4)]
    assert any("En fazla 3" in s for s in m.eksikleri_bul(af_kayit))


def test_af_fazla_ders_satir_ekler(af_kayit, tmp_path):
    af_kayit["dersler"] = [copy.deepcopy(af_kayit["dersler"][0]) for _ in range(6)]
    cikti = tmp_path / "af.docx"
    m.doldur(af_kayit, str(cikti))
    assert len(tablolar(cikti)[1].findall(W + "tr")[3:]) == 6


def test_af_imza_degisir(af_kayit, tmp_path):
    af_kayit["imza"] = {"ad": "Prof. Dr. Örnek Başkan", "unvan": "Anabilim Dalı Başkanı V."}
    cikti = tmp_path / "af.docx"
    m.doldur(af_kayit, str(cikti))
    paragraflar = ["".join(p.itertext()).strip() for p in belge(cikti).iter(W + "p")]
    i = paragraflar.index("Prof. Dr. Örnek Başkan")
    assert paragraflar[i + 1] == "Anabilim Dalı Başkanı V."
    assert not any("YANPAR" in p for p in paragraflar)


def test_gecersiz_form(af_kayit):
    af_kayit["form"] = "baska"
    assert any("Form türü" in s for s in m.eksikleri_bul(af_kayit))


def test_af_sablonda_kisisel_bilgi_yok():
    with zipfile.ZipFile(m.AF_SABLON) as z:
        assert "docProps/core0.xml" not in z.namelist()
        for ad in z.namelist():
            if ad.endswith((".xml", ".rels")):
                v = z.read(ad).decode("utf-8")
                for iz in ("lastModifiedBy", "dc:creator"):
                    assert iz not in v, (ad, iz)


def test_af_eski_bim_kodu_bos_olamaz(af_kayit):
    af_kayit["dersler"][0]["eski"]["bim_kodu"] = ""
    assert any("1. ders, eski ders: bim_kodu" in s for s in m.eksikleri_bul(af_kayit))
    af_kayit["dersler"][0]["eski"]["bim_kodu"] = "EPÖ 501"
    af_kayit["dersler"][0]["yeni"]["bim_kodu"] = ""
    assert m.eksikleri_bul(af_kayit) == []
