// Prueba en navegador (Chromium con Playwright) de las páginas principales.
// Uso:  node pruebas/navegador.cjs
// Sirve docs/ en un puerto local (solo 127.0.0.1) y comprueba, a 360, 390, 768, 1280 y 1440 px de ancho:
//   - que no hay errores de JavaScript ni recursos que fallen al cargar,
//   - que no hay desplazamiento horizontal ni elementos que se salgan de la pantalla,
//   - que el enlace «Saltar al contenido» es el primer elemento al pulsar Tab,
//   - que la política de seguridad de contenidos (CSP) no bloquea nada.
const { chromium } = require('playwright');
const http = require('http');
const fs = require('fs');
const path = require('path');

const DOCS = path.join(__dirname, '..', 'docs');
const TIPOS = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript',
  '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.woff2': 'font/woff2',
  '.xml': 'application/xml', '.txt': 'text/plain' };
const PAGINAS = ['/', '/aviso-legal/', '/politica-de-privacidad/'];
// Además se visitan una redirección antigua y la 404 para comprobar la CSP.
const OTRAS = ['/home/', '/no-existe/'];
// Móvil pequeño, móvil, tableta, portátil y escritorio.
const ANCHOS = [['360 px', 360, 740], ['390 px', 390, 844], ['768 px', 768, 1024], ['1280 px', 1280, 800], ['1440 px', 1440, 900]];

const servidor = http.createServer((pet, res) => {
  let ruta = decodeURIComponent(pet.url.split('?')[0]);
  if (ruta.endsWith('/')) ruta += 'index.html';
  const archivo = path.join(DOCS, path.normalize(ruta));
  if (!archivo.startsWith(DOCS) || !fs.existsSync(archivo) || fs.statSync(archivo).isDirectory()) {
    res.writeHead(404, { 'content-type': TIPOS['.html'] });
    return res.end(fs.readFileSync(path.join(DOCS, '404.html')));
  }
  res.writeHead(200, { 'content-type': TIPOS[path.extname(archivo)] || 'application/octet-stream' });
  res.end(fs.readFileSync(archivo));
});

servidor.listen(0, '127.0.0.1', async () => {
  const base = `http://127.0.0.1:${servidor.address().port}`;
  const problemas = [];
  const navegador = await chromium.launch();
  try {
    for (const [nombre, ancho, alto] of ANCHOS) {
      const pagina = await navegador.newPage({ viewport: { width: ancho, height: alto } });
      let actual = '';
      pagina.on('pageerror', e => problemas.push(`${nombre} ${actual}: error de JavaScript: ${e.message}`));
      pagina.on('response', r => { if (r.status() >= 400 && !(actual === '/no-existe/' && r.status() === 404 && r.request().isNavigationRequest())) problemas.push(`${nombre} ${actual}: ${r.status()} en ${r.url().replace(base, '')}`); });
      pagina.on('requestfailed', r => problemas.push(`${nombre} ${actual}: no carga ${r.url().replace(base, '')}`));
      await pagina.exposeFunction('avisaCSP', d => problemas.push(`${nombre} ${actual}: la CSP bloquea ${d}`));
      await pagina.addInitScript(() => document.addEventListener('securitypolicyviolation',
        e => window.avisaCSP(`${e.violatedDirective} ${e.blockedURI || ''}`)));
      for (const u of PAGINAS) {
        actual = u;
        await pagina.goto(base + u, { waitUntil: 'networkidle' });
        await pagina.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
        await pagina.waitForTimeout(300);
        const sobra = await pagina.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
        if (sobra > 0) problemas.push(`${nombre} ${u}: desplazamiento horizontal de ${sobra}px`);
        const fuera = await pagina.evaluate(() => [...document.querySelectorAll('body *')]
          .filter(e => { const r = e.getBoundingClientRect(); return r.width && (r.right > innerWidth + 1 || r.left < -1) && !e.closest('.escena, .salto'); })
          .map(e => `<${e.tagName.toLowerCase()} class="${e.className}">`).slice(0, 5));
        if (fuera.length) problemas.push(`${nombre} ${u}: se sale de la pantalla: ${fuera.join(', ')}`);
        await pagina.evaluate(() => window.scrollTo(0, 0));
        await pagina.keyboard.press('Tab');
        const primero = await pagina.evaluate(() => document.activeElement && document.activeElement.className);
        if (primero !== 'salto') problemas.push(`${nombre} ${u}: el primer Tab no va a «Saltar al contenido»`);
      }
      for (const u of OTRAS) {
        actual = u;
        await pagina.goto(base + u, { waitUntil: 'networkidle' });
        await pagina.waitForTimeout(200);
      }
      await pagina.close();
    }
  } finally {
    await navegador.close();
    servidor.close();
  }
  if (problemas.length) {
    console.log(`${problemas.length} problema(s):`);
    problemas.forEach(p => console.log('  -', p));
    process.exitCode = 1;
  } else {
    console.log(`Todo bien en el navegador: ${PAGINAS.length} páginas a ${ANCHOS.length} anchos de pantalla.`);
  }
});
