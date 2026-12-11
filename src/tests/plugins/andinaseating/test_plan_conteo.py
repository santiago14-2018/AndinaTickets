#
# This file is part of AndinaTickets, a fork of pretix (Community Edition),
# licensed under the GNU Affero General Public License v3. See the LICENSE file.
#
"""
Plan de butacas: los números de arriba cuentan lo que la tienda puede vender, no lo que tiene la sala.
Caso real (Reyes en enero, 11/12/2026): 300 butacas, la tienda vendía 150 y la pantalla decía 300 libres.
"""
import re

import pytest
from django_scopes import scopes_disabled

from pretix.plugins.andinaseating.event_views import seat_stats


def numeros(html):
    return dict((nombre.strip(), int(n)) for n, nombre in
                re.findall(r'<div class="h2">(\d+)</div>([^<]+)', html))


@pytest.mark.django_db
def test_sala_completa_a_la_venta(env):
    event, platea, user = env
    with scopes_disabled():
        s = seat_stats(event)
    assert (s['total'], s['a_la_venta'], s['taken'], s['free'], s['sin_venta'], s['fuera_de_cupo']) == \
        (15, 15, 0, 15, 0, 0)


@pytest.mark.django_db
def test_sin_producto_y_cupo_chico(env, client):
    event, platea, user = env
    with scopes_disabled():
        event.seats.filter(zone_name='Pullman').update(product=None)    # 5 butacas sin producto
        q = event.quotas.get()
        q.size = 6                                                      # 10 butacas de Platea, cupo de 6
        q.save()
        s = seat_stats(event)
    assert (s['total'], s['sin_venta'], s['fuera_de_cupo'], s['a_la_venta'], s['free']) == (15, 5, 4, 6, 6)

    client.login(email='boleteria@example.com', password='boleteria')
    html = client.get('/control/event/teatro/hamlet/butacas/').content.decode()
    assert numeros(html) == {'butacas en la sala': 15, 'a la venta': 6, 'vendidas': 0, 'libres': 6}
    assert 'La tienda vende 6 de las 15 butacas' in html


@pytest.mark.django_db
def test_producto_sin_cupo_no_se_vende(env):
    event, platea, user = env
    with scopes_disabled():
        event.quotas.get().items.remove(platea)
        s = seat_stats(event)
    assert (s['sin_venta'], s['a_la_venta'], s['free']) == (10, 5, 5)
