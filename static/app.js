// Selainpuoli: hakee datan Flask-rajapinnasta ja piirtää edustajakortit.

const haku = document.getElementById('haku');
const puolue = document.getElementById('puolue');
const vaalipiiri = document.getElementById('vaalipiiri');
const ministerit = document.getElementById('ministerit');
const kortit = document.getElementById('kortit');
const maara = document.getElementById('maara');

async function haeJson(url) {
  const vastaus = await fetch(url);
  if (!vastaus.ok) throw new Error(`${url}: ${vastaus.status}`);
  return vastaus.json();
}

async function taytaValikot() {
  const [puolueet, vaalipiirit] = await Promise.all([
    haeJson('/api/parties'),
    haeJson('/api/constituencies'),
  ]);
  for (const p of puolueet) {
    puolue.add(new Option(`${p.name} (${p.count})`, p.id));
  }
  for (const v of vaalipiirit) {
    vaalipiiri.add(new Option(v, v));
  }
}

function rakennaUrl() {
  const parametrit = new URLSearchParams();
  if (haku.value.trim()) parametrit.set('q', haku.value.trim());
  if (puolue.value) parametrit.set('party', puolue.value);
  if (vaalipiiri.value) parametrit.set('constituency', vaalipiiri.value);
  if (ministerit.checked) parametrit.set('minister', 'true');
  return `/api/mps?${parametrit}`;
}

function luoKortti(e) {
  const kortti = document.createElement('article');
  kortti.className = 'kortti';

  const kuva = document.createElement('img');
  kuva.className = 'kuva';
  kuva.src = e.imageUrl;
  kuva.alt = e.hasImage ? `${e.first} ${e.last}` : '';
  kuva.loading = 'lazy';

  const tiedot = document.createElement('div');
  tiedot.className = 'tiedot';

  const nimi = document.createElement('h2');
  nimi.textContent = `${e.first} ${e.last}`;

  const puolueRivi = document.createElement('p');
  puolueRivi.className = 'puolue';
  const logo = document.createElement('img');
  logo.src = e.partyLogoUrl;
  logo.alt = '';
  logo.className = 'logo';
  puolueRivi.append(logo, e.partyName);

  const piiri = document.createElement('p');
  piiri.className = 'piiri';
  piiri.textContent = e.constituency;

  tiedot.append(nimi, puolueRivi, piiri);
  if (e.minister) {
    const merkki = document.createElement('span');
    merkki.className = 'ministeri';
    merkki.textContent = 'Ministeri';
    tiedot.append(merkki);
  }

  kortti.append(kuva, tiedot);
  return kortti;
}

let viimeisinPyynto = 0;

async function paivita() {
  const tama = ++viimeisinPyynto;
  try {
    const edustajat = await haeJson(rakennaUrl());
    if (tama !== viimeisinPyynto) return; // uudempi haku on jo menossa
    kortit.replaceChildren(...edustajat.map(luoKortti));
    maara.textContent = edustajat.length === 0
      ? 'Ei hakua vastaavia kansanedustajia.'
      : `${edustajat.length} kansanedustajaa`;
  } catch (virhe) {
    maara.textContent = 'Tietojen haku epäonnistui. Onko palvelin käynnissä?';
    console.error(virhe);
  }
}

let ajastin;
haku.addEventListener('input', () => {
  clearTimeout(ajastin);
  ajastin = setTimeout(paivita, 200);
});
for (const el of [puolue, vaalipiiri, ministerit]) {
  el.addEventListener('change', paivita);
}

taytaValikot().then(paivita).catch((virhe) => {
  maara.textContent = 'Tietojen haku epäonnistui. Onko palvelin käynnissä?';
  console.error(virhe);
});
