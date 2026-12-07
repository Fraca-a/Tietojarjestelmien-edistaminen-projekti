"""Flask-palvelin: REST-rajapinta kansanedustajiin + selainsivun jakaminen.

Käynnistys:  python app.py   ->  http://127.0.0.1:5000
"""
import os

from flask import Flask, jsonify, request, abort

from edustajat import Edustajarekisteri

HAKEMISTO = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__, static_folder="static", static_url_path="")
rekisteri = Edustajarekisteri.tiedostosta(
    os.path.join(HAKEMISTO, "data", "mps.json"),
    os.path.join(HAKEMISTO, "static", "kuvat"),
)


@app.get("/")
def etusivu():
    return app.send_static_file("index.html")


@app.get("/api/mps")
def edustajat():
    """GET /api/mps?party=sd,kok&constituency=Helsinki&minister=true&q=mari"""
    puolueet = [p for p in request.args.get("party", "").split(",") if p]
    tulos = rekisteri.hae(
        puolueet=puolueet,
        vaalipiiri=request.args.get("constituency") or None,
        vain_ministerit=request.args.get("minister", "").lower() in ("true", "1"),
        nimi=request.args.get("q"),
    )
    return jsonify(tulos)


@app.get("/api/mps/<int:henkilonumero>")
def edustaja(henkilonumero):
    e = rekisteri.hae_numerolla(henkilonumero)
    if e is None:
        abort(404)
    return jsonify(e)


@app.get("/api/parties")
def puolueet():
    return jsonify(rekisteri.puolueet())


@app.get("/api/constituencies")
def vaalipiirit():
    return jsonify(rekisteri.vaalipiirit())


@app.errorhandler(404)
def ei_loydy(_virhe):
    return jsonify({"error": "Ei löytynyt"}), 404


if __name__ == "__main__":
    app.run(debug=True)
