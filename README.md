# Web de ianivillage.com

Web de **Iani Village**, espacio de retiros de consciencia en plena naturaleza gallega (Churío, Irixoa, A Coruña). Es una web estática hecha a mano (27/11/2026): HTML, una hoja de estilo y un pequeño script, sin WordPress, sin dependencias y sin nada de terceros (las fuentes están alojadas en el propio repositorio).

## Verla en local

No hace falta instalar nada salvo Python 3 (viene con macOS y casi todas las distribuciones de Linux):

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Después abre <http://127.0.0.1:8000/> en el navegador. Se para con `Ctrl+C`.

## Pruebas

Un solo comando lanza todas:

```sh
sh pruebas/ejecutar.sh
```

- `pruebas/comprobar.py` (solo Python 3, sin instalar nada):
  - HTML bien anidado, `lang="es"` y texto de verdad en castellano (avisa si un párrafo está en gallego o en inglés), `<title>` y un único `<h1>` por página.
  - Enlaces e imágenes internos que existen, anclas (`#algo`) que apuntan a un `id` real, imágenes con `alt`, `width` y `height`, `target="_blank"` con `rel="noopener"`, JSON-LD válido, `url()` del CSS y ningún `console.log` olvidado.
  - SEO de las páginas indexables: título y descripción únicos, `canonical`, Open Graph completo (con `og:url` igual al `canonical`), `sitemap.xml` con exactamente esas páginas y `robots.txt` apuntando al sitemap.
  - Contraste AA (4,5:1) de los pares de colores de marca que usa `estilo.css`. Si se cambia un color en `:root`, la prueba avisa si deja de cumplir.
- `pruebas/navegador.cjs` (Node.js con [Playwright](https://playwright.dev/)): abre la portada y los textos legales en Chromium a 360, 390, 768, 1280 y 1440 px de ancho y comprueba que no hay errores de JavaScript ni recursos que fallen, que nada se sale de la pantalla ni hay desplazamiento horizontal y que el primer `Tab` lleva a «Saltar al contenido». Si Playwright no está instalado, `ejecutar.sh` la omite y lo avisa.

Las dos terminan con código de error si encuentran algún problema.

## Cómo se publica

Con GitHub Pages, desde la carpeta **`docs/`** de la rama `main`: lo que se sube a `main` está en la web en uno o dos minutos. El dominio propio está en `docs/CNAME` y `docs/.nojekyll` evita que GitHub procese los archivos con Jekyll. No hay paso de compilación.

## Estructura

```
docs/                      la web publicada
  index.html               la portada, solo con el contenido: es el archivo que se toca para cambiar textos
  estilo.css               todo el diseño, compartido por todas las páginas; colores y tamaños al principio, en :root
  dia.js                   el sol que sube y se pone con el desplazamiento y el botón flotante de WhatsApp
                           (sin él la web funciona igual)
  img/                     ilustraciones propias (alba, ocaso, noche, estrellas), emblema vectorizado,
                           imagen para compartir (compartir.jpg) e iconos
  fuentes/                 Fraunces y Alegreya Sans (licencia libre OFL, ver LICENCIAS.txt)
  aviso-legal/             textos legales, con la misma cabecera, pie y estilo
  politica-de-privacidad/
  404.html                 página de «no existe»
  home/ category/ 2026/    redirecciones de direcciones antiguas de WordPress a la portada
  media/ thethirdwave/
  CNAME, robots.txt, sitemap.xml
pruebas/                   pruebas automáticas (ver arriba)
_OLD/                      herramientas y contenido de las copias anteriores de WordPress;
                           la web actual no depende de nada de aquí
```

## Cambiar un texto

1. Entra en <https://github.com/moguritto/ianivillage-web> y abre `docs/index.html`.
2. Pulsa el lápiz (**Edit this file**, «Editar este archivo»), busca el texto (`Ctrl+F`) y cámbialo. Toca solo lo que está entre `>` y `<`.
3. Pulsa **Commit changes…** («Confirmar cambios…») y otra vez **Commit changes**.

## Añadir una página nueva

Copia `docs/aviso-legal/index.html` como base (cabecera, pie y estilo ya vienen), cambia el contenido de `<main>` y usa las clases que ya existen en `estilo.css` (`ancho`, `cabeza`, `entrada`, `boton`, `enlace`, `oscuro`, `legal`). No hace falta CSS nuevo para una página de texto. Añádela a `sitemap.xml` si debe aparecer en buscadores y pasa las pruebas.

## Pendiente de confirmar por Mannu

- Duración de la inmersión: la web dice cinco días (la antigua decía «7 días» en el título y «cinco» en el texto).
- El orden de «Un día en Iani Village» es un ejemplo montado con las actividades que ya figuraban en la web.
- Solo figura el teléfono 644 63 26 63. La web antigua mostraba además el 666 60 62 60.
- La política de privacidad habla de formulario de contacto y boletín, que la web no tiene, menciona las actividades «de Teots» y conserva una nota de plantilla («poner un enlace a la operación de tratamiento»). Conviene ajustarla.
- Faltan fotos reales del lugar. Hoy todo son ilustraciones.

## Publicar con el dominio propio

Los pasos para apuntar ianivillage.com a GitHub Pages desde IONOS (sin perder el correo) están en [`DESPLIEGUE.md`](DESPLIEGUE.md). Lo que queda por hacer, en [`PENDIENTE.md`](PENDIENTE.md).
