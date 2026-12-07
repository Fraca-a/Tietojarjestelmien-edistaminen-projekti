"""Rajapintatestit oikealla datalla Flaskin test_clientin avulla."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app  # noqa: E402


class TestApi(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()

    def test_kaikki_edustajat(self):
        vastaus = self.client.get("/api/mps")
        self.assertEqual(vastaus.status_code, 200)
        self.assertEqual(len(vastaus.get_json()), 200)

    def test_ministereita_on_19(self):
        data = self.client.get("/api/mps?minister=true").get_json()
        self.assertEqual(len(data), 19)
        self.assertTrue(all(e["minister"] for e in data))

    def test_puoluesuodatus(self):
        data = self.client.get("/api/mps?party=sd").get_json()
        self.assertEqual(len(data), 40)

    def test_usea_puolue(self):
        data = self.client.get("/api/mps?party=kd,liik").get_json()
        self.assertEqual(len(data), 6)

    def test_vaalipiiri(self):
        data = self.client.get("/api/mps?constituency=Ahvenanmaa").get_json()
        self.assertEqual([e["last"] for e in data], ["Löfström"])

    def test_nimihaku(self):
        data = self.client.get("/api/mps?q=marin").get_json()
        self.assertIn("Marin", [e["last"] for e in data])

    def test_yksi_edustaja(self):
        vastaus = self.client.get("/api/mps/1297")
        self.assertEqual(vastaus.status_code, 200)
        self.assertEqual(vastaus.get_json()["last"], "Marin")

    def test_tuntematon_edustaja_404(self):
        self.assertEqual(self.client.get("/api/mps/999999").status_code, 404)

    def test_puolueet_ja_vaalipiirit(self):
        self.assertEqual(len(self.client.get("/api/parties").get_json()), 9)
        self.assertIn("Helsinki", self.client.get("/api/constituencies").get_json())

    def test_etusivu(self):
        self.assertEqual(self.client.get("/").status_code, 200)


if __name__ == "__main__":
    unittest.main()
