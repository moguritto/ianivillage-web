# Despliegue de ianivillage.com

Guía para pasar **ianivillage.com** de WordPress (IONOS) a esta web estática en **GitHub Pages**, sin cortes y sin perder el correo. Nadie ha tocado todavía el DNS ni los ajustes de GitHub: todos los pasos los haces tú, en este orden.

> **Antes de nada:** fusiona primero los PR abiertos de este repositorio (ver `PENDIENTE.md`), para que `main` tenga la versión buena de `docs/`.

## 1. Comprobar la web en la dirección de prueba

1. En GitHub, abre https://github.com/moguritto/ianivillage-web/settings/pages (**Settings → Pages**, «Ajustes → Páginas»).
2. En **Build and deployment** («Compilación y despliegue»), **Source** («Origen»): **Deploy from a branch** («Desplegar desde una rama»).
3. **Branch** («Rama»): `main` y carpeta `/docs`. Pulsa **Save** («Guardar»).
4. Si todavía no quieres que el dominio apunte aquí, deja el campo **Custom domain** («Dominio personalizado») vacío y revisa la web en https://moguritto.github.io/ianivillage-web/ (puede que algunas rutas absolutas, como las de la 404, solo funcionen bien con el dominio propio).

## 2. Proteger el dominio en GitHub (recomendado)

En https://github.com/settings/pages (**Settings → Pages** de tu cuenta, no del repositorio) pulsa **Add a domain** («Añadir un dominio») y escribe `ianivillage.com`. GitHub te dará un registro **TXT** para IONOS. Sirve para que nadie más pueda usar tu dominio en GitHub Pages.

## 3. Cambiar el DNS en IONOS

Entra en IONOS → **Dominios y SSL** → `ianivillage.com` → **DNS**. Antes de tocar nada, **haz una captura de pantalla de todos los registros actuales** (para poder volver atrás).

**No borres** los registros **MX**, ni los **TXT** de SPF/DKIM/DMARC, ni nada que diga `mail`, `autodiscover` o `_domainkey`: son el correo. Solo se cambian estos:

| Tipo | Nombre de host | Valor | Qué hacer |
|---|---|---|---|
| A | `@` | 185.199.108.153 | sustituye el A actual (el de IONOS/WordPress) |
| A | `@` | 185.199.109.153 | añadir |
| A | `@` | 185.199.110.153 | añadir |
| A | `@` | 185.199.111.153 | añadir |
| AAAA | `@` | 2606:50c0:8000::153, 2606:50c0:8001::153, 2606:50c0:8002::153, 2606:50c0:8003::153 | sustituye los AAAA de IONOS, si los hay (uno por valor) |
| CNAME | `www` | `moguritto.github.io` | sustituye el de `www` |
| TXT | el que indique GitHub en el paso 2 | el que indique GitHub | añadir |

Comprueba estos valores en la ayuda oficial de GitHub antes de escribirlos: [Administrar un dominio personalizado](https://docs.github.com/es/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site) · https://docs.github.com/es/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site

## 4. Activar el dominio y HTTPS en GitHub

1. Vuelve a **Settings → Pages** del repositorio. En **Custom domain** escribe `ianivillage.com` y **Save**. (El archivo `docs/CNAME` ya contiene `ianivillage.com`.)
2. Espera a que la comprobación salga en verde (de minutos a unas horas).
3. Marca **Enforce HTTPS** («Forzar HTTPS»). Si sale en gris, espera: el certificado tarda hasta 24 h.

## 5. Comprobar

- https://ianivillage.com/ y https://www.ianivillage.com/ abren la web nueva con candado.
- Una dirección inventada (https://ianivillage.com/no-existe/) muestra la página 404 propia.
- Envía y recibe un correo de prueba en tu dirección del dominio.
- En [Google Search Console](https://search.google.com/search-console) · https://search.google.com/search-console, envía `https://ianivillage.com/sitemap.xml`.

## Direcciones antiguas

`/home/`, `/category/`, `/thethirdwave/`, `/2026/` y `/media/` (las del WordPress) ya redirigen a la portada. GitHub Pages no admite redirecciones de servidor (301): son páginas con `meta refresh` y `canonical`, que Google acepta. Si activas la CSP del PR #2 y cambias el script de esas páginas, recalcula su hash (las pruebas lo avisan).

## Volver atrás

Si algo falla, restaura en IONOS los registros A/AAAA/CNAME de la captura del paso 3. El WordPress sigue intacto en IONOS mientras no lo apagues. **No apagues WordPress hasta que lleve una semana funcionando la web nueva.**

