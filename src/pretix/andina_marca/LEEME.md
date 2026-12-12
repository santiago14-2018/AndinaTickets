# Marca de AndinaTickets

Todo lo que cambia la cara de pretix por la de AndinaTickets, en un solo lugar. Django busca
**primero acá** y después en pretix (`ANDINA_MARCA_DIR` en `src/pretix/_base_settings.py`), así
que los archivos de pretix quedan intactos y las actualizaciones de pretix no chocan.

| Carpeta o archivo | Qué hay | Cómo se arma |
|---|---|---|
| `logo/v1/` | Los dibujos del diseñador, tal cual (versión 1, 12/12/2026): ticket con el volcán Llullaillaco. Todo lo demás sale de acá. El zip original está en `privado/marca/v1/`. | El diseñador |
| `static/pretixbase/`, `static/pretixpresale/` | Íconos de la pestaña (favicon), logos del login, del panel y de las páginas de error, íconos del celular y el logo de los boletos PDF. Tienen **los mismos nombres que los de pretix** (por ejemplo `pretixbase/img/pretix-logo.svg`) para reemplazarlos sin tocar plantillas. | `generar_marca.py` |
| `static/fonts/bricolage/` | Letra de la marca, **Bricolage Grotesque** (licencia SIL OFL 1.1, ver `OFL.txt`): la variable completa en `.woff2` para el navegador y `.ttf` fijas para los PDF. | Bajada de Google Fonts el 10/10/2026 |
| `static/andina_marca/logo-*` | El logo para otros programas y documentos: `logo-horizontal.svg` (la entrega, para tamaños grandes), `logo-compacto.svg` y `.png` (barras, PDF), `logo-compacto-blanco.svg` (fondos oscuros) y `logo-redes.png` (1200 × 630, al compartir un enlace). | `generar_marca.py` |
| `static/andina_marca/marca.css` | Estilo de la barra de arriba de la tienda. | A mano |
| `templates/` | Plantillas que reemplazan a las de pretix (pie y línea separadora de los correos, página de inicio `/`, el campo para subir imágenes y archivos del panel `pretixbase/forms/widgets/thumbnailed_file_input.html`, con "Sin imagen" y vista previa de `static/andina_marca/archivo.js`; los agregados del editor de entradas (buscador de la lista "Contenido" y "Volver al fondo original") están en `static/andina_marca/editor_entradas.js`) y las nuestras (`andina_marca/barra_tienda.html`, `andina_marca/email_letra.html`). | A mano |
| `locale/es/` | Las frases en castellano de pretix que nombran al sistema ("su cuenta de pretix" → "su cuenta de AndinaTickets") y algunas correcciones de su traducción ("Claro" → "Limpiar", "Proveído por pretix" → "Provisto por AndinaTickets"), en `django.po` y en `djangojs.po` (pantallas con JavaScript). El resto de la traducción sigue siendo la de pretix. | `generar_textos.py` |
| `locale/es_419/` | El español latinoamericano, que mandan muchos celulares. Pretix tradujo ahí solo 303 frases de 6419, varias mal ("basedo en pretix"), y tapaban a las del español general: se reemplazan por esas. Lo que falta, Django lo toma del español general. | `generar_textos.py` |
| `apps.py`, `signals.py` | La app `pretix.andina_marca`: registra la letra en pretix (para tiendas, boletos y facturas) y hace que los diseños de boleto nuevos salgan con ella. | A mano |

## Cambiar el logo

1. Poner los SVG nuevos en `logo/v2/` (mismos nombres que en `logo/v1/`) y cambiar `VERSION` en
   `generar_marca.py`.
2. Generar (desde la carpeta del repositorio; usa un contenedor descartable):

   ```bash
   MSYS_NO_PATHCONV=1 docker run --rm -v "$PWD/src/pretix/andina_marca:/marca" python:3.13-slim sh -c "pip install -q pillow resvg-py && python /marca/generar_marca.py"
   ```

3. Cambiar `?v=andina-v1` por `?v=andina-v2` en las plantillas (`grep -rl "v=andina-v1" src/pretix`): así
   los navegadores no siguen mostrando el logo anterior, que guardan un tiempo.
4. Copiar los archivos a la cartelera y a Liquidaciones (desde la misma carpeta):

   ```bash
   M=src/pretix/andina_marca/static; C=../AndinaTickets-Cartelera/public; L=../AndinaTickets-Liquidaciones/liquidaciones/static/marca
   for d in "$C" "$L"; do
     cp $M/pretixbase/img/pretix-icon.svg "$d/favicon.svg"; cp $M/pretixbase/img/favicon.ico "$d/"
     cp $M/pretixbase/img/icons/apple-touch-icon.png "$d/"; cp $M/andina_marca/logo-compacto.svg "$d/logo.svg"
   done
   cp $M/andina_marca/logo-compacto-blanco.svg "$C/logo-blanco.svg"; cp $M/andina_marca/logo-redes.png "$C/"
   cp $M/andina_marca/logo-compacto.png "$L/logo.png"
   ```

5. La app de la puerta tiene su propio logo (naranja): ver `AndinaScan-Android/andina/LEEME.md`.

**Qué versión va en cada lugar.** El horizontal de la entrega no se lee por debajo de unos 60 px de alto
("TICKETS" es muy chico); para las barras se usa el compacto, con las mismas curvas y el texto más grande.
En la pestaña va el ícono de app y no los `favicon-*.png` de la entrega: esos no son cuadrados (16 × 11) y
en una pestaña oscura no se distinguen. Compacto, apilado (boletos), negativo y a una tinta se arman acá:
no vinieron en la entrega y conviene que el diseñador los revise.

**El logo no es AGPL.** El código de este repositorio sí; el nombre y los logos de AndinaTickets y AndinaScan
(`logo/` y lo que sale de ahí) son marca propia y no se pueden usar para identificar otro servicio.

El nombre del sistema que aparece en la pestaña, en el remitente y en los correos es
`PRETIX_INSTANCE_NAME` (`src/pretix/settings.py`, o `instance_name` en `pretix.cfg`). Los colores
del panel y la tienda están en los `.scss` de pretix marcados con "AndinaTickets" (ver
`ANDINA.md`, "Cambios al núcleo de pretix").

## Después de actualizar pretix

```bash
docker exec andina-tickets-web-1 python /pretix/src/pretix/andina_marca/generar_textos.py
```

y reiniciar el contenedor `web` (compila los textos al arrancar). Revisar también si pretix
cambió las plantillas que reemplazamos en `templates/`.

## Lo que se deja a propósito

- **"impulsado por AndinaTickets basado en pretix (Código fuente)"** al pie de las páginas: la
  licencia de pretix (punto 2 de los términos adicionales) obliga a mantenerlo, con "pretix"
  enlazado a pretix.eu. Se configura en el panel: Administración → Licencia.
- En los correos, el pie dice "AndinaTickets · basado en pretix".
- Las frases sobre la licencia, las versiones y las actualizaciones de pretix siguen diciendo
  "pretix", porque hablan del programa.
- Cada productora puede cargar su logo y sus colores en el panel: se ven debajo de la barra de
  AndinaTickets, que está siempre.
