"""Inventa un mes de uso de un tanque, para ver la página de estadísticas.

No se guarda en ningún archivo ni se mezcla con lo que registra el equipo.
"""

import math
import random

from esp01 import (NAN, REGISTRO, REGISTROS_POR_ARCHIVO, armar_registro, f32,
                   porcentaje_lleno)

DIAS = 35
LITROS_POR_DIA = 180
# Reparto del consumo según la hora local, de 0 a 23.
USO = (1, 1, 0, 0, 0, 1, 4, 9, 8, 5, 4, 5, 7, 6, 3, 3, 3, 4, 6, 8, 9, 7, 4, 2)
BOMBA_ARRANCA, BOMBA_PARA = 0.40, 0.95     # fracción del tanque lleno
LITROS_POR_MINUTO_BOMBA = 15
RUIDO_CM = 0.3


def generar(config, ahora, desfase_local_s, semilla=1):
    """Devuelve ({número de archivo: contenido}, litros que salieron)."""
    azar = random.Random(semilla)
    intervalo = config.intervalo_min * 60
    fin = int(ahora) // intervalo * intervalo
    t = fin - DIAS * 86400
    corte = (fin - 20 * 86400, fin - 20 * 86400 + 7 * 3600)      # sin energía
    falla = (fin - 9 * 86400, fin - 9 * 86400 + 5 * 3600)        # sensor suelto

    litros, bomba, salieron = config.litros * 0.8, False, 0.0
    registros, arranque, del_dia = [], True, 1.0
    while t <= fin:
        encendido = not corte[0] <= t < corte[1]
        if encendido:
            cm = pct = NAN
            if not falla[0] <= t < falla[1]:
                fraccion = litros / config.litros
                cm = f32(config.altura - fraccion * (config.altura - config.offset)
                         + azar.gauss(0, RUIDO_CM))
                pct = porcentaje_lleno(config.altura, config.offset, cm)
            registros.append(armar_registro(t, cm, pct, True, arranque))
        arranque = not encendido

        for minuto in range(t, t + intervalo, 60):
            local = minuto + desfase_local_s
            if local % 86400 == 0:
                del_dia = azar.uniform(0.7, 1.4)
            uso = (LITROS_POR_DIA * USO[local // 3600 % 24] / sum(USO) / 60
                   * del_dia * azar.uniform(0, 2))
            uso = min(uso, litros)
            litros -= uso
            salieron += uso
            if litros < BOMBA_ARRANCA * config.litros:
                bomba = True
            if bomba and encendido:            # la bomba también usa la red eléctrica
                litros += LITROS_POR_MINUTO_BOMBA
                bomba = litros < BOMBA_PARA * config.litros
        t += intervalo

    todo = b"".join(registros)
    tamano = REGISTROS_POR_ARCHIVO * REGISTRO.size
    archivos = {n + 1: todo[n * tamano:(n + 1) * tamano]
                for n in range(math.ceil(len(todo) / tamano))}
    return archivos, salieron
