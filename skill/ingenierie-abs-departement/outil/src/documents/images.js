/* Conversion d'un dessin SVG en image PNG, dans le navigateur, sans rien envoyer. */
(function (A) {
  'use strict';
  const memoire = new Map();
  async function png(svg, largeur, fond = '#fff') {
    const cle = largeur + fond + svg; if (memoire.has(cle)) return memoire.get(cle);
    const [, , , w, h] = svg.match(/viewBox="([\d.-]+) ([\d.-]+) ([\d.]+) ([\d.]+)"/).map(Number);
    const img = new Image(); img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
    await img.decode();
    const c = document.createElement('canvas'); c.width = largeur; c.height = Math.round(largeur * h / w);
    const g = c.getContext('2d'); if (fond) { g.fillStyle = fond; g.fillRect(0, 0, c.width, c.height); } g.drawImage(img, 0, 0, c.width, c.height);
    const b = await new Promise((ok, ko) => c.toBlob((x) => (x ? ok(x) : ko(new Error('E-IMAGE-01'))), 'image/png'));
    const r = { octets: new Uint8Array(await b.arrayBuffer()), url: c.toDataURL('image/png'), l: c.width, h: c.height };
    memoire.set(cle, r); if (memoire.size > 80) memoire.delete(memoire.keys().next().value);
    return r;
  }
  const octets = (url) => { const s = atob(url.split(',')[1]), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); return u; };
  A.IMG = { png, octets };
})(globalThis.ABS = globalThis.ABS || {});
