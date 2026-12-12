"""
AndinaTickets: genera los íconos y logos de la marca que reemplazan a los de pretix.

Parte de los dibujos del diseñador, guardados tal cual en logo/v1/ (versión 1, 12/12/2026: ticket
con el volcán Llullaillaco). Los archivos salen en andina_marca/static/ con los mismos nombres que
usa pretix (por ejemplo pretixbase/img/favicon.ico): Django busca primero en esa carpeta, así que se
muestran los nuestros sin tocar los originales.

Para cambiar de versión: poner los SVG nuevos en logo/v2/, cambiar VERSION y volver a correr (desde la
carpeta del repositorio; usa un contenedor descartable con Pillow y resvg):

    MSYS_NO_PATHCONV=1 docker run --rm -v "$PWD/src/pretix/andina_marca:/marca" python:3.13-slim \
        sh -c "pip install -q pillow resvg-py && python /marca/generar_marca.py"

Variantes que no vinieron en la entrega y se arman acá con las mismas curvas (conviene que el
diseñador las revise): compacta (texto más grande, para las barras, donde en el horizontal "TICKETS"
no se lee), apilada (boletos PDF), en negativo (fondos oscuros) y a una tinta.
"""
import io
import os
import re

import resvg_py
from PIL import Image, ImageDraw

VERSION = 'v1'
VIOLETA = '#5B2A73'
VIOLETA_OSCURO = '#3E1B4F'
BLANCO = '#ffffff'
AVISO = '#e8870e'  # punto naranja del ícono de desarrollo

AQUI = os.path.dirname(os.path.abspath(__file__))
STATIC = os.path.join(AQUI, 'static')
LOGO = os.path.join(AQUI, 'logo', VERSION)


def leer(nombre):
    with open(os.path.join(LOGO, nombre), encoding='utf-8') as f:
        return f.read()


def ruta(nombre):
    p = os.path.join(STATIC, *nombre.split('/'))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


def escribir(nombre, contenido):
    with open(ruta(nombre), 'w', encoding='utf-8', newline='\n') as f:
        f.write(contenido.strip() + '\n')


# ---------- Piezas de la entrega ----------

def dibujo(svg):
    """Lo de adentro de un SVG, sin su <title>."""
    return re.search(r'<svg[^>]*>(?:<title>.*?</title>)?(.*)</svg>', svg, re.DOTALL).group(1)


ICONO = leer('Andina-icono-app.svg')               # cuadrado de 100 x 100, esquinas redondeadas
HORIZONTAL = leer('Andina-logo-horizontal.svg')
TICKET = dibujo(leer('Andina-isotipo.svg'))        # 240 x 160; el ticket ocupa de 8 a 232 y de 8 a 152
TEXTO = HORIZONTAL.rsplit('</g>', 1)[1].replace('</svg>', '')   # "ANDINA" y "TICKETS", en curvas
TEXTO_X, TEXTO_ANCHO, TEXTO_CENTRO_Y, TEXTO_ALTO = 274.97, 267.6, 79.2, 64.3
# El ticket blanco del ícono de app, en la grilla de 240 x 160: es la versión para fondos oscuros.
TICKET_BLANCO = re.search(r'(<defs>.*?</defs>)', ICONO, re.DOTALL).group(1) + \
    re.search(r'<g transform="[^"]*">(.*)</g></svg>', ICONO, re.DOTALL).group(1)
FORMA_TICKET = re.search(r'<clipPath id="ti"><path d="([^"]+)"', ICONO).group(1)
VOLCAN, NIEVE = re.findall(r'<path d="([^"]+)" fill="#(?:3E1B4F|fff)"/>', TICKET_BLANCO)
# En negativo el volcán va en el violeta claro: con el oscuro se funde con el fondo de la barra del panel.
NEGATIVO = TICKET_BLANCO.replace(VIOLETA_OSCURO, VIOLETA)


def svg(caja, contenido, titulo='AndinaTickets'):
    ancho, alto = caja.split()[2:]
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="{}" height="{}" viewBox="{}" role="img">'
            '<title>{}</title>{}</svg>').format(ancho, alto, caja, titulo, contenido)


def texto(escala, x, centro_y, color=None):
    curvas = re.sub(r'fill="#[0-9A-Fa-f]+"', 'fill="{}"'.format(color), TEXTO) if color else TEXTO
    return '<g transform="translate({:.2f} {:.2f}) scale({})">{}</g>'.format(
        x - TEXTO_X * escala, centro_y - TEXTO_CENTRO_Y * escala, escala, curvas)


def compacto(ticket=TICKET, color=None):
    """Ticket y nombre del mismo alto, para las barras (se lee desde unos 36 px de alto)."""
    escala, x = 1.7, 262
    return svg('8 8 {:.0f} 144'.format(x + TEXTO_ANCHO * escala - 6), ticket + texto(escala, x, 80, color))


def apilado(ticket=TICKET, color=None):
    """Ticket arriba y nombre abajo, con las proporciones de la imagen "powered by pretix" (1024 x 629):
    así ocupa el mismo lugar en los boletos ya diseñados."""
    ancho, alto = 1024, 629
    k = 2.5                              # ticket
    e = 3.1                              # texto
    sup = '<g transform="translate({:.2f} {:.2f}) scale({})">{}</g>'.format(ancho / 2 - 120 * k, -8 * k, k, ticket)
    inf = texto(e, (ancho - TEXTO_ANCHO * e) / 2, alto - TEXTO_ALTO * e / 2, color)
    return svg('0 0 {} {}'.format(ancho, alto), sup + inf)


