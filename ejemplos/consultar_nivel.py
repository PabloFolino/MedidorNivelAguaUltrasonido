"""Consulta el nivel de los tanques desde una PC de la misma red.

Solo usa la biblioteca estándar de Python 3.

  python consultar_nivel.py                          muestra el nivel una vez
  python consultar_nivel.py --cada 60 --csv nivel.csv    lo guarda cada 60 segundos
  python consultar_nivel.py --historial              baja el historial guardado en el equipo
  python consultar_nivel.py --equipo http://192.168.6.1
"""
import argparse
import csv
import json
import os
import struct
import time
import urllib.request
from datetime import datetime


def pedir(equipo, ruta):
    with urllib.request.urlopen(f"{equipo}/{ruta}", timeout=10) as respuesta:
        return respuesta.read()


def leer_niveles(equipo):
    """Devuelve la medición del equipo y, si hay, la del medidor enlazado."""
    datos = json.loads(pedir(equipo, "nivel"))
    otro = datos.pop("otro", None)
    datos["vigente"] = True
    return [datos] + ([otro] if otro else [])


def describir(t):
    if not t["vigente"]:
        return f"{t['nombre']}: sin conexión"
    if t["estado"] != "ok":
        return f"{t['nombre']}: {t['estado']}"
    return f"{t['nombre']}: {t['porcentaje']} %, {t['litros']} litros, {t['distancia_cm']} cm"


def agregar_csv(archivo, tanques):
    nuevo = not os.path.exists(archivo)
    with open(archivo, "a", newline="", encoding="utf-8") as f:
        salida = csv.writer(f, delimiter=";")
        if nuevo:
            salida.writerow(["fecha", "tanque", "porcentaje", "litros"])
        for t in tanques:
            if t["vigente"] and t["estado"] == "ok":
                salida.writerow([datetime.now().isoformat(" ", "seconds"), t["nombre"], t["porcentaje"], t["litros"]])


def bajar_historial(equipo):
    """Un archivo CSV por tanque. El formato de cada registro está en src/logica.h."""
    indice = json.loads(pedir(equipo, "historial.json"))
    for tanque, extra in ((indice, ""), (indice.get("otro"), "&tanque=otro")):
        if not tanque or not tanque["ultimo"]:
            continue
        destino = f"historial_{tanque['nombre'].replace(' ', '_')}.csv"
        with open(destino, "w", newline="", encoding="utf-8") as f:
            salida = csv.writer(f, delimiter=";")
            salida.writerow(["fecha", "porcentaje", "hora_de_servidor"])
            cantidad = 0
            for n in range(tanque["primero"], tanque["ultimo"] + 1):
                bytes_ = pedir(equipo, f"historial?archivo={n}{extra}")
                for t, _mm, nivel in struct.iter_unpack("<IHH", bytes_[: len(bytes_) // 8 * 8]):
                    centesimas = nivel & 0x3FFF
                    porcentaje = "" if centesimas == 0x3FFF else centesimas / 100
                    salida.writerow([datetime.fromtimestamp(t).isoformat(" "), porcentaje, bool(nivel & 0x4000)])
                    cantidad += 1
        print(f"{destino}: {cantidad} registros")


def main():
    p = argparse.ArgumentParser(description="Consulta el nivel de los tanques")
    p.add_argument("--equipo", default="http://tanque-secundario.local", help="dirección del medidor")
    p.add_argument("--cada", type=float, metavar="SEGUNDOS", help="repite la consulta")
    p.add_argument("--csv", metavar="ARCHIVO", help="agrega cada consulta a un archivo")
    p.add_argument("--historial", action="store_true", help="baja el historial en CSV")
    a = p.parse_args()
    equipo = a.equipo.rstrip("/")

    if a.historial:
        bajar_historial(equipo)
        return
    while True:
        try:
            tanques = leer_niveles(equipo)
            for t in tanques:
                print(describir(t))
            if a.csv:
                agregar_csv(a.csv, tanques)
        except OSError as e:
            print("El equipo no contesta:", e)
        if not a.cada:
            break
        time.sleep(a.cada)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
