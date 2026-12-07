"""Kansanedustajadatan käsittely: lataus, kuvien yhdistäminen ja haku/suodatus.

Tämä moduuli ei riipu Flaskista, joten sen voi yksikkötestata suoraan
(tests/test_edustajat.py).
"""
import json
import os
import re

PUOLUEET = {
    "sd": "SDP",
    "ps": "Perussuomalaiset",
    "kok": "Kokoomus",
    "kesk": "Keskusta",
    "vihr": "Vihreät",
    "vas": "Vasemmistoliitto",
    "r": "RKP",
    "kd": "Kristillisdemokraatit",
    "liik": "Liike Nyt",
}

OLETUSKUVA = "/oletuskuva.svg"


def lue_kuvat(kuvakansio):
    """Palauttaa sanakirjan henkilönumero -> kuvatiedoston nimi.

    Kuvien nimet ovat muotoa Sukunimi-Etunimi-web-<henkilönumero>.jpg.
    """
    kuvat = {}
    if not os.path.isdir(kuvakansio):
        return kuvat
    for nimi in os.listdir(kuvakansio):
        osuma = re.search(r"-(\d+)\.jpe?g$", nimi, re.IGNORECASE)
        if osuma:
            kuvat[int(osuma.group(1))] = nimi
    return kuvat


class Edustajarekisteri:
    """Pitää kansanedustajat muistissa ja tarjoaa haun ja suodatuksen."""

    def __init__(self, edustajat, kuvat=None):
        kuvat = kuvat or {}
        self.edustajat = [self._rikasta(e, kuvat) for e in edustajat]

    @classmethod
    def tiedostosta(cls, json_polku, kuvakansio):
        with open(json_polku, encoding="utf-8") as f:
            return cls(json.load(f), lue_kuvat(kuvakansio))

    @staticmethod
    def _rikasta(e, kuvat):
        """Lisää edustajaan selainta varten valmiit kentät."""
        uusi = dict(e)
        kuva = kuvat.get(e["personNumber"])
        uusi["imageUrl"] = f"/kuvat/{kuva}" if kuva else OLETUSKUVA
        uusi["hasImage"] = kuva is not None
        uusi["partyName"] = PUOLUEET.get(e["party"], e["party"])
        uusi["partyLogoUrl"] = f"/puolueet/{e['party']}.jpg"
        return uusi

    def hae_numerolla(self, henkilonumero):
        return next((e for e in self.edustajat if e["personNumber"] == henkilonumero), None)

    def hae(self, puolueet=None, vaalipiiri=None, vain_ministerit=False, nimi=None):
        """Suodattaa edustajat. Kaikki ehdot ovat valinnaisia ja ne yhdistetään JA-ehdoin.

        puolueet: lista puoluetunnuksia (esim. ["sd", "kok"]); tyhjä = kaikki
        vaalipiiri: vaalipiirin nimi; None = kaikki
        vain_ministerit: True = vain ministerit
        nimi: osa etu- tai sukunimestä, kirjainkoolla ei väliä
        """
        tulos = self.edustajat
        if puolueet:
            tulos = [e for e in tulos if e["party"] in puolueet]
        if vaalipiiri:
            tulos = [e for e in tulos if e["constituency"].casefold() == vaalipiiri.casefold()]
        if vain_ministerit:
            tulos = [e for e in tulos if e["minister"]]
        if nimi and nimi.strip():
            haku = nimi.strip().casefold()
            tulos = [e for e in tulos
                     if haku in f"{e['first']} {e['last']}".casefold()
                     or haku in f"{e['last']} {e['first']}".casefold()]
        return sorted(tulos, key=lambda e: (e["last"].casefold(), e["first"].casefold()))

    def puolueet(self):
        """Puolueet ja niiden edustajamäärät suurimmasta pienimpään."""
        maarat = {}
        for e in self.edustajat:
            maarat[e["party"]] = maarat.get(e["party"], 0) + 1
        return sorted(
            ({"id": p, "name": PUOLUEET.get(p, p), "count": n, "logoUrl": f"/puolueet/{p}.jpg"}
             for p, n in maarat.items()),
            key=lambda p: -p["count"])

    def vaalipiirit(self):
        return sorted({e["constituency"] for e in self.edustajat})