def una_tinta(color):
    """Ticket macizo con el perfil del volcán y la nieve calados: para lo que admite un solo color."""
    return svg('8 -32 224 224', (
        '<mask id="m"><path d="{t}" fill="#fff"/><path d="{v}" fill="none" stroke="#000" stroke-width="9"/>'
        '<path d="{n}" fill="#000" stroke="#000" stroke-width="3"/></mask>'
        '<rect x="0" y="0" width="240" height="160" fill="{c}" mask="url(#m)"/>').format(
            t=FORMA_TICKET, v=VOLCAN, n=NIEVE, c=color))


def ticket_mini():
    """Para la barra oscura del panel: todo en blanco, con el volcán más tenue."""
    return svg('8 8 224 144', (
        '<defs><clipPath id="ti"><path d="{t}"/></clipPath></defs><g clip-path="url(#ti)">'
        '<path fill-rule="evenodd" d="M0 0H240V160H0Z {v}" fill="#fff"/><path d="{v}" fill="#fff" fill-opacity="0.35"/>'
        '<path d="{n}" fill="#fff"/></g>').format(t=FORMA_TICKET, v=VOLCAN, n=NIEVE))


# ---------- PNG / ICO ----------

def dibujar(contenido, ancho=None, alto=None):
    datos = resvg_py.svg_to_bytes(svg_string=contenido, width=ancho, height=alto)
    return Image.open(io.BytesIO(bytes(datos))).convert('RGBA')


def icono(tam, aviso=False, lleno=False):
    """Ícono cuadrado. ``lleno``: sin esquinas redondeadas, para el celular (iPhone y Android las
    recortan ellos; si vienen transparentes, iPhone las pinta de negro)."""
    dib = ICONO.replace('rx="22"', 'rx="0"') if lleno else ICONO
    img = dibujar(dib, tam * 4, tam * 4)
    if aviso:
        d, g = ImageDraw.Draw(img), tam * 4
        r = int(g * 0.17)
        d.ellipse([g - 2 * r, g - 2 * r, g - 1, g - 1], fill=AVISO, outline=BLANCO, width=max(int(g * 0.04), 1))
    return img.resize((tam, tam), Image.LANCZOS)


def guardar_ico(nombre, aviso=False):
    tams = [16, 32, 48, 64]
    imgs = [icono(t, aviso) for t in tams]
    imgs[-1].save(ruta(nombre), format='ICO', sizes=[(t, t) for t in tams], append_images=imgs[:-1])


def imagen_redes():
    """1200 x 630, la que muestran WhatsApp y las redes al compartir un enlace sin imagen propia."""
    img = Image.new('RGBA', (1200, 630), '#F3EEF6')
    logo = dibujar(HORIZONTAL, ancho=900)
    img.alpha_composite(logo, ((1200 - logo.width) // 2, (630 - logo.height) // 2))
    return img.convert('RGB')


def main():
    blanco = compacto(NEGATIVO, BLANCO)
    # Logos e íconos que usan las plantillas de pretix.
    escribir('pretixbase/img/pretix-icon.svg', ICONO)
    escribir('pretixbase/img/pretix-icon-white-on-purple.svg', ICONO)
    escribir('pretixbase/img/pretix-icon-white-mini.svg', ticket_mini())
    escribir('pretixbase/img/pretix-logo.svg', compacto())
    escribir('pretixbase/img/pretix-logo-white.svg', blanco)
    escribir('pretixbase/img/icons/mstile.svg', una_tinta('#000000'))
    escribir('pretixbase/img/icons/safari-pinned-tab.svg', una_tinta('#000000'))

    # Pestaña del navegador (favicon). El "debug" lleva un punto naranja: se usa en desarrollo.
    guardar_ico('pretixbase/img/favicon.ico')
    guardar_ico('pretixbase/img/icons/favicon.ico')
    guardar_ico('pretixbase/img/favicon-debug.ico', aviso=True)
    for t in (16, 32, 64):
        icono(t).save(ruta('pretixbase/img/favicon-{}.png'.format(t)), optimize=True)
        icono(t, aviso=True).save(ruta('pretixbase/img/favicon-debug-{}.png'.format(t)), optimize=True)
    for nombre, t, lleno in [('favicon-16x16.png', 16, False), ('favicon-32x32.png', 32, False),
                             ('favicon-180x180.png', 180, False), ('favicon-194x194.png', 194, False),
                             ('apple-touch-icon.png', 180, True), ('android-chrome-192x192.png', 192, False),
                             ('android-chrome-512x512.png', 512, False), ('mstile-150x150.png', 150, False),
                             ('mstile-310x310.png', 310, False)]:
        icono(t, lleno=lleno).save(ruta('pretixbase/img/icons/' + nombre), optimize=True)

    # Elemento "logo" del editor de boletos PDF (antes "powered by pretix").
    for nombre, dib in [('dark', apilado()), ('white', apilado(NEGATIVO, BLANCO))]:
        escribir('pretixpresale/pdf/powered_by_pretix_{}.svg'.format(nombre), dib)
        dibujar(dib, ancho=1024).save(ruta('pretixpresale/pdf/powered_by_pretix_{}.png'.format(nombre)), optimize=True)

    # Para usar en otros programas (cartelera, Liquidaciones) y documentos: ver LEEME.md.
    escribir('andina_marca/logo-compacto.svg', compacto())
    escribir('andina_marca/logo-compacto-blanco.svg', blanco)
    escribir('andina_marca/logo-horizontal.svg', HORIZONTAL)
    dibujar(compacto(), ancho=1000).save(ruta('andina_marca/logo-compacto.png'), optimize=True)
    imagen_redes().save(ruta('andina_marca/logo-redes.png'), optimize=True)
    print('Listo: marca', VERSION, 'generada en', STATIC)


if __name__ == '__main__':
    main()
