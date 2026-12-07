/* AI Test Lab — interface web locale (JavaScript natif, sans dépendance) */
'use strict';

const TOKEN = document.querySelector('meta[name=aitl-token]').content;

/* ------------------------------------------------------------------ utilitaires */
function h(tag, props, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (v == null || v === false) continue;
    if (k === 'class') el.className = v;
    else if (k === 'html') el.innerHTML = v;
    else if (k === 'for_') el.htmlFor = v;
    else if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else if (k === 'style' && typeof v === 'object') Object.assign(el.style, v);
    else if (k === 'value' || k === 'checked' || k === 'disabled' || k === 'hidden') el[k] = v;
    else el.setAttribute(k, v === true ? '' : v);
  }
  for (const kid of kids.flat(Infinity)) {
    if (kid == null || kid === false) continue;
    el.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
  }
  return el;
}
const esc = s => String(s ?? '').replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
const pct = (x, d = 1) => (x == null || x === '' || isNaN(x)) ? '—' : (x * 100).toFixed(d).replace('.', ',') + ' %';
const num = (x, d = 0) => (x == null || isNaN(x)) ? '—' : Number(x).toLocaleString('fr-FR', { maximumFractionDigits: d });
const fmtDur = s => s < 60 ? `${Math.round(s)} s` : `${Math.floor(s / 60)} min ${String(Math.round(s % 60)).padStart(2, '0')} s`;
const slug = s => String(s || '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const mean = a => a.length ? a.reduce((x, y) => x + y, 0) / a.length : 0;

async function api(path, body) {
  const opt = body === undefined ? { headers: { 'X-Token': TOKEN } }
    : { method: 'POST', headers: { 'X-Token': TOKEN, 'Content-Type': 'application/json' }, body: JSON.stringify(body) };
  const r = await fetch(path, opt);
  let data = {};
  try { data = await r.json(); } catch (e) { /* vide */ }
  if (!r.ok) throw new Error(data.error || `Erreur ${r.status}`);
  return data;
}
const tokenUrl = p => p + (p.includes('?') ? '&' : '?') + 't=' + encodeURIComponent(TOKEN);

const ICONS = {
  home: '<path d="M3 11l9-8 9 8"/><path d="M5 10v10h14V10"/>',
  cpu: '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
  code: '<path d="M8 8l-5 4 5 4M16 8l5 4-5 4M14 5l-4 14"/>',
  play: '<path d="M6 4l14 8-14 8z"/>',
  chart: '<path d="M4 20V4M4 20h16"/><path d="M8 16v-5M12 16V8M16 16v-8"/>',
  compare: '<path d="M7 4v16M17 4v16M3 8l4-4 4 4M13 16l4 4 4-4"/>',
  target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.2"/>',
  check: '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
  x: '<path d="M6 6l12 12M18 6L6 18"/>',
  alert: '<path d="M12 3l10 18H2z"/><path d="M12 10v5M12 18v.1"/>',
  info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8v.1"/>',
  copy: '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V6a2 2 0 012-2h9"/>',
  download: '<path d="M12 4v12M7 11l5 5 5-5M5 20h14"/>',
  upload: '<path d="M12 16V4M7 9l5-5 5 5M5 20h14"/>',
  eye: '<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
  stop: '<rect x="6" y="6" width="12" height="12" rx="2"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5L19 19M5 19l1.5-1.5M17.5 6.5L19 5"/>',
  moon: '<path d="M20 14A8 8 0 019.5 4 8 8 0 1020 14z"/>',
  file: '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4"/>',
  refresh: '<path d="M4 12a8 8 0 0113.7-5.7L20 8M20 4v4h-4M20 12a8 8 0 01-13.7 5.7L4 16M4 20v-4h4"/>',
  save: '<path d="M5 3h11l3 3v15H5z"/><path d="M8 3v6h7V3M8 21v-7h8v7"/>',
  plug: '<path d="M9 2v5M15 2v5M6 7h12v4a6 6 0 01-12 0zM12 17v5"/>',
  arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>',
  zip: '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M10 11h2M10 14h2M10 17h2"/>',
};
function ico(name) {
  const t = document.createElement('template');
  t.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[name] || ''}</svg>`;
  return t.content.firstChild;
}

function toast(msg, kind = 'ok') {
  const t = h('div', { class: `toast ${kind}`, role: 'status' }, ico(kind === 'ok' ? 'check' : 'alert'), h('span', {}, msg));
  $('#toasts').append(t);
  setTimeout(() => t.remove(), 4600);
}
const $ = (s, r = document) => r.querySelector(s);

/* ------------------------------------------------------------------ état */
const SETTINGS_DEFAULT = {
  iterations: 3, target_score: 95, max_repair: 2, max_survivors: 25, engine: 'builtin', workers: 1,
  temperature: 0.2, hypothesis: false, seed: 0, mock_error_rate: 15,
};
const S = {
  view: 'home', data: null, sel: [], imported: [], srcMode: 'examples', ollamaModels: null, ping: null, pinging: false,
  llm: { provider: 'ollama', model: '', api_key: '', base_url: '', host: '' },
  settings: { ...SETTINGS_DEFAULT }, job: null, runName: '', res: { name: null, data: null, scope: 'all' }, cache: {}, compare: [],
  fl: { module: '', tests: '', max_bugs: 15, ai_mode: 'both', tie_break: 'average', name: null, data: null },
};
const STORE = 'aitl.v1';
function persist() {
  try {
    localStorage.setItem(STORE, JSON.stringify({
      llm: { ...S.llm, api_key: '' }, settings: S.settings, sel: S.sel, imported: S.imported, view: S.view, compare: S.compare,
    }));
  } catch (e) { /* stockage indisponible */ }
}
function restore() {
  try {
    const o = JSON.parse(localStorage.getItem(STORE) || 'null');
    if (!o) return;
    Object.assign(S.llm, o.llm || {}, { api_key: '' });
    Object.assign(S.settings, o.settings || {});
    S.sel = o.sel || []; S.imported = o.imported || []; S.compare = o.compare || [];
    if (o.view) S.view = o.view;
  } catch (e) { /* ignore */ }
}
const spec = () => S.data.providers.find(p => p.id === S.llm.provider);
const envKey = id => S.data.env.keys[id];
const allModules = () => [...S.data.examples, ...S.imported];
const selectedModules = () => allModules().filter(m => S.sel.includes(m.path));
const modelReady = () => {
  const p = spec();
  if (p.id === 'mock') return true;
  return (!p.needs_key || !!S.llm.api_key || envKey(p.id)) && !!S.llm.model;
};
const codeReady = () => selectedModules().length > 0;
const hasRun = () => S.data.runs.some(r => r.kind === 'run' && !r.name.startsWith('sample_'));
const jobRunning = () => S.job && S.job.state === 'running';

/* ------------------------------------------------------------------ overlay */
function openDrawer(node) {
  const ov = $('#overlay');
  ov.className = ''; ov.hidden = false; ov.replaceChildren(h('div', { class: 'drawer', onclick: e => e.stopPropagation() }, node));
  ov.onclick = closeOverlay;
}
function openModal(node) {
  const ov = $('#overlay');
  ov.className = 'center'; ov.hidden = false; ov.replaceChildren(h('div', { class: 'modal', onclick: e => e.stopPropagation() }, node));
  ov.onclick = closeOverlay;
}
function closeOverlay() { const ov = $('#overlay'); ov.hidden = true; ov.replaceChildren(); }
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeOverlay(); });

/* ------------------------------------------------------------------ rendus partagés */
function highlight(code) {
  const re = /(#[^\n]*)|("""[\s\S]*?"""|'''[\s\S]*?'''|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*')|\b(def|class|return|if|elif|else|for|while|import|from|as|with|try|except|finally|raise|assert|in|not|and|or|is|None|True|False|lambda|yield|pass|break|continue|self)\b|\b(\d+(?:\.\d+)?)\b/g;
  return esc(code).replace(re, (m, c, s, k, n) => c ? `<span class="c">${c}</span>` : s ? `<span class="s">${s}</span>` : k ? `<span class="k">${k}</span>` : `<span class="n">${n}</span>`);
}
const codeBlock = code => h('pre', { class: 'code', html: `<code>${highlight(code)}</code>` });
function diffBlock(diff) {
  return h('pre', { class: 'code', html: String(diff).split('\n').map(l =>
    `<span class="diff-line ${l.startsWith('-') ? 'del' : l.startsWith('+') ? 'add' : ''}">${esc(l) || ' '}</span>`).join('') });
}
function md(src) {
  const inline = t => esc(t).replace(/`([^`]+)`/g, '<code>$1</code>').replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>').replace(/(^|\s)_([^_]+)_/g, '$1<i>$2</i>');
  const L = src.split('\n'); let out = '', i = 0, list = false;
  const closeList = () => { if (list) { out += '</ul>'; list = false; } };
  while (i < L.length) {
    const l = L[i];
    if (/^\|.*\|\s*$/.test(l) && /^\|[\s:|-]+\|\s*$/.test(L[i + 1] || '')) {
      closeList();
      const cells = r => r.trim().replace(/^\||\|$/g, '').split('|').map(c => c.trim());
      out += '<table><thead><tr>' + cells(l).map(c => `<th>${inline(c)}</th>`).join('') + '</tr></thead><tbody>';
      i += 2;
      while (i < L.length && /^\|.*\|\s*$/.test(L[i])) { out += '<tr>' + cells(L[i]).map(c => `<td>${inline(c)}</td>`).join('') + '</tr>'; i++; }
      out += '</tbody></table>'; continue;
    }
    const hm = l.match(/^(#{1,3}) (.*)/);
    if (hm) { closeList(); out += `<h${hm[1].length}>${inline(hm[2])}</h${hm[1].length}>`; }
    else if (/^\s*[-*] /.test(l)) { if (!list) { out += '<ul>'; list = true; } out += `<li>${inline(l.replace(/^\s*[-*] /, ''))}</li>`; }
    else if (/^> ?/.test(l)) { closeList(); out += `<blockquote>${inline(l.replace(/^> ?/, ''))}</blockquote>`; }
    else if (l.trim() === '') closeList();
    else { closeList(); out += `<p>${inline(l)}</p>`; }
    i++;
  }
  closeList();
  return out;
}
function pageHead(eyebrow, title, lead, ...actions) {
  return h('div', { class: 'page-head' },
    h('div', {}, eyebrow && h('div', { class: 'eyebrow' }, eyebrow), h('h1', {}, title), lead && h('p', { class: 'lead' }, lead)),
    actions.length ? h('div', { class: 'row' }, actions) : null);
}
const callout = (kind, ...kids) => h('div', { class: `callout ${kind || ''}` }, ico(kind === 'warn' || kind === 'bad' ? 'alert' : kind === 'ok' ? 'check' : 'info'), h('div', {}, kids));
const pill = (text, kind = '') => h('span', { class: `pill ${kind}` }, text);
const btn = (label, onclick, cls = '', icon) => h('button', { class: `btn ${cls}`, onclick, type: 'button' }, icon && ico(icon), label);
const isMock = llm => String(llm || '').startsWith('mock');
function mockWarning() {
  return callout('warn', h('b', {}, 'Moteur mock : ce n\'est pas une IA. '),
    'Ces chiffres servent à vérifier la chaîne d\'outils. Lance un vrai modèle (Ollama, Groq…) pour les résultats du rapport.');
}
function empty(icon, title, text, action) {
  return h('div', { class: 'card empty' }, ico(icon), h('h3', {}, title), h('p', {}, text), action ? h('div', { style: { marginTop: '16px' } }, action) : null);
}
function copyText(text) { navigator.clipboard.writeText(text).then(() => toast('Copié dans le presse-papiers'), () => toast('Copie impossible', 'bad')); }

/* ------------------------------------------------------------------ graphiques SVG */
function barChart({ cats, series, max = 1, fmt = pct, height = 260 }) {
  const W = 640, ml = 58, mr = 12, mt = 14, mb = 44, pw = W - ml - mr, ph = height - mt - mb;
  const y = v => mt + ph - (Math.min(v, max) / max) * ph;
  let s = `<svg class="chart" viewBox="0 0 ${W} ${height}" role="img">`;
  for (let i = 0; i <= 4; i++) {
    const v = max * i / 4, yy = y(v);
    s += `<line class="gl" x1="${ml}" x2="${W - mr}" y1="${yy}" y2="${yy}"/><text x="${ml - 8}" y="${yy + 4}" text-anchor="end">${fmt === pct ? Math.round(v * 100) + ' %' : num(v, 1)}</text>`;
  }
  const gw = pw / Math.max(1, cats.length), n = series.length, bw = Math.min(34, (gw * 0.7) / n);
  cats.forEach((c, i) => {
    const x0 = ml + gw * i + (gw - bw * n - (n - 1) * 4) / 2;
    series.forEach((se, j) => {
      const v = se.vals[i]; if (v == null) return;
      const x = x0 + j * (bw + 4), yy = y(v);
      s += `<rect x="${x}" y="${yy}" width="${bw}" height="${Math.max(1, mt + ph - yy)}" rx="5" style="fill:${se.color}"><title>${esc(se.name)} · ${esc(c)} : ${fmt(v)}</title></rect>`;
      if (bw >= 22) s += `<text class="val" x="${x + bw / 2}" y="${yy - 5}" text-anchor="middle">${fmt === pct ? Math.round(v * 100) : num(v, 1)}</text>`;
    });
    const lim = cats.length > 5 ? 9 : 14, label = c.length > lim ? c.slice(0, lim - 1) + '…' : c;
    s += `<text x="${ml + gw * i + gw / 2}" y="${height - mb + 20}" text-anchor="middle">${esc(label)}</text>`;
  });
  return h('div', {}, legend(series), h('div', { html: s + '</svg>' }));
}
function legend(series) {
  return h('div', { class: 'legend' }, series.map(s => h('span', {}, h('i', { style: { background: s.color } }), s.name)));
}
function lineChart({ xs, series, max = 1, height = 260 }) {
  const W = 640, ml = 58, mr = 20, mt = 14, mb = 40, pw = W - ml - mr, ph = height - mt - mb;
  const x = i => ml + (xs.length === 1 ? pw / 2 : (pw * i) / (xs.length - 1));
  const y = v => mt + ph - (Math.min(v, max) / max) * ph;
  let s = `<svg class="chart" viewBox="0 0 ${W} ${height}" role="img">`;
  for (let i = 0; i <= 4; i++) { const v = max * i / 4; s += `<line class="gl" x1="${ml}" x2="${W - mr}" y1="${y(v)}" y2="${y(v)}"/><text x="${ml - 8}" y="${y(v) + 4}" text-anchor="end">${Math.round(v * 100)} %</text>`; }
  xs.forEach((lab, i) => { s += `<text x="${x(i)}" y="${height - mb + 22}" text-anchor="middle">${esc(lab)}</text>`; });
  series.forEach(se => {
    const pts = se.vals.map((v, i) => v == null ? null : [x(i), y(v), v]).filter(Boolean);
    if (pts.length > 1) s += `<polyline fill="none" style="stroke:${se.color}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round" points="${pts.map(p => p[0] + ',' + p[1]).join(' ')}"/>`;
    pts.forEach(p => { s += `<circle cx="${p[0]}" cy="${p[1]}" r="4.5" style="fill:var(--surface);stroke:${se.color}" stroke-width="2.5"><title>${esc(se.name)} : ${pct(p[2])}</title></circle>`; });
  });
  return h('div', {}, legend(series), h('div', { html: s + '</svg>' }));
}
const PALETTE = ['var(--series-b)', 'var(--series-c)', 'var(--series-d)', 'var(--series-e)', '#0EA5E9', '#8B5CF6'];

/* ------------------------------------------------------------------ graphiques d'analyse (page Résultats) */
const niceMax = v => { if (!(v > 0)) return 1; const e = Math.pow(10, Math.floor(Math.log10(v))), f = v / e; return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * e; };
function stackChart({ cats, series, height = 270, fmt = v => num(v) }) {
  const W = 640, ml = 58, mr = 12, mt = 22, mb = 44, pw = W - ml - mr, ph = height - mt - mb;
  const totals = cats.map((_, i) => series.reduce((a, se) => a + (se.vals[i] || 0), 0));
  const max = niceMax(Math.max(...totals, 1) * 1.08), y = v => mt + ph - (v / max) * ph;
  let s = `<svg class="chart" viewBox="0 0 ${W} ${height}" role="img">`;
  for (let i = 0; i <= 4; i++) { const v = max * i / 4; s += `<line class="gl" x1="${ml}" x2="${W - mr}" y1="${y(v)}" y2="${y(v)}"/><text x="${ml - 8}" y="${y(v) + 4}" text-anchor="end">${fmt(v)}</text>`; }
  const gw = pw / Math.max(1, cats.length), bw = Math.min(72, gw * 0.56);
  cats.forEach((c, i) => {
    const x = ml + gw * i + (gw - bw) / 2; let acc = 0;
    series.forEach(se => {
      const v = se.vals[i] || 0; if (!v) return;
      const y1 = y(acc + v), y0 = y(acc);
      s += `<rect x="${x}" y="${y1}" width="${bw}" height="${Math.max(1, y0 - y1)}" rx="3" style="fill:${se.color}"><title>${esc(se.name)} · ${esc(c)} : ${fmt(v)}</title></rect>`;
      if (y0 - y1 > 20) s += `<text class="inl" x="${x + bw / 2}" y="${(y0 + y1) / 2 + 5}" text-anchor="middle">${fmt(v)}</text>`;
      acc += v;
    });
    s += `<text class="val" x="${x + bw / 2}" y="${y(acc) - 6}" text-anchor="middle">${fmt(acc)}</text>`;
    s += `<text x="${ml + gw * i + gw / 2}" y="${height - mb + 22}" text-anchor="middle">${esc(c)}</text>`;
  });
  return h('div', {}, legend(series), h('div', { html: s + '</svg>' }));
}
function hBarChart({ cats, series, fmt = v => num(v), labelW = 200 }) {
  const W = 640, ml = labelW, mr = 56, mt = 6, bh = 14, gap = 4, pad = 16;
  const rowH = series.length * (bh + gap) - gap + pad, height = mt + cats.length * rowH + 4;
  const max = niceMax(Math.max(1, ...series.flatMap(se => se.vals.map(v => v || 0)))), pw = W - ml - mr, w = v => Math.max(v > 0 ? 3 : 0, (v / max) * pw);
  let s = `<svg class="chart" viewBox="0 0 ${W} ${height}" role="img"><line class="gl" x1="${ml}" x2="${ml}" y1="${mt}" y2="${height - 4}"/>`;
  cats.forEach((c, i) => {
    const maxC = Math.floor((ml - 14) / 7.4), y0 = mt + i * rowH + pad / 2, lab = c.length > maxC ? '…' + c.slice(-(maxC - 1)) : c;
    s += `<text x="${ml - 10}" y="${y0 + (series.length * (bh + gap) - gap) / 2 + 5}" text-anchor="end"><title>${esc(c)}</title>${esc(lab)}</text>`;
    series.forEach((se, j) => {
      const v = se.vals[i] || 0, yy = y0 + j * (bh + gap);
      s += `<rect x="${ml}" y="${yy}" width="${w(v)}" height="${bh}" rx="4" style="fill:${se.color}"><title>${esc(se.name)} · ${esc(c)} : ${fmt(v)}</title></rect><text class="val" x="${ml + w(v) + 7}" y="${yy + bh - 2}">${fmt(v)}</text>`;
    });
  });
  return h('div', {}, series.length > 1 && legend(series), h('div', { html: s + '</svg>' }));
}
const OP_LABEL = { AOR: 'Calcul (+ − × ÷)', ROR: 'Comparaison (< > ==)', LCR: 'Logique (and / or)', UOI: 'Négation (not)', CRP: 'Constante (50 → 51)', RVR: 'Valeur renvoyée', SDL: 'Ligne supprimée' };
const OP_HELP = { AOR: 'le calcul a été modifié', ROR: 'la comparaison a été modifiée', LCR: 'and/or inversé', UOI: 'négation retirée', CRP: 'une constante a changé', RVR: 'return remplacé', SDL: 'une instruction a disparu' };
/* une itération rejetée garde les mesures de la dernière suite retenue ; seul son coût (tokens, temps) compte */
function effSeries(mod) {
  let last = null;
  return mod.iterations.map(it => { if (it.accepted || !last) last = it; return { cost: it, m: last, rejected: !it.accepted && it.iteration > 0 }; });
}
function aggregateInsights(mods) {
  const E = mods.map(effSeries), K = Math.max(1, ...E.map(e => e.length));
  const rows = Array.from({ length: K }, (_, k) => {
    const r = { k, label: k === 0 ? 'Initial' : `Itér. ${k}`, rejected: false, sc: [], ln: [], br: [], killed: 0, survived: 0, timeout: 0, total: 0, tests: 0, ff: 0, fc: 0, tin: 0, tout: 0, sllm: 0, scov: 0, smut: 0, repairs: 0, pruned: 0 };
    E.forEach(e => {
      const x = e[Math.min(k, e.length - 1)], live = k < e.length, m = x.m, c = live ? x.cost : {};
      r.sc.push(m.score ?? 0); r.ln.push(m.line_cov ?? 0); r.br.push(m.branch_cov ?? 0);
      r.killed += m.killed; r.survived += m.survived; r.timeout += m.timeout; r.total += m.total; r.tests += m.tests;
      r.ff += c.first_failed || 0; r.fc += c.first_collected || 0; r.tin += c.in_tokens || 0; r.tout += c.out_tokens || 0;
      r.sllm += c.sec_llm || 0; r.scov += c.sec_cov || 0; r.smut += c.sec_mut || 0; r.repairs += c.repairs || 0; r.pruned += c.pruned || 0;
      if (live && x.rejected) r.rejected = true;
    });
    r.score = mean(r.sc); r.line = mean(r.ln); r.branch = mean(r.br);
    return r;
  });
  const surv = (pick) => { const c = {}, f = {}; E.forEach((e, i) => { (pick(e).m.survivors || []).forEach(s => { c[s.operator] = (c[s.operator] || 0) + 1; const k = `${mods[i].module}.${s.function}`; f[k] = (f[k] || 0) + 1; }); }); return { ops: c, fns: f }; };
  return { rows, first: surv(e => e[0]), last: surv(e => e[e.length - 1]) };
}
const pts = x => `${x >= 0 ? '+' : '−'}${Math.abs(x * 100).toFixed(1).replace('.', ',')} pts`;
function takeaways(g, nMod) {
  const R = g.rows, a = R[0], z = R[R.length - 1], out = [];
  out.push(`Le mutation score passe de ${pct(a.score)} à ${pct(z.score)} (${pts(z.score - a.score)}).`);
  if (R.length > 2) {
    const gains = R.slice(1).map((r, i) => r.score - R[i].score), best = gains.indexOf(Math.max(...gains)) + 1;
    out.push(gains[best - 1] > 0.0005 ? `Le plus gros gain vient du renforcement ${best} (${pts(gains[best - 1])}). ${gains[gains.length - 1] < gains[best - 1] / 2 ? 'Les tours suivants apportent de moins en moins : c\'est normal (rendements décroissants).' : ''}` : 'Aucun renforcement n\'a amélioré le score : voir les survivants plus bas.');
  }
  if (z.line - z.score >= 0.05) out.push(`Couverture des lignes ${pct(z.line, 0)} contre mutation score ${pct(z.score, 0)} : ${pts(z.line - z.score).replace('+', '')} d'écart. La couverture voit les lignes exécutées, pas celles réellement vérifiées.`);
  const top = Object.entries(g.last.ops).sort((x, y) => y[1] - x[1])[0];
  out.push(z.survived ? `Il reste ${num(z.survived)} mutant(s) survivant(s)${top ? `, surtout de type ${top[0]} (${OP_HELP[top[0]] || top[0]})` : ''}.` : 'Plus aucun mutant ne survit : tous les changements sont détectés.');
  const rj = R.filter(r => r.rejected).length;
  if (rj) out.push(`${rj} renforcement(s) rejeté(s) : l'IA a fait baisser le score ou renvoyé une suite invalide, l'outil a gardé la meilleure version.`);
  return out;
}
async function loadInsights(name) {
  const k = 'ins:' + name; if (S.cache[k]) return S.cache[k];
  S.cache[k] = await api(`/api/runs/${encodeURIComponent(name)}/insights`); return S.cache[k];
}
const secTitle = (t, sub) => h('div', { class: 'sec-title' }, h('h2', {}, t), sub && h('p', {}, sub));
const chartCard = (title, sub, body, foot) => h('div', { class: 'card' }, h('div', { class: 'card-title' }, title), h('div', { class: 'card-sub' }, sub), body, foot && h('div', { class: 'chart-foot' }, foot));
function insightsSection(ins) {
  const all = ins.modules.filter(m => m.iterations.length);
  if (!all.length) return null;
  if (S.res.scope !== 'all' && !all.some(m => m.module === S.res.scope)) S.res.scope = 'all';
  const mods = S.res.scope === 'all' ? all : all.filter(m => m.module === S.res.scope);
  const g = aggregateInsights(mods), R = g.rows, xs = R.map(r => r.label), z = R[R.length - 1], a = R[0];
  const scopeTxt = mods.length > 1 ? 'moyenne des modules' : mods[0].module;
  const sec = h('div', { class: 'insights' });
  sec.append(secTitle('Comment les scores évoluent', 'Tous les graphiques ci-dessous se lisent de gauche à droite : « Initial » est la suite écrite par l\'IA du premier coup, puis chaque renforcement lui renvoie les mutants survivants.'));
  if (all.length > 1) sec.append(h('div', { class: 'chips', style: { marginBottom: '16px' } },
    [['all', 'Tous les modules'], ...all.map(m => [m.module, m.module])].map(([id, l]) => h('button', { type: 'button', class: `chip ${S.res.scope === id ? 'on' : ''}`, onclick: () => { S.res.scope = id; render(); } }, l))));
  sec.append(h('div', { class: 'callout ok', style: { marginBottom: '16px' } }, ico('check'), h('div', {}, h('b', {}, 'À retenir'), h('ul', { class: 'takeaway' }, takeaways(g, mods.length).map(t => h('li', {}, t))))));
  const gains = R.slice(1).map((r, i) => r.score - R[i].score);
  sec.append(h('div', { class: 'grid g2', style: { marginBottom: '16px' } },
    chartCard('Les trois scores, tour après tour', `Mutation score, couverture des lignes et des branches (${scopeTxt}). Plus la courbe monte, mieux le code est protégé.`,
      lineChart({ xs, series: [{ name: 'Mutation score', color: 'var(--series-b)', vals: R.map(r => r.score) }, { name: 'Lignes', color: 'var(--series-c)', vals: R.map(r => r.line) }, { name: 'Branches', color: 'var(--series-d)', vals: R.map(r => r.branch) }] }),
      R.some(r => r.rejected) ? 'Un tour rejeté garde la courbe à plat : la meilleure suite précédente est conservée.' : null),
    chartCard('Ce que chaque renforcement a rapporté', 'Points de mutation score gagnés à chaque tour. Des barres de plus en plus petites : l\'IA a déjà trouvé le plus facile.',
      R.length > 1 ? barChart({ cats: R.slice(1).map(r => r.label), series: [{ name: 'Gain (points de %)', color: 'var(--series-b)', vals: gains.map(v => Math.max(0, v)) }], max: [0.04, 0.08, 0.12, 0.2, 0.4, 0.6, 0.8, 1].find(m => m >= Math.max(...gains, 0)) || 1 })
        : h('p', { class: 'muted' }, 'Aucun renforcement dans ce run.'))));
  sec.append(secTitle('Ce qui arrive aux mutants'));
  sec.append(h('div', { class: 'grid g2', style: { marginBottom: '16px' } },
    chartCard('Mutants tués, expirés, survivants', 'Chaque mutant est un bug fabriqué. Vert : un test l\'a détecté. Rouge : personne ne l\'a vu, c\'est le trou à combler.',
      stackChart({ cats: xs, series: [{ name: 'Tués', color: 'var(--series-c)', vals: R.map(r => r.killed) }, { name: 'Expirés (boucle infinie)', color: 'var(--series-d)', vals: R.map(r => r.timeout) }, { name: 'Survivants', color: 'var(--bad)', vals: R.map(r => r.survived) }] })),
    chartCard('Avant → après, toutes les mesures', `Même run (${scopeTxt}) : la suite initiale de l'IA contre la suite finale.`,
      barChart({ cats: ['Mutation score', 'Lignes', 'Branches'], series: [{ name: 'Avant', color: 'var(--series-a)', vals: [a.score, a.line, a.branch] }, { name: 'Après', color: 'var(--series-b)', vals: [z.score, z.line, z.branch] }] }))));
  const ops = [...new Set([...Object.keys(g.first.ops), ...Object.keys(g.last.ops)])].sort((x, y) => (g.last.ops[y] || 0) - (g.last.ops[x] || 0));
  const fns = Object.entries(g.last.fns).sort((x, y) => y[1] - x[1]).slice(0, 8);
  sec.append(h('div', { class: 'grid g2', style: { marginBottom: '16px' } },
    chartCard('Quels types de modifications survivent ?', 'Chaque barre est un type de bug fabriqué. Si « Constante » domine : les tests ne vérifient pas les valeurs exactes.',
      ops.length ? hBarChart({ cats: ops.map(o => OP_LABEL[o] || o), series: [{ name: 'Au départ', color: 'var(--series-a)', vals: ops.map(o => g.first.ops[o] || 0) }, { name: 'À la fin', color: 'var(--bad)', vals: ops.map(o => g.last.ops[o] || 0) }] }) : h('p', { class: 'muted' }, 'Aucun survivant.')),
    chartCard('Où sont les survivants restants ?', 'Les fonctions les moins bien testées à la fin du run : c\'est là qu\'il faut regarder en premier.',
      fns.length ? hBarChart({ cats: fns.map(f => mods.length > 1 ? f[0].replace('.', ' › ') : f[0].slice(f[0].indexOf('.') + 1)), series: [{ name: 'Survivants', color: 'var(--bad)', vals: fns.map(f => f[1]) }], labelW: 250 }) : h('p', { class: 'muted' }, 'Aucun survivant : toutes les fonctions sont bien protégées.'))));
  sec.append(secTitle('Les tests écrits par l\'IA'));
  const tot = R.reduce((x, r) => ({ rep: x.rep + r.repairs, pr: x.pr + r.pruned, ff: x.ff + r.ff }), { rep: 0, pr: 0, ff: 0 });
  sec.append(h('div', { class: 'grid g2', style: { marginBottom: '16px' } },
    chartCard('Combien de tests, et combien étaient faux ?', 'Nombre de tests collectés à chaque tour. Un test « faux » échoue sur le code d\'origine (l\'IA s\'est trompée) : il est réparé ou supprimé.',
      stackChart({ cats: xs, series: [{ name: 'Corrects du premier coup', color: 'var(--series-c)', vals: R.map(r => Math.max(0, r.fc - r.ff)) }, { name: 'Faux au premier essai', color: 'var(--series-d)', vals: R.map(r => r.ff) }] }),
      `Au total : ${num(tot.ff)} test(s) faux au premier essai · ${num(tot.rep)} réparation(s) demandée(s) à l'IA · ${num(tot.pr)} test(s) supprimé(s).`),
    chartCard('Taux de tests faux, tour après tour', 'Part des tests qui échouent au premier essai. Plus elle est basse, plus le modèle est fiable.',
      lineChart({ xs, series: [{ name: 'Faux au premier essai', color: 'var(--series-d)', vals: R.map(r => r.fc ? r.ff / r.fc : null) }], max: Math.max(0.2, Math.min(1, Math.ceil(Math.max(...R.map(r => r.fc ? r.ff / r.fc : 0)) * 10 + 0.001) / 10)) }))));
  sec.append(secTitle('Ce que ça coûte', 'Tokens = les mots lus et écrits par le modèle ; c\'est ce qui est facturé (ou ce qui compte dans les limites gratuites).'));
  const te = mods.reduce((x, m) => ({ w: x.w + (m.time.manual_writing || 0), f: x.f + (m.time.manual_fixing || 0), mach: x.mach + (m.time.machine_eval || 0) }), { w: 0, f: 0, mach: 0 });
  sec.append(h('div', { class: 'grid g2', style: { marginBottom: '16px' } },
    chartCard('Tokens utilisés par tour', 'En milliers. « Lus » = ce qu\'on envoie au modèle (code + survivants), « écrits » = les tests qu\'il renvoie.',
      stackChart({ cats: xs, fmt: v => num(v, v < 10 ? 1 : 0), series: [{ name: 'Lus (entrée)', color: 'var(--series-a)', vals: R.map(r => r.tin / 1000) }, { name: 'Écrits (sortie)', color: 'var(--series-b)', vals: R.map(r => r.tout / 1000) }] })),
    chartCard('Où passe le temps de la machine ?', 'En secondes. Le mutation testing relance les tests sur chaque mutant : c\'est presque toujours la partie la plus longue.',
      stackChart({ cats: xs, fmt: v => num(v, v < 10 ? 1 : 0), series: [{ name: 'Modèle IA', color: 'var(--series-b)', vals: R.map(r => r.sllm) }, { name: 'Couverture', color: 'var(--series-c)', vals: R.map(r => r.scov) }, { name: 'Mutation testing', color: 'var(--series-d)', vals: R.map(r => r.smut) }] }))));
  const lex = [['Mutant', 'une copie du code avec un petit bug volontaire.'], ['Tué', 'au moins un test échoue sur ce bug : bien.'], ['Survivant', 'tous les tests passent malgré le bug : un trou dans les tests.'],
    ['Expiré', 'le bug a créé une boucle infinie ; il compte comme détecté.'], ['Mutation score', 'tués ÷ (tués + survivants) : la vraie qualité des tests.'], ['Couverture', 'lignes exécutées par les tests ; ne dit pas si elles sont vérifiées.']];
  sec.append(h('div', { class: 'grid g2', style: { marginBottom: '16px' } },
    te.w > 0 ? chartCard('Temps humain économisé (estimation)', 'Tout écrire à la main, contre relire et corriger les tests de l\'IA. Hypothèses : 4 min par test et 2 min par correction (réglables dans les paramètres avancés) : une estimation, pas une mesure.',
      hBarChart({ cats: ['Tout écrire à la main', 'Relire et corriger l\'IA'], series: [{ name: 'Minutes', color: 'var(--series-b)', vals: [te.w, te.f] }], fmt: v => `${num(v, 1)} min`, labelW: 190 }),
      `Gain estimé : ${num(te.w - te.f, 1)} min · la machine a travaillé ${num(te.mach, 1)} min en parallèle.`) : h('div'),
    h('div', { class: 'card' }, h('div', { class: 'card-title' }, 'Pour lire ces graphiques'), h('div', { class: 'card-sub' }, 'Les six mots à retenir.'),
      h('dl', { class: 'lex' }, lex.map(([t, d]) => [h('dt', {}, t), h('dd', {}, d)])))));
  return sec;
}

/* ------------------------------------------------------------------ barre latérale */
const NAV = [
  { id: 'home', label: 'Vue d\'ensemble', icon: 'home', group: 'Parcours' },
  { id: 'model', label: 'Modèle IA', icon: 'cpu', step: 1 },
  { id: 'code', label: 'Code à tester', icon: 'code', step: 2 },
  { id: 'run', label: 'Lancer', icon: 'play', step: 3 },
  { id: 'results', label: 'Résultats', icon: 'chart', step: 4 },
  { id: 'compare', label: 'Comparer les runs', icon: 'compare', group: 'Analyse' },
  { id: 'fl', label: 'Localisation de défauts', icon: 'target' },
];
function stepDone(id) { return id === 'model' ? modelReady() : id === 'code' ? codeReady() : id === 'run' ? hasRun() : id === 'results' ? hasRun() : false; }
function renderSidebar() {
  const sb = $('#sidebar'); sb.replaceChildren();
  sb.append(h('div', { class: 'brand' }, h('div', { class: 'logo' }, ico('check')),
    h('div', {}, h('b', {}, 'AI Test Lab'), h('small', {}, 'Tests générés par IA · mutation'))));
  for (const n of NAV) {
    if (n.group) sb.append(h('div', { class: 'nav-label' }, n.group));
    const done = n.step && stepDone(n.id);
    sb.append(h('button', { class: `nav-item ${S.view === n.id ? 'active' : ''}`, onclick: () => go(n.id), type: 'button' },
      ico(n.icon), h('span', { class: 'grow' }, n.label), n.step ? h('span', { class: `dot ${done ? 'done' : ''}` }, done ? ico('check') : String(n.step)) : null));
  }
  const foot = h('div', { class: 'side-foot' });
  if (jobRunning()) {
    foot.append(h('button', { class: 'job-chip', type: 'button', onclick: () => go(S.job.kind === 'fl' ? 'fl' : 'run') },
      h('span', { class: 'spinner' }), h('span', {}, `Run en cours · ${Math.round((S.job.progress?.fraction || 0) * 100)} %`)));
  }
  const dark = document.documentElement.dataset.theme === 'dark';
  foot.append(btn(dark ? 'Mode clair' : 'Mode sombre', toggleTheme, 'ghost', dark ? 'sun' : 'moon'));
  foot.append(h('div', { class: 'tiny faint', style: { padding: '0 12px' } }, 'Interface locale · 127.0.0.1'));
  sb.append(foot);
}
function toggleTheme() {
  const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
  document.documentElement.dataset.theme = next;
  try { localStorage.setItem('aitl.theme', next); } catch (e) { /* ignore */ }
  renderSidebar();
}
function go(view) {
  S.view = view; persist(); closeOverlay(); render();
  $('#main').scrollTo?.(0, 0); window.scrollTo(0, 0);
}

/* ------------------------------------------------------------------ vue : accueil */
function heroArt() {
  const t = document.createElement('template');
  t.innerHTML = `<svg class="hero-art" width="300" height="190" viewBox="0 0 300 190" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
    <rect x="10" y="20" width="84" height="52" rx="12" fill="rgba(255,255,255,.14)"/><path d="M36 38l-9 8 9 8M68 38l9 8-9 8M56 34l-6 24"/>
    <rect x="200" y="20" width="84" height="52" rx="12" fill="rgba(255,255,255,.14)"/><path d="M226 46l9 9 18-20"/>
    <rect x="105" y="118" width="90" height="52" rx="12" fill="rgba(255,255,255,.14)"/><circle cx="130" cy="144" r="6"/><circle cx="150" cy="144" r="6" fill="#fff"/><circle cx="170" cy="144" r="6"/>
    <path d="M98 46h98" stroke-dasharray="4 6"/><path d="M196 46l-7-5M196 46l-7 5"/>
    <path d="M242 76c0 24-20 42-44 56"/><path d="M198 132l9-1M198 132l3-8"/>
    <path d="M102 140c-34-8-52-26-54-60"/><path d="M48 80l-4 9M48 80l8 6"/></svg>`;
  return t.content.firstChild;
}
function viewHome() {
  const steps = [
    ['model', 'Choisir le modèle d\'IA', 'NVIDIA (Nemotron), Ollama en local, Groq, Mistral, OpenAI ou Anthropic. Teste la connexion en un clic.'],
    ['code', 'Choisir le code à tester', 'Les exemples fournis, un fichier .py importé ou du code collé.'],
    ['run', 'Lancer le run', 'L\'IA écrit les tests, on les répare, on les mesure, puis on les renforce.'],
    ['results', 'Lire les résultats', 'Couverture, mutation score, mutants survivants, tests finaux, rapport.'],
  ];
  const last = S.data.runs.find(r => r.kind === 'run');
  return h('div', { class: 'view' },
    h('div', { class: 'hero' }, heroArt(),
      h('h1', {}, 'Des tests unitaires écrits par IA, vérifiés par mutation.'),
      h('p', {}, 'Donne du code Python. Une IA écrit les tests, le mutation testing mesure leur qualité réelle, puis les mutants survivants lui sont renvoyés pour les renforcer.'),
      btn('Commencer', () => go('model'), 'light big', 'arrow')),
    h('div', { class: 'grid g2' },
      h('div', { class: 'steps' }, steps.map(([id, t, d], i) => h('div', { class: `step ${stepDone(id) ? 'done' : ''}`, onclick: () => go(id) },
        h('div', { class: 'n' }, stepDone(id) ? ico('check') : String(i + 1)), h('div', {}, h('b', {}, t), h('span', { class: 'd' }, d)),
        h('span', { class: 'faint' }, ico('arrow'))))),
      h('div', { class: 'stack' },
        h('div', { class: 'card' }, h('div', { class: 'card-title' }, 'Dernier run'),
          last ? h('div', {}, h('div', { class: 'row', style: { margin: '8px 0 14px' } }, h('b', { class: 'mono' }, last.name), pill(last.llm || '—', isMock(last.llm) ? 'warn' : 'accent')),
            h('p', { class: 'muted small', style: { marginBottom: '14px' } }, `${last.modules.length} module(s) : ${last.modules.join(', ')}`),
            btn('Voir les résultats', () => { S.res.name = last.name; go('results'); }, 'primary', 'chart'))
            : h('p', { class: 'muted' }, 'Aucun run pour l\'instant. Lance-en un pour voir apparaître les résultats ici.'))
      )));
}
const gloss = (t, d) => h('details', { class: 'gl' }, h('summary', {}, t), h('p', {}, d));

/* ------------------------------------------------------------------ vue : modèle IA */
const GLYPH = { nvidia: '#76B900', ollama: '#1F2937', groq: '#F55036', openai: '#10A37F', anthropic: '#D97757', mistral: '#FA520F', mock: '#64748B' };
function selectProvider(id) {
  const p = S.data.providers.find(x => x.id === id);
  S.llm.provider = id; S.ping = null;
  S.llm.model = S.data.env.models[id] || p.default_model;
  S.llm.api_key = ''; S.llm.base_url = S.data.env.openai_base_url; S.llm.host = S.data.env.ollama_host;
  if ((id === 'groq' || id === 'nvidia') && S.settings.workers > 1) S.settings.workers = 1;
  persist(); render();
  if (id === 'ollama') detectOllama(true);
}
async function detectOllama(silent) {
  try {
    const r = await api('/api/ollama/models', { host: S.llm.host });
    if (r.ok) {
      S.ollamaModels = r.models;
      if (r.models.length && !r.models.includes(S.llm.model)) S.llm.model = r.models.find(m => /coder/i.test(m)) || r.models[0];
      if (!silent) toast(r.models.length ? `${r.models.length} modèle(s) détecté(s)` : 'Ollama répond, mais aucun modèle n\'est installé', r.models.length ? 'ok' : 'bad');
    } else { S.ollamaModels = []; if (!silent) toast(r.error, 'bad'); S.ollamaError = r.error; }
  } catch (e) { S.ollamaModels = []; }
  persist(); if (S.view === 'model') render();
}
function slider(label, hint, key, min, max, step, fmt = v => v) {
  const out = h('output', {}, fmt(S.settings[key]));
  const inp = h('input', { type: 'range', min, max, step, value: S.settings[key], 'aria-label': label,
    oninput: e => { S.settings[key] = +e.target.value; out.textContent = fmt(+e.target.value); persist(); } });
  return h('div', {}, h('div', { class: 'range-top' }, h('label', { style: { fontWeight: 600, fontSize: '13px' } }, label), out), inp, hint && h('div', { class: 'tiny muted', style: { marginTop: '6px' } }, hint));
}
function segmented(options, value, onchange) {
  return h('div', { class: 'segmented', role: 'group' }, options.map(([v, l]) => h('button', { type: 'button', class: v === value ? 'on' : '', onclick: () => onchange(v) }, l)));
}
function viewModel() {
  const p = spec(), L = S.llm;
  const keyInput = h('input', { class: 'input', type: 'password', placeholder: envKey(p.id) ? 'Clé détectée : laisse vide pour l\'utiliser' : 'Colle ta clé ici', autocomplete: 'off', spellcheck: 'false', value: L.api_key,
    oninput: e => { L.api_key = e.target.value; refreshChecks(); } });
  const eye = h('button', { class: 'btn ghost', type: 'button', 'aria-label': 'Afficher ou masquer la clé', onclick: () => { keyInput.type = keyInput.type === 'password' ? 'text' : 'password'; } }, ico('eye'));
  const modelInput = h('input', { class: 'input mono', list: 'models-list', value: L.model, placeholder: p.default_model || '', spellcheck: 'false',
    oninput: e => { L.model = e.target.value.trim(); persist(); refreshChecks(); } });
  const detected = p.id === 'ollama' && S.ollamaModels;
  const suggestions = detected && S.ollamaModels.length ? S.ollamaModels : p.models;

  const form = h('div', { class: 'stack' },
    h('div', {}, h('div', { class: 'card-title' }, `Configurer ${p.label}`), h('div', { class: 'card-sub' }, p.hint)),
    p.id !== 'mock' && h('label', { class: 'field' }, 'Modèle', modelInput,
      h('datalist', { id: 'models-list' }, suggestions.map(m => h('option', { value: m })))),
    p.id !== 'mock' && suggestions.length > 0 && h('div', {}, h('div', { class: 'tiny muted', style: { marginBottom: '8px' } }, detected && S.ollamaModels.length ? 'Modèles installés sur ton PC' : 'Suggestions'),
      h('div', { class: 'chips' }, suggestions.map(m => h('button', { type: 'button', class: `chip ${m === L.model ? 'on' : ''}`, onclick: () => { L.model = m; persist(); render(); } }, m)))),
    p.id === 'ollama' && h('div', { class: 'row' }, btn('Détecter les modèles installés', () => detectOllama(false), '', 'refresh'),
      detected && !S.ollamaModels.length && pill('Aucun modèle', 'warn')),
    p.id === 'ollama' && detected && !S.ollamaModels.length && callout('warn', h('b', {}, 'Ollama ne répond pas ou n\'a aucun modèle. '), 'Installe Ollama (ollama.com), lance-le, puis dans un terminal :',
      h('div', { class: 'kbd', style: { marginTop: '8px' } }, h('span', {}, 'ollama pull qwen2.5-coder:7b'), btn('', () => copyText('ollama pull qwen2.5-coder:7b'), 'ghost', 'copy'))),
    p.needs_key && h('label', { class: 'field' }, h('span', { class: 'row', style: { gap: '8px' } }, 'Clé d\'API', envKey(p.id) && pill('détectée dans .env', 'ok')),
      h('div', { class: 'input-wrap' }, keyInput, eye), h('span', { class: 'hint' }, 'Gardée en mémoire pour cette session. Écrite sur disque seulement si tu cliques sur « Enregistrer dans .env ».')),
    p.base_url && h('label', { class: 'field' }, 'URL de base (facultatif)', h('input', { class: 'input mono', value: L.base_url, placeholder: 'http://localhost:1234/v1', oninput: e => { L.base_url = e.target.value; persist(); } }),
      h('span', { class: 'hint' }, 'Pour LM Studio, vLLM et tout serveur compatible OpenAI.')),
    p.id === 'ollama' && h('label', { class: 'field' }, 'Adresse du serveur Ollama', h('input', { class: 'input mono', value: L.host, oninput: e => { L.host = e.target.value; persist(); } })),
    h('div', { class: 'row' }, h('button', { class: 'btn primary', type: 'button', disabled: S.pinging, onclick: testConnection }, S.pinging ? h('span', { class: 'spinner' }) : ico('plug'), S.pinging ? 'Test en cours…' : 'Tester la connexion'),
      p.id !== 'mock' && btn('Enregistrer dans .env', confirmSaveEnv, '', 'save')),
    pingResult());

  const side = h('div', {}, h('div', { class: 'card-title', style: { marginBottom: '10px' } }, 'En bref'), h('div', { class: 'facts' }, p.facts.map(([k, v]) => h('div', {}, h('span', {}, k), h('span', {}, v)))),
    p.id === 'mock' && h('div', { style: { marginTop: '14px' } }, mockWarning()),
    p.id === 'groq' && h('div', { style: { marginTop: '14px' } }, callout('', 'Limite gratuite : environ 8 000 tokens par minute sur gpt-oss-20b (entrée + réponse). Le programme réduit tout seul la taille de la réponse et patiente si besoin. Pour de gros modules, préfère Mistral ou Ollama.')),
    p.id === 'nvidia' && h('div', { style: { marginTop: '14px' } }, callout('', 'Nemotron 3 Ultra est un très gros modèle de raisonnement (550 milliards de paramètres) : il réfléchit avant de répondre, donc c\'est plus lent. L\'offre gratuite est limitée en débit, pas en tokens. Garde 1 worker.')),
    p.id === 'mistral' && h('div', { style: { marginTop: '14px' } }, callout('warn', 'Offre gratuite : Mistral peut utiliser tes requêtes pour entraîner ses modèles. N\'envoie pas de code confidentiel.')));

  return h('div', { class: 'view' },
    pageHead('Étape 1', 'Modèle d\'IA', 'Choisis qui écrit les tests. Tu pourras comparer plusieurs modèles dans l\'onglet « Comparer ».'),
    h('div', { class: 'grid auto', style: { marginBottom: '20px', gridTemplateColumns: 'repeat(auto-fill, minmax(190px, 1fr))' } }, S.data.providers.map(x =>
      h('button', { type: 'button', class: `provider ${x.id === p.id ? 'on' : ''}`, onclick: () => selectProvider(x.id), 'aria-pressed': x.id === p.id },
        h('span', { class: 'tick' }, ico('check')), h('div', { class: 'glyph', style: { background: GLYPH[x.id] } }, x.label[0]),
        h('div', {}, h('div', { class: 'name' }, x.label), h('div', { class: 'tag' }, x.tagline)),
        h('div', { class: 'row', style: { gap: '6px' } }, x.badges.map(b => pill(b, b === 'Gratuit' || b === 'Offre gratuite' ? 'ok' : b === 'Pas un LLM' ? 'warn' : ''))),
        envKey(x.id) ? h('div', { class: 'tiny', style: { color: 'var(--ok-text)' } }, '✓ clé détectée') : null))),
    h('div', { class: 'card' }, h('div', { class: 'grid', style: { gridTemplateColumns: 'minmax(0, 1.6fr) minmax(0, 1fr)', gap: '34px' } }, form, side)),
    h('div', { class: 'card' }, settingsPanel()),
    h('div', { class: 'sticky-bar' }, h('div', { id: 'model-check', class: 'row' }, checkLine()), btn('Continuer : choisir le code', () => go('code'), 'primary', 'arrow')));
}
function checkLine() {
  return modelReady() ? [h('span', { class: 'mark ok' }, ico('check')), h('span', {}, `${spec().label}${S.llm.model ? ' · ' + S.llm.model : ''} prêt`)]
    : [h('span', { class: 'mark no' }, ico('x')), h('span', {}, spec().needs_key && !S.llm.api_key && !envKey(S.llm.provider) ? 'Clé d\'API manquante' : 'Choisis un modèle')];
}
function refreshChecks() { const n = $('#model-check'); if (n) n.replaceChildren(...checkLine()); persist(); renderSidebar(); }
function pingResult() {
  const r = S.ping; if (!r) return null;
  return r.ok ? callout('ok', h('b', {}, 'Connexion réussie. '), `Réponse : « ${r.text} »`, r.latency_s ? ` · ${r.latency_s} s` : '')
    : callout('bad', h('b', {}, 'Échec. '), r.error);
}
async function testConnection() {
  S.pinging = true; S.ping = null; render();
  try { S.ping = await api('/api/llm/test', { provider: S.llm.provider, model: S.llm.model, api_key: S.llm.api_key, base_url: S.llm.base_url, host: S.llm.host }); }
  catch (e) { S.ping = { ok: false, error: e.message }; }
  S.pinging = false; render();
}
function confirmSaveEnv() {
  const withKey = !!S.llm.api_key;
  openModal(h('div', {}, h('h3', {}, 'Enregistrer dans .env ?'),
    h('p', { class: 'muted' }, `Le fournisseur (${S.llm.provider}) et le modèle seront écrits dans le fichier .env à la racine du projet${withKey ? ', ainsi que ta clé, en clair' : ''}. Ce fichier est ignoré par git : ne le partage jamais.`),
    h('div', { class: 'row', style: { marginTop: '20px', justifyContent: 'flex-end' } }, btn('Annuler', closeOverlay), btn('Enregistrer', async () => {
      try { await api('/api/env/save', { provider: S.llm.provider, model: S.llm.model, api_key: S.llm.api_key }); closeOverlay(); toast('Réglages enregistrés dans .env'); await loadState(); render(); }
      catch (e) { toast(e.message, 'bad'); }
    }, 'primary'))));
}
function settingsPanel() {
  const s = S.settings, cpu = S.data.env.cpu;
  return h('div', {}, h('div', { class: 'card-title' }, 'Paramètres du run'), h('div', { class: 'card-sub' }, 'Les valeurs par défaut conviennent pour un premier essai.'),
    h('div', { class: 'grid g2', style: { gap: '26px 40px' } },
      slider('Itérations de renforcement', 'Nombre de tours « mutants survivants → IA ».', 'iterations', 0, 6, 1),
      slider('Score de mutation visé', 'Le run s\'arrête dès que ce score est atteint.', 'target_score', 50, 100, 1, v => v + ' %'),
      slider('Tentatives de réparation', 'Corrections demandées à l\'IA pour un test faux.', 'max_repair', 0, 4, 1),
      slider('Mutants envoyés à l\'IA', 'Nombre maximal de survivants par prompt.', 'max_survivors', 5, 60, 5),
      slider('Température', 'Plus bas = plus stable.', 'temperature', 0, 1, 0.1, v => Number(v).toFixed(1)),
      slider('Processus de mutation', `Parallélisme (ton PC : ${cpu} cœurs). Garde 1 avec Groq gratuit.`, 'workers', 1, Math.min(16, cpu), 1),
      h('div', {}, h('div', { class: 'range-top' }, h('label', { style: { fontWeight: 600, fontSize: '13px' } }, 'Moteur de mutation')),
        h('div', { style: { marginTop: '8px' } }, segmented([['builtin', 'Intégré (AST)'], ['mutmut', 'mutmut']], s.engine, v => { s.engine = v; persist(); render(); })),
        h('div', { class: 'tiny muted', style: { marginTop: '8px' } }, 'mutmut fonctionne surtout sous Linux, macOS ou WSL.')),
      h('label', { class: 'switch' }, h('input', { type: 'checkbox', checked: s.hypothesis, onchange: e => { s.hypothesis = e.target.checked; persist(); } }), h('i'), 'Autoriser les tests Hypothesis'),
      S.llm.provider === 'mock' && slider('Erreurs simulées du mock', 'Proportion de valeurs attendues volontairement fausses.', 'mock_error_rate', 0, 50, 5, v => v + ' %')));
}

/* ------------------------------------------------------------------ vue : code à tester */
function modCard(m) {
  const on = S.sel.includes(m.path), bad = !!m.error;
  return h('div', { class: `mod ${on ? 'on' : ''}`, onclick: () => { if (bad) return toast('Ce fichier contient une erreur de syntaxe', 'bad'); toggleSel(m.path); } },
    h('span', { class: `check ${on ? 'on' : ''}` }, ico('check')),
    h('div', {}, h('div', { class: 'nm' }, m.name), h('div', { class: 'st' }, h('span', {}, `${m.lines} lignes`), h('span', {}, `${m.functions} fonctions`), h('span', {}, `${m.classes} classe(s)`),
      m.origin === 'importé' ? pill('importé', 'accent') : null,
      bad ? pill(m.error, 'bad') : null, m.missing_imports?.length ? pill('dépendance absente : ' + m.missing_imports.join(', '), 'warn') : null)),
    btn('Voir le code', e => { e.stopPropagation(); showSource(m); }, 'ghost', 'eye'));
}
function toggleSel(path) { S.sel = S.sel.includes(path) ? S.sel.filter(p => p !== path) : [...S.sel, path]; persist(); render(); }
async function showSource(m) {
  try {
    const r = await api('/api/source?path=' + encodeURIComponent(m.path));
    openDrawer(h('div', {}, h('div', { class: 'row spread', style: { marginBottom: '14px' } }, h('h2', { class: 'mono' }, m.name), btn('Fermer', closeOverlay, 'ghost', 'x')),
      h('div', { class: 'row', style: { marginBottom: '14px' } }, pill(`${m.lines} lignes`), pill(`${m.functions} fonctions`), pill(`${m.classes} classe(s)`)), codeBlock(r.code)));
  } catch (e) { toast(e.message, 'bad'); }
}
async function addUpload(name, code) {
  try {
    const m = await api('/api/targets/upload', { name, code });
    S.imported = [m, ...S.imported.filter(x => x.path !== m.path)];
    if (!m.error && !S.sel.includes(m.path)) S.sel.push(m.path);
    persist(); render(); toast(m.error ? m.error : `${m.name} ajouté`, m.error ? 'bad' : 'ok');
  } catch (e) { toast(e.message, 'bad'); }
}
async function onFiles(files) { for (const f of files) { if (!f.name.endsWith('.py')) { toast(`${f.name} : seuls les fichiers .py sont acceptés`, 'bad'); continue; } await addUpload(f.name, await f.text()); } }
function viewCode() {
  const modes = [['examples', 'Exemples fournis'], ['upload', 'Importer un fichier'], ['paste', 'Coller du code']];
  let body;
  if (S.srcMode === 'examples') body = h('div', { class: 'stack' }, S.data.examples.length ? S.data.examples.map(modCard) : empty('file', 'Aucun exemple trouvé', 'Le dossier examples/targets est introuvable.'));
  else if (S.srcMode === 'upload') {
    const input = h('input', { type: 'file', accept: '.py', multiple: true, hidden: true, onchange: e => onFiles(e.target.files) });
    const dz = h('div', { class: 'dropzone', onclick: () => input.click(),
      ondragover: e => { e.preventDefault(); dz.classList.add('over'); }, ondragleave: () => dz.classList.remove('over'),
      ondrop: e => { e.preventDefault(); dz.classList.remove('over'); onFiles(e.dataTransfer.files); } },
      ico('upload'), h('div', {}, h('b', {}, 'Dépose un fichier .py ici'), ' ou clique pour parcourir'), h('div', { class: 'tiny', style: { marginTop: '6px' } }, 'Un module autonome : ses imports doivent être installés.'));
    body = h('div', { class: 'stack' }, dz, input, S.imported.map(modCard));
  } else {
    const name = h('input', { class: 'input mono', value: 'mon_module.py', 'aria-label': 'Nom du fichier' });
    const ta = h('textarea', { class: 'input', placeholder: 'def add(a, b):\n    return a + b', spellcheck: 'false', 'aria-label': 'Code Python' });
    body = h('div', { class: 'stack' }, h('div', { class: 'card' }, h('div', { class: 'grid', style: { gridTemplateColumns: '1fr', gap: '14px' } },
      h('label', { class: 'field' }, 'Nom du module', name), h('label', { class: 'field' }, 'Code Python', ta),
      h('div', {}, btn('Ajouter ce module', () => ta.value.trim() ? addUpload(name.value || 'mon_module.py', ta.value) : toast('Colle du code d\'abord', 'bad'), 'primary', 'check')))),
      S.imported.map(modCard));
  }
  const n = selectedModules().length;
  return h('div', { class: 'view' },
    pageHead('Étape 2', 'Code à tester', 'Choisis les modules Python dont l\'IA doit écrire les tests. Tu ne fournis aucun test : c\'est l\'IA qui les produit.'),
    h('div', { style: { marginBottom: '18px' } }, segmented(modes, S.srcMode, v => { S.srcMode = v; render(); })), body,
    h('div', { class: 'sticky-bar' }, h('div', { class: 'row' }, h('span', { class: `mark ${n ? 'ok' : 'no'}` }, ico(n ? 'check' : 'x')),
      h('span', {}, n ? `${n} module(s) sélectionné(s) : ${selectedModules().map(m => m.name).join(', ')}` : 'Aucun module sélectionné')),
      btn('Continuer : lancer', () => go('run'), 'primary', 'arrow')));
}

/* ------------------------------------------------------------------ suivi d'un job */
function diagnose(log) {
  if (/NVIDIA_API_KEY manquante|GROQ_API_KEY manquante|MISTRAL_API_KEY manquante|ANTHROPIC_API_KEY manquante|OPENAI_API_KEY manquante|Variable d'environnement .* manquante/i.test(log)) return 'Clé d\'API manquante : renseigne-la dans l\'étape « Modèle IA ».';
  if (/No module named 'openai'/.test(log)) return 'Le SDK OpenAI manque : exécute  pip install openai  puis relance.';
  if (/No module named 'anthropic'/.test(log)) return 'Le SDK Anthropic manque : exécute  pip install anthropic  puis relance.';
  if (/Error code: 401|invalid api key|invalid_api_key/i.test(log)) return 'Clé refusée (401). Vérifie-la dans l\'étape « Modèle IA ».';
  if (/Error code: 404|model_not_found|does not exist/i.test(log)) return 'Modèle introuvable : vérifie son nom dans la liste du fournisseur.';
  if (/Ollama injoignable|Connection refused/i.test(log)) return 'Ollama est injoignable : lance l\'application Ollama puis relance.';
  if (/Connection error|getaddrinfo|Name or service not known|timed out/i.test(log)) return 'Connexion au fournisseur impossible : vérifie ta connexion Internet (ou l\'adresse du serveur).';
  if (/Error code: 413|Request too large|Requête trop grande/i.test(log)) return 'Requête trop grande pour la limite par minute de l\'offre gratuite. Passe à Mistral (limites larges), à un autre modèle Groq (llama-3.3-70b-versatile) ou à Ollama.';
  if (/Error code: 429|rate limit/i.test(log)) return 'Limite de débit atteinte. Le programme réessaie tout seul ; si le run échoue, garde 1 processus ou attends une minute.';
  return null;
}
const STATE_LABEL = { running: ['En cours', 'accent'], done: ['Terminé', 'ok'], failed: ['Échec', 'bad'], stopped: ['Arrêté', 'warn'] };
function colorLog(text) {
  return esc(text).split('\n').map(l => /^\s*!/.test(l) ? `<span class="warn">${l}</span>` : /=>|Rapport|score/.test(l) ? `<span class="hl">${l}</span>` : /^\s*(mutants|couverture)/.test(l) ? `<span class="dim">${l}</span>` : l).join('\n');
}
function renderMonitor(kind) {
  const j = S.job;
  if (!j || j.state === 'idle' || (kind && j.kind !== kind)) return null;
  const [label, cls] = STATE_LABEL[j.state] || ['', ''], p = j.progress || {}, running = j.state === 'running';
  const term = h('div', { class: 'terminal', html: colorLog(j.log || '') });
  const prevTerm = document.querySelector('[data-monitor] .terminal');
  const stick = !prevTerm || prevTerm.scrollTop + prevTerm.clientHeight >= prevTerm.scrollHeight - 30;
  const noSuite = j.state === 'done' && j.no_suite;
  const hint = (j.state === 'failed' || p.warnings || noSuite) ? diagnose((j.log || '') + '\n' + (j.issues || []).join('\n')) : null;
  const node = h('div', { class: 'card', 'data-monitor': '1' },
    h('div', { class: 'row spread' }, h('div', { class: 'row' }, running && h('span', { class: 'spinner', style: { color: 'var(--accent)' } }), h('b', {}, running ? 'Run en cours' : 'Run'), h('span', { class: 'mono muted' }, j.run_name), pill(label, cls)),
      h('div', { class: 'row' }, h('span', { class: 'muted small' }, fmtDur(j.elapsed || 0)), running && btn('Arrêter', stopJob, 'danger', 'stop'))),
    kind !== 'fl' ? h('div', { style: { margin: '16px 0 8px' } }, h('div', { class: `progress ${running ? 'running' : ''}` }, h('i', { style: { width: Math.round((p.fraction || 0) * 100) + '%' } })),
      h('div', { class: 'row spread small muted', style: { marginTop: '8px' } }, h('span', {}, p.step || ''), h('span', {}, `${Math.round((p.fraction || 0) * 100)} %`))) : null,
    kind !== 'fl' && h('div', { class: 'row', style: { gap: '8px', margin: '4px 0 14px' } }, pill(`Module ${Math.min(p.modules_done + (running ? 1 : 0), p.modules_total || 1)}/${p.modules_total || 1}`),
      p.last_score != null && pill(`Dernier score de mutation : ${String(p.last_score).replace('.', ',')} %`, 'accent'), p.warnings ? pill(`${p.warnings} avertissement(s)`, 'warn') : null),
    noSuite && h('div', { style: { marginBottom: '14px' } }, callout('bad', h('b', {}, 'Aucun test n\'a pu être généré. '), 'Le modèle n\'a rien produit d\'exploitable ; consulte le message ci-dessous.')),
    hint && h('div', { style: { marginBottom: '14px' } }, callout(j.state === 'failed' || noSuite ? 'bad' : 'warn', hint)),
    j.state === 'failed' && !hint && h('div', { style: { marginBottom: '14px' } }, callout('bad', 'Le run a échoué. Lis la fin du journal ci-dessous.')),
    term,
    j.state === 'done' && !noSuite && h('div', { class: 'row', style: { marginTop: '16px' } }, btn(kind === 'fl' ? 'Voir la localisation' : 'Voir les résultats', () => { if (kind === 'fl') { S.fl.name = j.run_name; go('fl'); } else { S.res.name = j.run_name; go('results'); } }, 'primary', 'chart')));
  requestAnimationFrame(() => { const t = node.querySelector('.terminal'); if (t && stick) t.scrollTop = t.scrollHeight; else if (t && prevTerm) t.scrollTop = prevTerm.scrollTop; });
  return node;
}
function updateJobUI() {
  renderSidebar();
  for (const slot of document.querySelectorAll('[data-slot]')) { const n = renderMonitor(slot.dataset.slot); slot.replaceChildren(...(n ? [n] : [])); }
}
let pollTimer = null;
function ensurePolling() {
  if (pollTimer) return;
  pollTimer = setInterval(async () => {
    try {
      const prev = S.job; S.job = await api('/api/job');
      if (S.job.state !== 'running') {
        clearInterval(pollTimer); pollTimer = null;
        if (prev && prev.state === 'running') { await loadState(); toast(S.job.state === 'done' ? 'Run terminé' : S.job.state === 'stopped' ? 'Run arrêté' : 'Le run a échoué', S.job.state === 'done' ? 'ok' : 'bad'); render(); return; }
      }
      updateJobUI();
    } catch (e) { /* serveur occupé */ }
  }, 1000);
}
async function stopJob() { try { S.job = await api('/api/job/stop', {}); updateJobUI(); } catch (e) { toast(e.message, 'bad'); } }
async function startRun(payload) {
  try { S.job = await api('/api/run', payload); ensurePolling(); render(); toast('Run lancé'); } catch (e) { toast(e.message, 'bad'); }
}

/* ------------------------------------------------------------------ vue : lancer */
function defaultRunName() { const d = new Date(), t = `${String(d.getHours()).padStart(2, '0')}${String(d.getMinutes()).padStart(2, '0')}`; return slug(`${S.llm.provider}-${S.llm.model || 'demo'}`).slice(0, 40) + '-' + t; }
function llmPayload() { return { provider: S.llm.provider, model: S.llm.model, api_key: S.llm.api_key, base_url: S.llm.base_url, host: S.llm.host }; }
function viewRun() {
  const p = spec(), mods = selectedModules(), s = S.settings, running = jobRunning();
  // le nom automatique suit le modèle choisi tant que tu ne l'as pas modifié à la main
  if (!S.runName || S.runName === S.autoRunName) S.runName = S.autoRunName = defaultRunName();
  const checks = [
    [modelReady(), `Modèle : ${p.label}${S.llm.model ? ' · ' + S.llm.model : ''}`, 'model', 'Choisir'],
    [codeReady(), mods.length ? `Code : ${mods.map(m => m.name).join(', ')}` : 'Aucun module sélectionné', 'code', 'Choisir'],
    [!running, running ? 'Un run est déjà en cours' : 'Aucun autre run en cours', null],
  ];
  const ready = checks.every(c => c[0]);
  const name = h('input', { class: 'input mono', value: S.runName, 'aria-label': 'Nom du run', oninput: e => { S.runName = e.target.value; } });
  const eta = p.id === 'groq' ? 'Avec l\'offre gratuite Groq, prévois des pauses : les limites de tokens par minute ralentissent les gros modules.'
    : p.id === 'ollama' ? 'Avec Ollama, la durée dépend de ton PC : compte plusieurs minutes par module.' : p.id === 'mock' ? 'Démonstration rapide : le moteur mock n\'appelle aucune IA.' : 'Selon le modèle, compte quelques minutes par module.';
  return h('div', { class: 'view' },
    pageHead('Étape 3', 'Lancer le run', 'Vérifie le récapitulatif, donne un nom au run puis lance. Tu peux suivre l\'avancement en direct.'),
    h('div', { class: 'grid g3', style: { marginBottom: '18px' } },
      h('div', { class: 'card' }, h('div', { class: 'muted small' }, 'Modèle'), h('div', { style: { fontWeight: 700, fontSize: '18px', margin: '4px 0' } }, p.label), h('div', { class: 'mono small muted' }, S.llm.model || '—')),
      h('div', { class: 'card' }, h('div', { class: 'muted small' }, 'Code'), h('div', { style: { fontWeight: 700, fontSize: '18px', margin: '4px 0' } }, `${mods.length} module(s)`), h('div', { class: 'small muted' }, mods.map(m => m.name).join(', ') || '—')),
      h('div', { class: 'card' }, h('div', { class: 'muted small' }, 'Réglages'), h('div', { style: { fontWeight: 700, fontSize: '18px', margin: '4px 0' } }, `${s.iterations} itération(s)`), h('div', { class: 'small muted' }, `${s.engine === 'builtin' ? 'moteur intégré' : 'mutmut'} · ${s.workers} processus · cible ${s.target_score} %`))),
    h('div', { class: 'card' }, h('ul', { class: 'checklist' }, checks.map(([ok, t, v, a]) => h('li', {}, h('span', { class: `mark ${ok ? 'ok' : 'no'}` }, ico(ok ? 'check' : 'x')), h('span', {}, t), !ok && v ? btn(a, () => go(v), 'ghost') : null))),
      h('div', { class: 'sep' }), p.id === 'mock' ? mockWarning() : callout('', eta),
      h('div', { class: 'row', style: { marginTop: '18px', alignItems: 'flex-end' } }, h('label', { class: 'field', style: { flex: 1, minWidth: '240px' } }, 'Nom du run', name),
        h('button', { class: 'btn primary big', type: 'button', disabled: !ready, onclick: () => startRun({ kind: 'run', llm: llmPayload(), sources: S.sel, run_name: S.runName,
          settings: { ...s, target_score: s.target_score / 100, mock_error_rate: s.mock_error_rate / 100 } }) }, ico('play'), 'Lancer le run'))),
    h('div', { 'data-slot': 'run', style: { marginTop: '18px' } }, renderMonitor('run')));
}

/* ------------------------------------------------------------------ vue : résultats */
async function loadRun(name) {
  if (S.cache[name]) return S.cache[name];
  S.cache[name] = await api('/api/runs/' + encodeURIComponent(name)); return S.cache[name];
}
function runSelect(runs, current, onchange) {
  return h('select', { class: 'input', style: { width: 'auto', minWidth: '260px' }, 'aria-label': 'Choisir un run', onchange: e => onchange(e.target.value) },
    runs.map(r => h('option', { value: r.name, selected: r.name === current }, `${r.name} · ${r.llm || '—'}`)));
}
function kpi(label, before, after, fmt, opts = {}) {
  const delta = (after - before) * (opts.pts ? 100 : 1);
  return h('div', { class: 'kpi' }, h('div', { class: 'lab' }, label),
    before != null ? h('div', { class: 'ba' }, h('span', { class: 'b' }, fmt(before)), h('span', { class: 'arrow' }, '→'), h('span', { class: 'a' }, fmt(after))) : h('div', { class: 'val' }, fmt(after)),
    before != null && h('div', { class: `delta ${(opts.low ? delta <= 0 : delta >= 0) ? 'up' : 'down'}` }, `${delta >= 0 ? '+' : ''}${delta.toFixed(opts.pts ? 1 : 0).replace('.', ',')}${opts.pts ? ' pts' : ''}`));
}
async function viewResults() {
  const runs = S.data.runs.filter(r => r.kind === 'run');
  const root = h('div', { class: 'view' });
  if (!runs.length) {
    root.append(pageHead('Étape 4', 'Résultats'), empty('chart', 'Aucun résultat pour l\'instant', 'Lance un run : la couverture, le mutation score et les tests finaux apparaîtront ici.', btn('Aller au lancement', () => go('run'), 'primary', 'play')));
    return root;
  }
  if (!S.res.name || !runs.some(r => r.name === S.res.name)) S.res.name = runs[0].name;
  let data;
  try { data = await loadRun(S.res.name); } catch (e) { root.append(callout('bad', e.message)); return root; }
  const m = data.modules, info = runs.find(r => r.name === S.res.name);
  const A = k => mean(m.map(x => +x[k] || 0)), Sm = k => m.reduce((a, x) => a + (+x[k] || 0), 0);
  root.append(pageHead('Étape 4', 'Résultats', null,
    runSelect(runs, S.res.name, v => { S.res.name = v; render(); }),
    data.has_report && btn('Rapport', () => showReport(S.res.name), '', 'file'),
    btn('Exporter en ZIP', () => { location.href = tokenUrl(`/api/runs/${encodeURIComponent(S.res.name)}/zip`); }, '', 'zip')));
  if (isMock(info.llm)) root.append(h('div', { style: { marginBottom: '16px' } }, mockWarning()));
  root.append(h('div', { class: 'grid g4', style: { marginBottom: '16px' } },
    kpi('Mutation score', A('mutation_score_before'), A('mutation_score_after'), pct, { pts: true }),
    kpi('Couverture des lignes', A('line_cov_before'), A('line_cov_after'), pct, { pts: true }),
    kpi('Couverture des branches', A('branch_cov_before'), A('branch_cov_after'), pct, { pts: true }),
    kpi('Mutants survivants', Sm('survivors_before'), Sm('survivors_after'), v => num(v), { low: true })));
  root.append(h('div', { class: 'grid g4', style: { marginBottom: '22px' } },
    h('div', { class: 'kpi' }, h('div', { class: 'lab' }, 'Tests générés'), h('div', { class: 'val' }, num(Sm('tests_after')))),
    h('div', { class: 'kpi' }, h('div', { class: 'lab' }, 'Tests faux au premier essai'), h('div', { class: 'val' }, pct(A('first_run_fail_rate')))),
    h('div', { class: 'kpi' }, h('div', { class: 'lab' }, 'Appels au modèle'), h('div', { class: 'val' }, num(Sm('llm_calls')))),
    h('div', { class: 'kpi' }, h('div', { class: 'lab' }, 'Tokens (entrée + sortie)'), h('div', { class: 'val' }, num((Sm('input_tokens') + Sm('output_tokens')) / 1000, 1), h('small', {}, 'k')))));
  const xs = ['Initial', ...Array.from({ length: Math.max(0, ...m.map(x => x.iterations.length - 1)) }, (_, i) => `Itér. ${i + 1}`)];
  root.append(h('div', { class: 'grid g2', style: { marginBottom: '22px' } },
    h('div', { class: 'card' }, h('div', { class: 'card-title' }, 'Mutation score par module'), h('div', { class: 'card-sub' }, 'Avant et après le renforcement par l\'IA.'),
      barChart({ cats: m.map(x => x.module), series: [{ name: 'Avant', color: 'var(--series-a)', vals: m.map(x => x.mutation_score_before) }, { name: 'Après', color: 'var(--series-b)', vals: m.map(x => x.mutation_score_after) }] })),
    h('div', { class: 'card' }, h('div', { class: 'card-title' }, 'Progression par itération'), h('div', { class: 'card-sub' }, 'Chaque tour renvoie les survivants à l\'IA.'),
      lineChart({ xs, series: m.map((x, i) => ({ name: x.module, color: PALETTE[i % PALETTE.length], vals: xs.map((_, k) => x.iterations[k]?.score ?? null) })) }))));
  try { const sec = insightsSection(await loadInsights(S.res.name)); if (sec) root.append(sec); } catch (e) { /* ancien serveur : on garde les graphiques de base */ }
  root.append(secTitle('Détail par module'));
  root.append(h('div', { class: 'card' }, h('div', { class: 'card-title' }, 'Détail par module'), h('div', { class: 'card-sub' }, 'Clique sur une ligne pour voir les tests finaux et les mutants survivants.'),
    h('div', { class: 'table-wrap' }, h('table', { class: 't' }, h('thead', {}, h('tr', {}, ['Module', 'Tests', 'Lignes', 'Branches', 'Mutation score', 'Survivants', 'Faux 1er essai'].map((c, i) => h('th', { class: i ? 'num' : '' }, c)))),
      h('tbody', {}, m.map(x => h('tr', { class: 'click', onclick: () => showModule(S.res.name, x.module) },
        h('td', { class: 'mono' }, x.module), h('td', { class: 'num' }, `${num(x.tests_before)} → ${num(x.tests_after)}`), h('td', { class: 'num' }, `${pct(x.line_cov_before, 0)} → ${pct(x.line_cov_after, 0)}`),
        h('td', { class: 'num' }, `${pct(x.branch_cov_before, 0)} → ${pct(x.branch_cov_after, 0)}`), h('td', { class: 'num best' }, `${pct(x.mutation_score_before, 0)} → ${pct(x.mutation_score_after)}`),
        h('td', { class: 'num' }, `${num(x.survivors_before)} → ${num(x.survivors_after)}`), h('td', { class: 'num' }, pct(x.first_run_fail_rate, 0)))))))));
  return root;
}
async function showReport(name) {
  try {
    const t = await fetch(tokenUrl(`/api/runs/${encodeURIComponent(name)}/text?p=REPORT.md`)).then(r => r.text());
    openDrawer(h('div', {}, h('div', { class: 'row spread' }, h('h2', {}, 'Rapport du run'), h('div', { class: 'row' },
      btn('Télécharger', () => { location.href = tokenUrl(`/api/runs/${encodeURIComponent(name)}/file?p=REPORT.md&dl=1`); }, '', 'download'), btn('', closeOverlay, 'ghost', 'x'))),
      h('div', { class: 'md', html: md(t) })));
  } catch (e) { toast(e.message, 'bad'); }
}
async function showModule(run, module) {
  let d;
  try { d = await api(`/api/runs/${encodeURIComponent(run)}/module/${encodeURIComponent(module)}`); } catch (e) { return toast(e.message, 'bad'); }
  const data = await loadRun(run), mod = data.modules.find(x => x.module === module);
  const tabs = { tests: 'Tests finaux', surv: `Mutants survivants (${d.survivors.length})`, iter: 'Itérations' };
  const body = h('div', {});
  const draw = tab => {
    body.replaceChildren();
    if (tab === 'tests') body.append(h('div', { class: 'row', style: { marginBottom: '12px' } }, h('span', { class: 'mono muted small' }, d.tests_file), btn('Copier', () => copyText(d.tests), '', 'copy'),
      btn('Télécharger', () => { location.href = tokenUrl(`/api/runs/${encodeURIComponent(run)}/file?p=${encodeURIComponent(module + '/final/' + d.tests_file)}&dl=1`); }, '', 'download')), codeBlock(d.tests || '# Aucun test final'));
    else if (tab === 'surv') body.append(d.survivors.length ? h('div', { class: 'stack' }, callout('', 'Chaque survivant est une modification du code que les tests n\'ont pas détectée. Renvoyés à l\'IA, ils servent à écrire de nouveaux tests.'),
      d.survivors.slice(0, 60).map(s => h('div', { class: 'card', style: { padding: '14px 16px' } }, h('div', { class: 'row', style: { marginBottom: '10px' } }, pill(s.operator, 'accent'), h('b', { class: 'mono' }, s.function || '—'), h('span', { class: 'muted small' }, `ligne ${s.line}`),
        h('span', { class: 'muted small mono' }, `${s.original} → ${s.replacement}`)), diffBlock(s.diff))), d.survivors.length > 60 && h('p', { class: 'muted small' }, `… et ${d.survivors.length - 60} autres.`))
      : empty('check', 'Aucun survivant', 'Tous les mutants ont été détectés par les tests.'));
    else body.append(h('div', { class: 'table-wrap' }, h('table', { class: 't' }, h('thead', {}, h('tr', {}, ['Itération', 'Tests', 'Lignes', 'Branches', 'Mutation score', 'Survivants', 'Statut'].map((c, i) => h('th', { class: i && i < 6 ? 'num' : '' }, c)))),
      h('tbody', {}, mod.iterations.map(i => h('tr', {}, h('td', {}, i.iteration === 0 ? 'Initial' : `Renforcement ${i.iteration}`), h('td', { class: 'num' }, num(i.tests)), h('td', { class: 'num' }, pct(i.line_cov, 0)), h('td', { class: 'num' }, pct(i.branch_cov, 0)),
        h('td', { class: 'num best' }, pct(i.score)), h('td', { class: 'num' }, num(i.survived)), h('td', {}, i.accepted ? pill('retenu', 'ok') : pill(i.note || 'rejeté', 'warn'))))))));
    tabBar.querySelectorAll('button').forEach(b => b.classList.toggle('on', b.dataset.t === tab));
  };
  const tabBar = h('div', { class: 'tabs' }, Object.entries(tabs).map(([k, l]) => h('button', { type: 'button', 'data-t': k, onclick: () => draw(k) }, l)));
  openDrawer(h('div', {}, h('div', { class: 'row spread', style: { marginBottom: '8px' } }, h('h2', { class: 'mono' }, module), btn('Fermer', closeOverlay, 'ghost', 'x')),
    h('div', { class: 'row', style: { marginBottom: '18px' } }, pill(`Score ${pct(mod.mutation_score_before, 0)} → ${pct(mod.mutation_score_after)}`, 'ok'), pill(`${num(mod.tests_after)} tests`), pill(`Lignes ${pct(mod.line_cov_after, 0)}`), pill(`Branches ${pct(mod.branch_cov_after, 0)}`)), tabBar, body));
  draw('tests');
}

/* ------------------------------------------------------------------ vue : comparer */
async function viewCompare() {
  const runs = S.data.runs.filter(r => r.kind === 'run');
  const root = h('div', { class: 'view' }, pageHead('Analyse', 'Comparer les runs', 'Mets plusieurs modèles côte à côte : c\'est le cœur de la justification du choix dans le rapport.'));
  if (runs.length < 2) { root.append(empty('compare', 'Il faut au moins deux runs', 'Lance le même code avec deux modèles différents (par exemple Ollama et Groq), puis reviens ici.', btn('Lancer un run', () => go('run'), 'primary', 'play'))); return root; }
  S.compare = S.compare.filter(n => runs.some(r => r.name === n));
  if (S.compare.length < 2) S.compare = runs.slice(0, Math.min(3, runs.length)).map(r => r.name);
  root.append(h('div', { class: 'card', style: { marginBottom: '18px' } }, h('div', { class: 'card-title' }, 'Runs à comparer'), h('div', { class: 'card-sub' }, 'Sélectionne 2 à 4 runs.'),
    h('div', { class: 'chips' }, runs.map(r => h('button', { type: 'button', class: `chip ${S.compare.includes(r.name) ? 'on' : ''}`, onclick: () => {
      S.compare = S.compare.includes(r.name) ? S.compare.filter(n => n !== r.name) : [...S.compare, r.name].slice(-4); persist(); render(); } }, `${r.name} · ${r.llm || '—'}`)))));
  const sel = S.compare.map(n => runs.find(r => r.name === n)).filter(Boolean);
  const data = await Promise.all(sel.map(r => loadRun(r.name).catch(() => null)));
  const rows = sel.map((r, i) => { const m = data[i]?.modules || [], A = k => mean(m.map(x => +x[k] || 0)), Sm = k => m.reduce((a, x) => a + (+x[k] || 0), 0);
    return { r, m, before: A('mutation_score_before'), after: A('mutation_score_after'), lines: A('line_cov_after'), branches: A('branch_cov_after'), tests: Sm('tests_after'), fail: A('first_run_fail_rate'), tokens: Sm('input_tokens') + Sm('output_tokens'), secs: Sm('llm_seconds') }; });
  if (rows.some(x => isMock(x.r.llm))) root.append(h('div', { style: { marginBottom: '16px' } }, mockWarning()));
  const best = (k, hi = true) => { const v = rows.map(x => x[k]); return hi ? Math.max(...v) : Math.min(...v); };
  const cell = (x, k, f, hi = true) => h('td', { class: `num ${x[k] === best(k, hi) && rows.length > 1 ? 'best' : ''}` }, f(x[k]));
  root.append(h('div', { class: 'card', style: { marginBottom: '18px' } }, h('div', { class: 'table-wrap' }, h('table', { class: 't' },
    h('thead', {}, h('tr', {}, ['Run', 'Modèle', 'Score avant', 'Score après', 'Lignes', 'Branches', 'Tests', 'Faux 1er essai', 'Tokens', 'Temps IA'].map((c, i) => h('th', { class: i > 1 ? 'num' : '' }, c)))),
    h('tbody', {}, rows.map(x => h('tr', {}, h('td', { class: 'mono' }, x.r.name), h('td', {}, x.r.llm || '—'), h('td', { class: 'num' }, pct(x.before)), cell(x, 'after', pct), cell(x, 'lines', pct), cell(x, 'branches', pct),
      h('td', { class: 'num' }, num(x.tests)), cell(x, 'fail', pct, false), h('td', { class: 'num' }, num(x.tokens)), h('td', { class: 'num' }, fmtDur(x.secs)))))))));
  const mods = [...new Set(rows.flatMap(x => x.m.map(y => y.module)))];
  root.append(h('div', { class: 'card' }, h('div', { class: 'card-title' }, 'Mutation score final par module'),
    barChart({ cats: mods, series: rows.map((x, i) => ({ name: x.r.name, color: PALETTE[i % PALETTE.length], vals: mods.map(mm => x.m.find(y => y.module === mm)?.mutation_score_after ?? null) })) })));
  return root;
}

/* ------------------------------------------------------------------ vue : localisation de défauts */
const FL_LABELS = { ochiai: 'Ochiai (SBFL)', tarantula: 'Tarantula (SBFL)', ai_hybrid: 'IA + indice Ochiai', ai_plain: 'IA seule' };
async function viewFL() {
  const root = h('div', { class: 'view' }, pageHead('Bonus', 'Localisation de défauts', 'Des bugs sont injectés dans le code ; on compare deux façons de les retrouver : les formules statistiques (Tarantula, Ochiai) et l\'IA.'));
  const finals = (await api('/api/runs')).finals;
  const mods = allModules().filter(m => !m.error);
  if (!S.fl.module || !mods.some(m => m.path === S.fl.module)) S.fl.module = mods[0]?.path || '';
  const modName = mods.find(m => m.path === S.fl.module)?.name.replace(/\.py$/, '');
  const avail = finals.filter(f => f.module === modName);
  if (!avail.some(f => f.path === S.fl.tests)) S.fl.tests = avail[0]?.path || '';
  const running = jobRunning();
  const ready = modelReady() && S.fl.module && S.fl.tests && !running;
  root.append(h('div', { class: 'card', style: { marginBottom: '18px' } }, h('div', { class: 'card-title' }, 'Lancer une expérience'), h('div', { class: 'card-sub' }, `Modèle utilisé : ${spec().label}${S.llm.model ? ' · ' + S.llm.model : ''} (étape « Modèle IA »).`),
    h('div', { class: 'grid g2', style: { gap: '20px 32px' } },
      h('label', { class: 'field' }, 'Module', h('select', { class: 'input', onchange: e => { S.fl.module = e.target.value; render(); } }, mods.map(m => h('option', { value: m.path, selected: m.path === S.fl.module }, m.name)))),
      h('label', { class: 'field' }, 'Suite de tests de référence', avail.length ? h('select', { class: 'input', onchange: e => { S.fl.tests = e.target.value; } }, avail.map(f => h('option', { value: f.path, selected: f.path === S.fl.tests }, `${f.run} · ${f.llm}`)))
        : h('div', { class: 'callout warn' }, ico('alert'), h('div', {}, 'Aucune suite finale pour ce module. Lance d\'abord un run.'))),
      slider2('Bugs injectés', 'max_bugs', 5, 30, 1), h('div', {}, h('div', { class: 'range-top' }, h('label', { style: { fontWeight: 600, fontSize: '13px' } }, 'Mode de l\'IA')),
        h('div', { style: { marginTop: '8px' } }, segmented([['both', 'Les deux'], ['plain', 'IA seule'], ['hybrid', 'Hybride']], S.fl.ai_mode, v => { S.fl.ai_mode = v; render(); }))),
      h('div', {}, h('div', { class: 'range-top' }, h('label', { style: { fontWeight: 600, fontSize: '13px' } }, 'Gestion des ex æquo')),
        h('div', { style: { marginTop: '8px' } }, segmented([['average', 'Moyenne'], ['worst', 'Pire cas'], ['best', 'Meilleur cas']], S.fl.tie_break, v => { S.fl.tie_break = v; render(); })))),
    h('div', { style: { marginTop: '20px' } }, h('button', { class: 'btn primary big', type: 'button', disabled: !ready, onclick: () => startRun({ kind: 'fl', llm: llmPayload(), source: S.fl.module, tests: S.fl.tests, max_bugs: S.fl.max_bugs, ai_mode: S.fl.ai_mode, tie_break: S.fl.tie_break, settings: S.settings, run_name: 'fl-' + defaultRunName() }) }, ico('target'), 'Lancer l\'expérience'))));
  root.append(h('div', { 'data-slot': 'fl', style: { marginBottom: '18px' } }, renderMonitor('fl')));
  const fls = S.data.runs.filter(r => r.kind === 'fl');
  if (!fls.length) { root.append(empty('target', 'Aucune expérience pour l\'instant', 'Les résultats (Top-N, EXAM) apparaîtront ici après un premier lancement.')); return root; }
  if (!S.fl.name || !fls.some(r => r.name === S.fl.name)) S.fl.name = fls[0].name;
  let d;
  try { d = await api(`/api/runs/${encodeURIComponent(S.fl.name)}/fl`); } catch (e) { root.append(callout('bad', e.message)); return root; }
  const keys = Object.keys(d.aggregate);
  root.append(h('div', { class: 'row spread', style: { margin: '10px 0 14px' } }, h('h2', {}, 'Résultats'), runSelect(fls, S.fl.name, v => { S.fl.name = v; render(); })));
  if (isMock(d.llm)) root.append(h('div', { style: { marginBottom: '16px' } }, mockWarning()));
  root.append(h('div', { class: 'card', style: { marginBottom: '18px' } }, h('div', { class: 'card-title' }, 'Part des bugs retrouvés dans les N premières lignes'), h('div', { class: 'card-sub' }, `${d.bugs.length} bugs injectés dans ${d.target}. Plus haut = mieux.`),
    barChart({ cats: ['Top-1', 'Top-3', 'Top-5', 'Top-10'], series: keys.map((k, i) => ({ name: FL_LABELS[k] || k, color: PALETTE[i % PALETTE.length], vals: ['top1', 'top3', 'top5', 'top10'].map(t => (d.aggregate[k][t + '_pct'] || 0) / 100) })) })));
  root.append(h('div', { class: 'card', style: { marginBottom: '18px' } }, h('div', { class: 'card-title' }, 'Synthèse'), h('div', { class: 'card-sub' }, 'EXAM : part du code à lire avant le bug (plus bas = mieux).'),
    h('div', { class: 'table-wrap' }, h('table', { class: 't' }, h('thead', {}, h('tr', {}, ['Méthode', 'Top-1', 'Top-3', 'Top-5', 'Top-10', 'Rang moyen', 'EXAM moyen'].map((c, i) => h('th', { class: i ? 'num' : '' }, c)))),
      h('tbody', {}, keys.map(k => { const a = d.aggregate[k]; return h('tr', {}, h('td', {}, FL_LABELS[k] || k), ['top1', 'top3', 'top5', 'top10'].map(t => h('td', { class: 'num' }, num(a[t + '_pct'], 1) + ' %')), h('td', { class: 'num' }, num(a.mean_rank, 2)), h('td', { class: 'num' }, num(a.mean_exam, 3))); }))))));
  root.append(h('div', { class: 'card' }, h('div', { class: 'card-title' }, 'Détail par bug'), h('div', { class: 'card-sub' }, 'Rang de la ligne fautive pour chaque méthode (plus bas = mieux).'),
    h('div', { class: 'table-wrap' }, h('table', { class: 't' }, h('thead', {}, h('tr', {}, ['Bug', 'Ligne', 'Tests ✗/✓', ...keys.map(k => FL_LABELS[k] || k)].map((c, i) => h('th', { class: i ? 'num' : '' }, c)))),
      h('tbody', {}, d.bugs.map(b => h('tr', {}, h('td', { class: 'mono small' }, b.id), h('td', { class: 'num' }, b.line), h('td', { class: 'num' }, `${b.failed_tests}/${b.passed_tests}`), keys.map(k => h('td', { class: 'num' }, num(b.methods[k]?.rank, 1))))))))));
  return root;
}
function slider2(label, key, min, max, step) {
  const out = h('output', {}, S.fl[key]);
  return h('div', {}, h('div', { class: 'range-top' }, h('label', { style: { fontWeight: 600, fontSize: '13px' } }, label), out),
    h('input', { type: 'range', min, max, step, value: S.fl[key], 'aria-label': label, oninput: e => { S.fl[key] = +e.target.value; out.textContent = e.target.value; } }));
}

/* ------------------------------------------------------------------ rendu principal */
let renderSeq = 0;
async function render() {
  const seq = ++renderSeq;
  renderSidebar();
  const main = $('#main');
  const views = { home: viewHome, model: viewModel, code: viewCode, run: viewRun, results: viewResults, compare: viewCompare, fl: viewFL };
  let node;
  try { node = await (views[S.view] || viewHome)(); } catch (e) { node = callout('bad', `Erreur d'affichage : ${e.message}`); }
  if (seq !== renderSeq) return;
  main.replaceChildren(node);
  if (S.job && S.job.state === 'running') ensurePolling();
}
async function loadState() {
  S.data = await api('/api/state');
  S.job = S.data.job;
}
async function init() {
  try { document.documentElement.dataset.theme = localStorage.getItem('aitl.theme') || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'); } catch (e) { /* ignore */ }
  try { await loadState(); } catch (e) { $('#main').append(h('div', { class: 'card' }, h('h2', {}, 'Connexion impossible'), h('p', { class: 'muted' }, 'Recharge la page, ou relance « python -m aitestgen ui ».'))); return; }
  restore();
  const env = S.data.env;
  const ids = S.data.providers.map(p => p.id);
  if (!ids.includes(S.llm.provider)) S.llm.provider = 'ollama';
  if (!localStorage.getItem(STORE) && ids.includes(env.llm_provider)) S.llm.provider = env.llm_provider;
  const p = spec();
  if (!S.llm.model) S.llm.model = env.models[p.id] || env.models.any || p.default_model;
  if (!S.llm.host) S.llm.host = env.ollama_host;
  if (!S.llm.base_url) S.llm.base_url = env.openai_base_url;
  S.sel = S.sel.filter(path => allModules().some(m => m.path === path));
  if (!S.sel.length && S.data.examples.length) S.sel = [S.data.examples[0].path];
  if (S.llm.provider === 'ollama') detectOllama(true);
  render();
}
init();
