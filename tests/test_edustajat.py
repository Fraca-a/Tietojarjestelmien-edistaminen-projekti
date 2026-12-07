"""Yksikkötestit Edustajarekisteri-luokalle (luento 3: unittest).

Testidata on pieni ja keksitty, jotta testit ovat nopeita, toistettavia
eivätkä riipu oikeasta mps.json-tiedostosta.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from edustajat import Edustajarekisteri  # noqa: E402

TESTIDATA = [
    {"personNumber": 1, "first": "Matti", "last": "Meikäläinen", "party": "sd",
     "minister": True, "constituency": "Helsinki", "bornYear": 1970},
    {"personNumber": 2, "first": "Maija", "last": "Möttönen", "party": "kok",
     "minister": False, "constituency": "Uusimaa", "bornYear": 1980},
    {"personNumber": 3, "first": "Pekka", "last": "Virtanen", "party": "sd",
     "minister": False, "constituency": "Uusimaa", "bornYear": 1990},
]


class TestHaku(unittest.TestCase):

    def setUp(self):
        # Uusi rekisteri jokaiselle testille: testit eivät jaa tilaa.
        self.rekisteri = Edustajarekisteri(TESTIDATA, kuvat={1: "Meikalainen-Matti-web-1.jpg"})

    def test_ilman_ehtoja_palauttaa_kaikki(self):
        self.assertEqual(len(self.rekisteri.hae()), 3)

    def test_tulos_on_sukunimen_mukaan_jarjestyksessa(self):
        nimet = [e["last"] for e in self.rekisteri.hae()]
        self.assertEqual(nimet, ["Meikäläinen", "Möttönen", "Virtanen"])

    def test_suodatus_yhdella_puolueella(self):
        tulos = self.rekisteri.hae(puolueet=["sd"])
        self.assertEqual({e["personNumber"] for e in tulos}, {1, 3})

    def test_suodatus_usealla_puolueella(self):
        self.assertEqual(len(self.rekisteri.hae(puolueet=["sd", "kok"])), 3)

    def test_tuntematon_puolue_palauttaa_tyhjan(self):
        self.assertEqual(self.rekisteri.hae(puolueet=["xyz"]), [])

    def test_vaalipiiri_kirjainkoko_ei_vaikuta(self):
        self.assertEqual(len(self.rekisteri.hae(vaalipiiri="uusimaa")), 2)

    def test_vain_ministerit(self):
        tulos = self.rekisteri.hae(vain_ministerit=True)
        self.assertEqual([e["personNumber"] for e in tulos], [1])

    def test_nimihaku_osalla_nimesta(self):
        tulos = self.rekisteri.hae(nimi="mötT")
        self.assertEqual([e["personNumber"] for e in tulos], [2])

    def test_nimihaku_etunimi_sukunimi_ja_toisin_pain(self):
        self.assertEqual(len(self.rekisteri.hae(nimi="Pekka Virtanen")), 1)
        self.assertEqual(len(self.rekisteri.hae(nimi="Virtanen Pekka")), 1)

    def test_tyhja_tai_valilyonti_haku_palauttaa_kaikki(self):
        # Raja-arvot: tyhjä merkkijono ja pelkkä välilyönti
        self.assertEqual(len(self.rekisteri.hae(nimi="")), 3)
        self.assertEqual(len(self.rekisteri.hae(nimi="   ")), 3)

    def test_ehdot_yhdistetaan_ja_ehdoin(self):
        tulos = self.rekisteri.hae(puolueet=["sd"], vaalipiiri="Uusimaa")
        self.assertEqual([e["personNumber"] for e in tulos], [3])


class TestRikastus(unittest.TestCase):

    def setUp(self):
        self.rekisteri = Edustajarekisteri(TESTIDATA, kuvat={1: "Meikalainen-Matti-web-1.jpg"})

    def test_kuva_yhdistetaan_henkilonumerolla(self):
        e = self.rekisteri.hae_numerolla(1)
        self.assertEqual(e["imageUrl"], "/kuvat/Meikalainen-Matti-web-1.jpg")
        self.assertTrue(e["hasImage"])

    def test_puuttuva_kuva_saa_oletuskuvan(self):
        e = self.rekisteri.hae_numerolla(2)
        self.assertEqual(e["imageUrl"], "/oletuskuva.svg")
        self.assertFalse(e["hasImage"])

    def test_puolueen_nimi_ja_logo(self):
        e = self.rekisteri.hae_numerolla(2)
        self.assertEqual(e["partyName"], "Kokoomus")
        self.assertEqual(e["partyLogoUrl"], "/puolueet/kok.jpg")

    def test_tuntematon_numero_palauttaa_none(self):
        self.assertIsNone(self.rekisteri.hae_numerolla(999))

    def test_puolueiden_maarat(self):
        puolueet = {p["id"]: p["count"] for p in self.rekisteri.puolueet()}
        self.assertEqual(puolueet, {"sd": 2, "kok": 1})


if __name__ == "__main__":
    unittest.main()
