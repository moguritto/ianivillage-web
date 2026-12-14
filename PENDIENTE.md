# Pendiente · ianivillage-web

Actualizado: 14-12-2026. Para que cualquier persona o IA pueda seguir sin contexto.

## Estado

- Web estática en castellano en `docs/` (portada hecha a mano «un día en Iani Village»), lista para GitHub Pages. Las pruebas de `pruebas/` dan «Todo bien: 9 páginas HTML revisadas».
- Redirecciones de las direcciones antiguas del WordPress ya hechas; sitemap, robots y 404 correctos.
- PR abiertos, en cadena (fusionar en este orden):
  1. [#1 Mejoras de calidad](https://github.com/moguritto/ianivillage-web/pull/1) · https://github.com/moguritto/ianivillage-web/pull/1 → `main`
  2. [#2 Propuestas para decidir](https://github.com/moguritto/ianivillage-web/pull/2) · https://github.com/moguritto/ianivillage-web/pull/2 → rama de #1 (CSP, privacidad real, aviso legal)
  3. PR de `mejoras/despliegue-y-redirecciones` → rama de #2 (este: `DESPLIEGUE.md` y este archivo)

## Decide Mannu

- Los datos personales del titular publicados en el aviso legal (también quedan en `_OLD/` y en el historial).
- La política de privacidad de #2 es un borrador: necesita revisión legal, sobre todo por los datos de salud que alguien pueda contar al escribir (art. 9 RGPD).
- Si activas la CSP de #2.
- Cuándo cambiar el DNS en IONOS (`DESPLIEGUE.md`).

## Siguiente paso técnico

- Tras cambiar el DNS: revisar en Search Console las direcciones antiguas que den 404 y añadir su redirección como `docs/home/index.html`.
- No hay política de cookies porque la web no usa cookies ni analítica; si se añaden, hará falta.
