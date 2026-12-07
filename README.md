# Kansanedustajasovellus (TX00CN62-3012)

Asiakas–palvelin-sovellus: Flask-palvelin tarjoaa REST-rajapinnan kansanedustajiin,
ja selainsivu (HTML/CSS/JavaScript) näyttää edustajat kuvineen ja suodattimineen.

## Käynnistys

```
pip install -r requirements.txt
python app.py
```

Avaa selaimessa http://127.0.0.1:5000

PyCharmissa: avaa kansio projektina, valitse tulkki ja aja `app.py`.

## Testit

```
python -m unittest discover -s tests -v
```

PyCharmissa: klikkaa hiiren oikealla `tests`-kansiota → Run 'Unittests in tests'.

- `tests/test_edustajat.py` – yksikkötestit hakulogiikalle (keksityllä pienellä datalla)
- `tests/test_api.py` – rajapintatestit oikealla datalla

## Rakenne

| Tiedosto | Tehtävä |
|---|---|
| `app.py` | Flask-palvelin ja REST-reitit |
| `edustajat.py` | Datan lataus, kuvien yhdistäminen, haku ja suodatus (ei riipu Flaskista) |
| `data/mps.json` | Kansanedustajadata (200 edustajaa, 2019–2023) |
| `static/index.html`, `app.js`, `style.css` | Selainpuoli |
| `static/kuvat/` | Edustajakuvat, nimetty `…-<henkilönumero>.jpg` |
| `static/puolueet/` | Puoluelogot, nimetty puoluetunnuksella (`sd.jpg` …) |

## Rajapinta

| Pyyntö | Palauttaa |
|---|---|
| `GET /api/mps` | Kaikki edustajat sukunimen mukaan järjestettynä |
| `GET /api/mps?party=sd,kok` | Yhden tai useamman puolueen edustajat |
| `GET /api/mps?constituency=Helsinki` | Vaalipiirin edustajat |
| `GET /api/mps?minister=true` | Vain ministerit |
| `GET /api/mps?q=mari` | Nimihaku (osa nimestä, kirjainkoko ei vaikuta) |
| `GET /api/mps/<henkilönumero>` | Yksi edustaja, tai 404 |
| `GET /api/parties` | Puolueet ja edustajamäärät |
| `GET /api/constituencies` | Vaalipiirit |

Parametreja voi yhdistää, esim. `/api/mps?party=sd&constituency=Uusimaa&q=an`.

Jokaiseen edustajaan lisätään kentät `imageUrl`, `hasImage`, `partyName` ja `partyLogoUrl`.

## Tunnettu rajoite

Kuvapaketti on osin eri vaalikaudelta kuin `mps.json`: 71 edustajalta puuttuu kuva.
Heille näytetään `static/oletuskuva.svg`.
