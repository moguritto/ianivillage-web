# Web de ianivillage.com

Web hecha a mano (27/11/2026). Sustituye a la copia de WordPress, que traía fotos, precios y textos de plantilla de otro centro. Se publica sola con GitHub Pages desde **`docs/`**: lo que se sube a `main` está en la web en uno o dos minutos.

## Qué hay en `docs/`

- `index.html`: la portada, solo con el contenido. Es el archivo que se toca para cambiar textos.
- `estilo.css`: todo el diseño, compartido por todas las páginas. Los colores y tamaños están al principio, en `:root`.
- `dia.js`: el sol que sube y se pone con el scroll y el botón de WhatsApp. Sin él la web funciona igual.
- `img/`: ilustraciones propias (`alba.svg`, `ocaso.svg`, `noche.svg`, `estrellas.svg`), el emblema vectorizado (`emblema.svg`), la imagen para compartir (`compartir.jpg`) y los iconos.
- `fuentes/`: Fraunces y Alegreya Sans, alojadas aquí (licencia libre OFL, ver `LICENCIAS.txt`). No se carga nada de terceros.
- `aviso-legal/`, `politica-de-privacidad/`, `404.html`: mismas piezas y mismo estilo.
- `home/`, `category/`, `2026/`, `media/`, `thethirdwave/`: redirecciones de direcciones antiguas a la portada.

## Cambiar un texto

1. Entra en https://github.com/moguritto/ianivillage-web y abre `docs/index.html`.
2. Pulsa el lápiz (**Edit this file**), busca el texto (Ctrl+F) y cámbialo. Toca solo lo que está entre `>` y `<`.
3. Pulsa **Commit changes…** y otra vez **Commit changes**.

## Añadir una página nueva

Copia `aviso-legal/index.html` como base (cabecera, pie y estilo ya vienen), cambia el contenido de `<main>` y usa las clases que ya existen en `estilo.css` (`ancho`, `cabeza`, `entrada`, `boton`, `enlace`, `oscuro`). No hace falta CSS nuevo para una página de texto.

## Pendiente de confirmar por Mannu

- Duración de la inmersión: la web dice cinco días (la antigua decía «7 días» en el título y «cinco» en el texto).
- El orden de «Un día en Iani Village» es un ejemplo montado con las actividades que ya figuraban en la web.
- Solo figura el teléfono 644 63 26 63. La web antigua mostraba además el 666 60 62 60.
- La política de privacidad habla de formulario y boletín, que la web no tiene. Conviene ajustarla.
- Faltan fotos reales del lugar. Hoy todo son ilustraciones.

## Lo que ya no se usa

`scripts/` y `contenido/` son de las copias anteriores de WordPress. La web actual no depende de ellos.
