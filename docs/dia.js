/* Iani Village · el día avanza con el scroll.
   El sol sube en la portada, se pone en el ocaso y el botón de WhatsApp pasa de sol a luna. */
(() => {
  const alba = document.querySelector('.alba');
  const ocaso = document.querySelector('.ocaso');
  const flot = document.querySelector('.flotante');
  const fin = document.querySelector('#contacto');
  const horas = [...document.querySelectorAll('[data-hora]')].filter(e => e !== flot);
  const quieto = matchMedia('(prefers-reduced-motion: reduce)');
  const entre = (v, a, b) => Math.min(b, Math.max(a, v));
  let pendiente = false;

  const pinta = () => {
    pendiente = false;
    const vh = innerHeight, y = scrollY;
    if (flot) {
      let hora = 'alba';
      for (const s of horas) if (s.getBoundingClientRect().top <= vh * 0.85) hora = s.dataset.hora;
      flot.dataset.hora = hora;
      const lejosDelFin = !fin || fin.getBoundingClientRect().top > vh * 0.6;
      flot.classList.toggle('visible', y > vh * 0.6 && lejosDelFin);
    }
    if (quieto.matches) return;
    if (alba) alba.style.setProperty('--s', entre(y / (alba.offsetHeight || 1), 0, 1).toFixed(3));
    if (ocaso) {
      const r = ocaso.getBoundingClientRect();
      ocaso.style.setProperty('--s', entre((vh - r.top) / (vh + r.height), 0, 1).toFixed(3));
    }
  };
  const pide = () => { if (!pendiente) { pendiente = true; requestAnimationFrame(pinta); } };
  addEventListener('scroll', pide, { passive: true });
  addEventListener('resize', pide, { passive: true });
  pide(); // primera pintura en el siguiente fotograma: evita un reflujo forzado al cargar
})();
