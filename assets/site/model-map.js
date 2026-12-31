// Made by site-builder/write.py from assets/model-map.js. Do not edit.
/* Model map on the Global Risk page: which model version applies in each country, and how well it is tested.
   Data: assets/model-map-data.js (window.MODEL_MAP). */
(function () {
  const root = document.getElementById('gr-country'), D = window.MODEL_MAP;
  if (!root || !D) return;
  const $ = id => document.getElementById('mm-' + id);
  const esc = s => String(s).replace(/[&<>"']/g, c => '&#' + c.charCodeAt(0) + ';');
  const GRADE = {
    tested: ['Regional version, tested closer', 'It came out closer than the global model on records kept out of the fit.'],
    weak: ['Regional version, closer in a weaker test', 'It came out closer than the global model, but the test was not independent.'],
    local: ['Regional version, local check only', 'It was fitted or checked on local data, but not compared with the global model.'],
    lit: ['Regional version, not tested yet', 'It was chosen from published work or for its data coverage.'],
    kept: ['Global model, regional version tried', 'A regional version was tried and did no better, so the global model stays.'],
    global: ['Global model', 'No regional version has been chosen here yet.'],
    none: ['Not modeled here', '']
  };
  const USE = ['Needs an extra file or option, so a standard run still uses the global model.', 'Used in a standard run.', 'In review, so a standard run still uses the global model.'];
  const TEST = ['Good match', 'Mixed', 'Poor match'];
  const SHAPE = ['<circle r="4.4"/>', '<path d="M0-5.4L5.4 4.4H-5.4Z"/>', '<path d="M-4-4h8v8h-8z"/>'];
  const codes = D.iso.split(' '), index = new Map(codes.map((c, i) => [c, i]));
  const bySize = codes.map((c, i) => i).sort((a, b) => D.w[b][4] - D.w[a][4]);
  const version = (m, i) => { const k = m.v[i]; return k === '.' || k === '-' ? null : m.r[k.charCodeAt(0) - 97]; };
  const grade = (m, i) => { const r = version(m, i); return r ? r[3] : m.v[i] === '-' ? 'none' : 'global'; };
  const swatch = g => `<i class="mm-sw mm-${g}"></i>`;
  const icon = k => `<svg width="14" height="14" viewBox="-7 -7 14 14" aria-hidden="true">${SHAPE[k]}</svg>`;
  let model = D.m.find(m => m.id === 'tcwind'), place = index.get('BGD');

  const box = () => $('svg').viewBox.baseVal.width / 974;
  const outline = (i, cls, extra = '') => {
    const [, d, x, y] = D.w[i];
    return d ? `<path class="${cls}" ${extra} d="${d}"/>` : `<circle class="${cls}" ${extra} cx="${x}" cy="${y}" r="${Math.max(2.4 * box(), .7)}"/>`;
  };

  function drawMap() {
    $('land').innerHTML = bySize.map(i => outline(i, 'mm-c mm-' + grade(model, i), `data-i="${i}"`)).join('');
    $('hatch').innerHTML = bySize.filter(i => { const r = version(model, i); return r && r[4] !== 1; }).map(i => outline(i, 'mm-h')).join('');
    $('dots').innerHTML = model.x.map((t, n) => `<g class="mm-t" data-t="${n}" transform="translate(${t[3]} ${t[4]}) scale(${Math.max(box(), .25)})">${SHAPE[t[2]]}</g>`).join('');
    const seen = new Set(codes.map((c, i) => grade(model, i)));
    $('key').innerHTML = Object.keys(GRADE).filter(g => seen.has(g)).map(g => `<li>${swatch(g)}${GRADE[g][0]}</li>`).join('')
      + (model.r.some(r => r[4] !== 1) ? '<li><i class="mm-sw mm-hx"></i>Hatched: not in a standard run yet</li>' : '')
      + [0, 1, 2].filter(k => model.x.some(t => t[2] === k)).map(k => `<li>${icon(k)}Test site: ${TEST[k].toLowerCase()}</li>`).join('');
  }

  function drawHazard() {
    $('hazard').value = model.id;
    $('versions').querySelector('summary').textContent = `${model.t}: the global model, ${model.r.length} regional ${model.r.length === 1 ? 'choice' : 'choices'}${model.x.length ? ` and ${model.x.length} test ${model.x.length === 1 ? 'site' : 'sites'}` : ''}`;
    $('list').innerHTML = `<div class="mm-three"><div><h5>Global model</h5><p>${esc(model.m)}</p></div><div><h5>How it did</h5><p>${esc(model.c)}</p></div><div><h5>Changes by climate or setting</h5><p>${esc(model.k)}</p></div></div>`
      + model.r.map(r => `<div class="mm-ver"><div><h5>${esc(r[0])}</h5><p>${esc(r[1])}</p></div><div><p class="mm-badge">${swatch(r[3])}${GRADE[r[3]][0]}</p><p>${esc(r[2])}</p><p>${USE[r[4]]}</p></div></div>`).join('')
      + (model.x.length ? `<ul class="mm-tests">${model.x.map(t => `<li>${icon(t[2])}<span><b>${esc(t[0])}</b> ${esc(t[1])}</span></li>`).join('')}</ul>` : '');
  }

  function drawPlace() {
    const name = D.w[place][0], r = version(model, place), g = grade(model, place);
    $('country').value = codes[place];
    $('ring').innerHTML = outline(place, 'mm-ring');
    $('side').innerHTML = `<h4>${esc(name)}</h4><p class="mm-haz">${esc(model.t)}</p><p class="mm-badge">${swatch(g)}${GRADE[g][0]}</p>`
      + (g === 'none' ? `<p>${esc(model.n)}</p>`
        : r ? `<p><b>${esc(r[1])}</b></p><p>${esc(r[2])}</p><p class="mm-small">Applies to: ${esc(r[0])}. ${USE[r[4]]}</p>`
        : `<p><b>${esc(model.m)}</b></p><p>${esc(model.c)}</p><p class="mm-small">${GRADE.global[1]}</p>`);
    const count = D.m.filter(m => !['none', 'global', 'kept'].includes(grade(m, place))).length;
    $('all').innerHTML = `<h4>Every hazard in ${esc(name)}</h4><p>${count ? `${count} of ${D.m.length} models have a regional version here.` : `All models here use the global version.`} Choose one to see it on the map.</p><div class="mm-grid">`
      + D.m.map(m => { const k = grade(m, place); return `<button type="button" data-m="${m.id}" aria-pressed="${m === model}">${swatch(k)}<span><b>${esc(m.t)}</b>${GRADE[k][0]}</span></button>`; }).join('') + '</div>';
  }

  const setHazard = id => { model = D.m.find(m => m.id === id) || model; drawMap(); drawHazard(); drawPlace(); };
  const setPlace = i => { place = i; drawPlace(); };
  const step = d => setHazard(D.m[(D.m.indexOf(model) + d + D.m.length) % D.m.length].id);

  $('hazard').innerHTML = D.m.map(m => `<option value="${m.id}">${esc(m.t)}</option>`).join('');
  $('country').innerHTML = codes.map((c, i) => [c, D.w[i][0]]).sort((a, b) => a[1].localeCompare(b[1])).map(([c, n]) => `<option value="${c}">${esc(n)}</option>`).join('');
  $('hazard').onchange = e => setHazard(e.target.value);
  $('country').onchange = e => setPlace(index.get(e.target.value));
  $('zoom').onchange = e => { $('svg').setAttribute('viewBox', e.target.value); drawMap(); drawPlace(); };
  $('prev').onclick = () => step(-1);
  $('next').onclick = () => step(1);
  $('all').onclick = e => { const b = e.target.closest('[data-m]'); if (b) { setHazard(b.dataset.m); $('hazard').scrollIntoView({ block: 'center' }); } };

  const tip = $('tip');
  const showTip = (e, html) => {
    if (!html) { tip.hidden = true; return; }
    tip.innerHTML = html; tip.hidden = false;
    const r = tip.getBoundingClientRect();
    tip.style.left = Math.max(8, Math.min(e.clientX + 14, innerWidth - r.width - 8)) + 'px';
    tip.style.top = (e.clientY + 18 + r.height > innerHeight ? e.clientY - r.height - 12 : e.clientY + 18) + 'px';
  };
  $('svg').addEventListener('pointermove', e => {
    const t = e.target.closest('[data-t]'), i = e.target.dataset.i;
    if (t) { const x = model.x[t.dataset.t]; showTip(e, `<b>${esc(x[0])}</b><br>${esc(x[1])}`); }
    else if (i) showTip(e, `<b>${esc(D.w[i][0])}</b><br>${GRADE[grade(model, +i)][0]}`);
    else showTip(e);
  });
  $('svg').addEventListener('pointerleave', e => showTip(e));
  $('svg').addEventListener('click', e => { const i = e.target.dataset.i; if (i) setPlace(+i); });

  setHazard(model.id);
  root.querySelector('.mm').hidden = false;
})();
