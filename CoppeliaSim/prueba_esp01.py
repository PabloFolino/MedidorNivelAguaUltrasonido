"""Pruebas de la réplica del ESP-01. Uso: python -m unittest prueba_esp01"""

import json
import math
import tempfile
import time
import unittest
from pathlib import Path

import historial_simulado
from esp01 import (CAMPOS, NAN, REGISTRO, SENSORES, Configuracion, ConfigRechazada, Esp01,
                   Historial, Radio, RadioEnlace, armar_registro, espera_reintento_s, ip_valida,
                   mediana_valida, nombre_de_red_valido, porcentaje_lleno,
                   pulso_a_cm)
from medidor_virtual import pulso_echo_us

HORA = 1800000000.0


class Logica(unittest.TestCase):
    """Los mismos casos que test/test_logica del programa."""

    def test_pulso(self):
        for us in (0, 100, 23300):
            for tipo in SENSORES.values():
                self.assertTrue(math.isnan(pulso_a_cm(us, tipo.minimo_cm)))
        self.assertAlmostEqual(pulso_a_cm(3770, 25), 65, delta=0.01)
        self.assertAlmostEqual(pulso_a_cm(1334, 2), 23, delta=0.01)
        self.assertTrue(math.isnan(pulso_a_cm(1334, 25)))

    def test_mediana(self):
        self.assertEqual(mediana_valida([65, 300, 64, 66, 65.5], 3), (65.5, 5))
        self.assertEqual(mediana_valida([NAN, 70, 60, NAN, 65], 3), (65, 3))
        self.assertEqual(mediana_valida([40, NAN, 10, 30, 20], 3), (25, 4))
        self.assertTrue(math.isnan(mediana_valida([NAN, 70, NAN, NAN, 65], 3)[0]))

    def test_porcentaje(self):
        self.assertEqual([porcentaje_lleno(140, 40, d) for d in (65, 30, 150)],
                         [75, 100, 0])
        for caso in ((140, 40, NAN), (100, 100, 100), (100, 120, 110)):
            self.assertTrue(math.isnan(porcentaje_lleno(*caso)))

    def test_reintentos(self):
        self.assertEqual([espera_reintento_s(n) for n in (0, 1, 2, 3, 4, 5, 6)],
                         [0, 5, 10, 30, 60, 300, 300])

    def test_registro(self):
        self.assertEqual(REGISTRO.unpack(armar_registro(1, 65.04, 74.96, True, False)),
                         (1, 650, 7496 | 0x4000))
        self.assertEqual(REGISTRO.unpack(armar_registro(1, NAN, NAN, False, True)),
                         (1, 0xFFFF, 0x3FFF | 0x8000))

    def test_textos(self):
        self.assertTrue(ip_valida("192.168.6.1"))
        for ip in ("", "192.168.6", "192.168.6.256", "192.168.6.0", "0.0.0.1",
                   "192.168.6.255", "192.168.6.1.1", "a.b.c.d", "192.168..1"):
            self.assertFalse(ip_valida(ip), ip)
        self.assertTrue(nombre_de_red_valido("tanque-secundario", 24, False))
        self.assertTrue(nombre_de_red_valido("ar.pool.ntp.org", 63, True))
        for nombre in ("ar.pool.ntp.org", "-tanque", "tan que", ""):
            self.assertFalse(nombre_de_red_valido(nombre, 24, False), nombre)


class ConEquipo(unittest.TestCase):
    """Base: el equipo completo, con un reloj que avanza a pedido."""

    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.carpeta = Path(carpeta.name)
        self.t, self.wifi, self.distancia, self.lista = 1000.0, True, 65.0, []
        self.redes = None          # si no es None, señal de cada red
        self.radio = Radio()
        self.radio.senales = lambda c: self.redes or (-60 if self.wifi else None,
                                                      None)
        self.config = Configuracion(ssid="Casa", pass_="clave-casa", litros=505.0,
                                    intervalo_min=60)
        self.encender()

    def encender(self):
        self.equipo = Esp01(
            self.carpeta / "config.json", self.carpeta / "h", self.leer,
            radio=self.radio, config_inicial=self.config,
            millis=lambda: self.t, hora_real=lambda: HORA + self.t)

    def leer(self):
        distancia = self.lista.pop(0) if self.lista else self.distancia
        return pulso_echo_us(distancia, 22)

    def pasar(self, segundos, paso=0.05):
        fin = self.t + segundos
        while self.t < fin:
            self.t += paso
            self.equipo.actualizar()

    def campos(self, **cambios):
        base = dict(nombre="Tanque", litros="505", altura="140", offset="40",
                    host="tanque", ssid="Casa", ssid2="", enlace="0",
                    ap_ssid="Red", ap_ip="192.168.6.1",
                    intervalo_min="10", servidores_hora="a.org, b.org")
        base["pass"] = base["ap_pass"] = ""
        return {**base, **cambios}

    def registros(self):
        return list(REGISTRO.iter_unpack(self.equipo.historial.leer(1)))


class Equipo(ConEquipo):
    def test_ejemplo_del_documento(self):
        self.assertEqual(self.equipo.nivel()["estado"], "iniciando")
        self.pasar(1)
        r = self.equipo.nivel()
        self.assertEqual((r["estado"], r["distancia_cm"], r["porcentaje"], r["litros"],
                          r["lecturas_validas"], r["capacidad_litros"]),
                         ("ok", 65, 75, 379, 5, 505))

    def test_dos_ecos_falsos_no_mueven_la_mediana(self):
        self.lista = [20.0, 65.0, 30.0, 65.0, 65.0]
        self.pasar(1)
        self.assertEqual(self.equipo.nivel()["distancia_cm"], 65)

    def test_jsn_sr04t(self):
        self.config = Configuracion(sensor="JSN-SR04T")
        self.encender()
        self.assertEqual(self.equipo.estado()["sensor"], "JSN-SR04T")
        self.pasar(0.35)                           # 5 lecturas cada 0,1 s
        self.assertEqual(self.equipo.nivel()["estado"], "iniciando")
        self.pasar(0.3)
        self.assertEqual(self.equipo.nivel()["distancia_cm"], 65)
        self.distancia = 23                        # zona ciega
        self.pasar(3)
        self.assertEqual(self.equipo.nivel()["estado"], "sin_lectura")

    def test_registro_cada_75_y_90_minutos(self):
        for minutos in (75, 90):
            self.config = Configuracion(ssid="Casa", pass_="clave-casa",
                                        intervalo_min=minutos)
            self.carpeta = self.carpeta / str(minutos)
            self.carpeta.mkdir()
            self.encender()
            self.pasar(6 * 3600, paso=1)
            horas = [t for t, _, _ in self.registros()]
            self.assertTrue(all(t % (minutos * 60) < 3 for t in horas[1:]))
            self.assertIn(len(horas), (1 + 360 // minutos, 2 + 360 // minutos))

    def test_litros_totales_y_efectivos(self):
        self.rechaza(self.campos(litros_total="400"), "superar a los totales")
        self.rechaza(self.campos(litros_total="x"), "número mal escrito")
        self.equipo.guardar_config(self.campos(litros_total="505", litros="407"))
        self.pasar(6)
        r = self.equipo.nivel()
        self.assertEqual((r["porcentaje"], r["litros"], r["capacidad_litros"],
                          r["capacidad_total_litros"]), (75, 305, 407, 505))
        self.equipo.guardar_config(self.campos(litros="410"))     # página de la 2.5
        self.pasar(6)
        self.assertEqual(self.equipo.nivel()["capacidad_total_litros"], 505)
        (self.carpeta / "config.json").write_text('{"litros": 300}', encoding="utf-8")
        self.encender()                            # archivo de la 2.5
        self.assertEqual((self.equipo.error_config, self.equipo.config.litros_total),
                         ("", 300))

    def test_sensor_en_la_configuracion(self):
        self.rechaza(self.campos(sensor="otro"), "tipo de sensor")
        self.rechaza(self.campos(sensor="JSN-SR04T", offset="24"), "entre 25 y 400")
        self.equipo.guardar_config(self.campos(sensor="JSN-SR04T", offset="25"))
        self.pasar(5)
        self.assertEqual(self.equipo.config.sensor, "JSN-SR04T")
        campos = self.campos()                     # como la página de la 2.4
        self.assertNotIn("sensor", campos)
        self.equipo.guardar_config(campos)
        self.pasar(5)
        self.assertEqual(self.equipo.config.sensor, "JSN-SR04T")

    def test_sin_lectura(self):
        self.distancia = None
        self.pasar(1)
        r = self.equipo.nivel()
        self.assertEqual((r["estado"], r["distancia_cm"], r["porcentaje"], r["litros"]),
                         ("sin_lectura", None, None, None))

    def test_reintentos_y_regreso(self):
        self.wifi = False
        self.pasar(3)
        w = self.equipo.estado()["wifi"]
        self.assertEqual((w["estado"], w["fallos"], w["motivo"]),
                         ("esperando", 1, "no se encuentra la red"))
        self.wifi = True
        self.pasar(10)
        self.assertEqual(self.equipo.estado()["wifi"]["estado"], "conectada")
        self.assertEqual(self.equipo.estado()["hora"]["origen"], "servidor")

    def con_dos_redes(self, *redes):
        self.redes = redes
        self.config.ssid2 = "Extensor"
        self.encender()
        self.assertEqual(self.equipo.estado()["wifi"]["estado"], "buscando")

    def red(self):
        w = self.equipo.estado()["wifi"]
        return w["estado"], w["red"]

    def test_elige_la_red_de_mejor_senal(self):
        for senales, elegida in (((-80, -50), "Extensor"), ((-50, -80), "Casa"),
                                 ((-60, -60), "Casa"), ((None, -85), "Extensor")):
            self.con_dos_redes(*senales)
            self.pasar(5)
            self.assertEqual(self.red(), ("conectada", elegida))

    def test_si_falla_una_red_prueba_la_otra(self):
        self.con_dos_redes(-80, -50)
        self.pasar(2.5)
        self.assertEqual(self.red(), ("intentando", "Extensor"))
        self.redes = (-80, None)                   # se apaga después de la búsqueda
        self.pasar(2)
        self.assertEqual(self.red(), ("intentando", "Casa"))
        self.pasar(2)
        self.assertEqual(self.red(), ("conectada", "Casa"))
        self.assertEqual(self.equipo.fallos, 0)

    def test_corte_de_la_red_en_uso(self):
        self.con_dos_redes(-80, -50)
        self.pasar(5)
        self.redes = (-40, -50)                    # mejora la otra: no cambia sola
        self.pasar(60)
        self.assertEqual(self.red(), ("conectada", "Extensor"))
        self.redes = (-80, None)
        self.pasar(3)                              # corte breve
        self.assertEqual(self.red(), ("conectada", "Extensor"))
        self.pasar(8)
        self.assertEqual(self.red(), ("conectada", "Casa"))

    def test_ninguna_de_las_dos_redes(self):
        self.con_dos_redes(None, None)
        self.pasar(3)
        w = self.equipo.estado()["wifi"]
        self.assertEqual((w["estado"], w["fallos"], w["motivo"]),
                         ("esperando", 1, "no se encuentra ninguna de las dos redes"))

    def test_la_hora_real_corrige_los_registros(self):
        self.wifi = False
        self.pasar(95)
        (t, _, nivel), = self.registros()
        self.assertLess(t, HORA - 1000)
        self.assertFalse(nivel & 0x4000)
        self.wifi = True
        self.pasar(70)
        t, _, nivel = self.registros()[0]
        self.assertAlmostEqual(t, HORA + 1090, delta=2)
        self.assertTrue(nivel & 0x4000 and nivel & 0x8000)

    def test_un_registro_por_intervalo(self):
        self.pasar(3 * 3600, paso=1)
        horas = [t for t, _, _ in self.registros()]
        self.assertEqual(len(horas), 4)           # el del encendido y 3 en punto
        self.assertTrue(all(t % 3600 < 3 for t in horas[1:]))

    def test_se_conservan_8_archivos(self):
        h = Historial(self.carpeta / "largo")
        lleno = armar_registro(1, 65, 75, True, False) * 1022
        for _ in range(10):
            h.agregar(lleno[:8])
            h.ruta(h.ultimo).write_bytes(lleno + lleno[:8])
        self.assertEqual((h.primero, h.ultimo, h.cantidad), (3, 10, 8184))
        self.assertIsNone(h.leer(2))

    def test_guardar_y_reiniciar(self):
        nombre = 'El "tanque"; \\ ñ'
        self.equipo.guardar_config(self.campos(nombre=nombre, altura="150.5"))
        with self.assertRaises(ConfigRechazada) as e:
            self.equipo.guardar_config(self.campos())
        self.assertEqual(e.exception.codigo, 503)
        self.pasar(1.6)
        self.assertTrue(self.equipo.apagado)
        self.pasar(4)
        self.encender()                            # relee el archivo
        r = self.equipo.config_json()
        self.assertEqual((r["nombre"], r["altura"], r["servidores_hora"]),
                         (nombre, 150.5, ["a.org", "b.org"]))
        self.assertNotIn("pass", r)
        self.assertEqual(self.equipo.config.pass_, "clave-casa")

    def test_envios_invalidos(self):
        for campo in CAMPOS:
            if campo in ("sensor", "litros_total"):
                continue
            campos = self.campos()
            del campos[campo]
            self.rechaza(campos, "Falta el campo " + campo)
        self.rechaza(self.campos(litros="mil"), "número mal escrito")
        self.rechaza(self.campos(altura="40"), "distancia al fondo")
        self.rechaza(self.campos(ssid="Otra"), "falta la clave de la red WiFi")
        self.rechaza(self.campos(ap_ip="1.2.3"), "IP")
        self.rechaza(self.campos(ssid="", ssid2="Otra"), "completar la primera")
        self.rechaza(self.campos(ssid2="Casa"), "mismo nombre")
        self.rechaza(self.campos(ssid2="x" * 33), "32 caracteres")
        self.rechaza(self.campos(enlace="1", ssid=""), "nombre de su red")
        self.rechaza(self.campos(enlace="1", ssid2="Otra"), "segunda red")
        self.rechaza(self.campos(enlace="1", ap_ssid="Casa"), "igual que la propia")
        self.rechaza(self.campos(intervalo_min="5"), "intervalo")
        self.rechaza(self.campos(ap_pass="corta"), "red propia")
        self.pasar(5)
        self.assertFalse((self.carpeta / "config.json").exists())

    def rechaza(self, campos, motivo):
        with self.assertRaises(ConfigRechazada) as e:
            self.equipo.guardar_config(campos)
        self.assertEqual(e.exception.codigo, 400)
        self.assertIn(motivo, str(e.exception))

    def test_config_danada(self):
        for texto, aviso in (("{", "dañado"), ('{"altura": 10}', "rechazada")):
            (self.carpeta / "config.json").write_text(texto, encoding="utf-8")
            self.encender()
            self.assertIn(aviso, self.equipo.error_config)
            self.assertEqual(self.equipo.config, Configuracion())


class Enlace(ConEquipo):
    """self.equipo es el que recibe; self.lejano, el que se conecta a él."""

    def setUp(self):
        super().setUp()
        self.senal, self.cm_lejano = -65, 80.0
        self.config.ap_ssid = "Cerca"
        self.config_lejano = Configuracion(
            nombre="Principal", litros=2000.0, litros_total=2500.0, ssid="Cerca", enlace=True,
            pass_=self.config.ap_pass, ap_ssid="Lejos", ap_ip="192.168.5.1")
        self.lejano = Esp01(
            self.carpeta / "lejano.json", self.carpeta / "hl",
            lambda: pulso_echo_us(self.cm_lejano, 22),
            radio=RadioEnlace(self.equipo, lambda: self.senal),
            config_inicial=self.config_lejano, millis=lambda: self.t,
            hora_real=lambda: self.fail("el lejano no tiene Internet"))

    def pasar(self, segundos, paso=0.05):
        fin = self.t + segundos
        while self.t < fin:
            self.t += paso
            self.equipo.actualizar()
            self.lejano.actualizar()

    def test_muestra_los_dos_tanques(self):
        self.pasar(4)
        self.assertNotIn("otro", self.equipo.nivel())
        self.pasar(1.5)
        otro = self.equipo.nivel()["otro"]
        self.assertEqual(otro, {
            "vigente": True, "hace_s": 0, "estado": "ok", "distancia_cm": 80,
            "porcentaje": 60, "litros": 1199, "lecturas_validas": 5,
            "nombre": "Principal", "capacidad_litros": 2000,
            "capacidad_total_litros": 2500})
        e = self.lejano.estado()
        self.assertEqual((e["enlace"], e["wifi"]["ip"], e["wifi"]["senal_dbm"]),
                         ("ok", "192.168.6.100", -65))
        self.assertNotIn("enlace", self.equipo.estado())
        self.assertNotIn("otro", self.lejano.nivel())

    def test_sin_lectura_del_otro(self):
        self.cm_lejano = None
        self.pasar(6)
        otro = self.equipo.nivel()["otro"]
        self.assertEqual((otro["estado"], otro["litros"], otro["capacidad_litros"]),
                         ("sin_lectura", None, 2000))

    def test_corte_y_regreso(self):
        self.pasar(10)
        self.senal = None
        self.pasar(24)
        self.assertTrue(self.equipo.nivel()["otro"]["vigente"])
        self.pasar(7)
        otro = self.equipo.nivel()["otro"]
        self.assertEqual((otro["vigente"], otro["porcentaje"]), (False, 60))
        self.assertGreaterEqual(otro["hace_s"], 30)
        self.assertEqual(self.lejano.estado()["enlace"], "sin_respuesta")
        self.senal = -70
        self.pasar(40)
        self.assertTrue(self.equipo.nivel()["otro"]["vigente"])
        self.assertEqual(self.lejano.estado()["enlace"], "ok")

    def test_la_hora_llega_por_el_enlace(self):
        self.wifi = False                          # el cercano tampoco la sabe
        self.pasar(95)
        self.assertEqual(self.lejano.estado()["enlace"], "ok")
        self.assertEqual(self.lejano.estado()["hora"]["origen"], "interno_estimado")
        self.wifi = True
        self.pasar(75)
        h = self.lejano.estado()["hora"]
        self.assertEqual((h["origen"], h["servidor"]), ("servidor", "otro medidor"))
        self.assertAlmostEqual(h["utc"], HORA + self.t, delta=2)
        t, _, nivel = REGISTRO.unpack_from(self.lejano.historial.leer(1))
        self.assertAlmostEqual(t, HORA + 1090, delta=3)
        self.assertTrue(nivel & 0x4000)

    def test_clave_distinta(self):
        self.lejano.config.pass_ = "otra-clave"
        self.pasar(3)
        w = self.lejano.estado()["wifi"]
        self.assertEqual((w["estado"], w["motivo"]), ("esperando", "clave incorrecta"))

    def test_reinicio_del_que_recibe(self):
        self.pasar(10)
        self.equipo.guardar_config(self.campos(ap_ssid="Cerca"))
        self.pasar(5)
        otro = self.equipo.nivel()["otro"]
        self.assertEqual((otro["vigente"], otro["hace_s"], otro["estado"],
                          otro["nombre"], otro["capacidad_litros"]),
                         (False, None, "iniciando", "Principal", 2000))
        self.pasar(15)
        self.assertTrue(self.equipo.nivel()["otro"]["vigente"])

    def otros(self):
        datos = self.equipo.historial_otro.leer(1) or b""
        return list(REGISTRO.iter_unpack(datos))

    def test_historial_del_otro(self):
        self.assertNotIn("otro", self.equipo.historial_json())
        self.cm_lejano = 80.3                      # 59,7 %: se ven los decimales
        self.pasar(6)
        (_, mm, nivel), = self.otros()
        self.assertEqual((mm, nivel >> 14), (803, 3))
        self.assertAlmostEqual((nivel & 0x3FFF) / 100, 59.7, delta=0.05)
        self.assertEqual(self.equipo.nivel()["otro"]["litros"],
                         self.lejano.nivel()["litros"])
        self.assertEqual(self.equipo.historial_json()["otro"], {
            "nombre": "Principal", "capacidad_litros": 2000, "intervalo_min": 60,
            "primero": 1, "ultimo": 1})
        self.pasar(3600, paso=0.5)
        self.assertEqual(len(self.otros()), 2)
        self.senal = None                          # sin enlace no se registra
        self.pasar(3 * 3600, paso=0.5)
        self.assertEqual(len(self.otros()), 2)
        self.assertEqual(len(self.registros()), 5)

    def test_la_hora_real_corrige_los_dos_historiales(self):
        self.wifi = False
        self.pasar(95)
        self.assertFalse(self.otros()[0][2] & 0x4000)
        self.wifi = True
        self.pasar(75)
        for t, _, nivel in (self.registros()[0], self.otros()[0]):
            self.assertAlmostEqual(t, HORA + 1090, delta=3)
            self.assertTrue(nivel & 0x4000)

    def test_otro_medidor_con_la_version_anterior(self):
        self.equipo.recibir(json.dumps({
            "estado": "ok", "distancia_cm": 80, "porcentaje": 60,
            "nombre": "X", "capacidad_litros": 2000}))
        self.assertEqual(self.equipo.nivel()["otro"]["capacidad_total_litros"], 2000)

    def test_porcentaje_exacto(self):
        m = {"estado": "ok", "distancia_cm": 80, "porcentaje": 60,
             "nombre": "X", "capacidad_litros": 2000}
        for exacto, litros in ((59.7, 1194), (None, 1200), ("x", 1200)):
            self.equipo.recibir(json.dumps({**m, "porcentaje_exacto": exacto}))
            self.assertEqual(self.equipo.nivel()["otro"]["litros"], litros)
        self.assertIsNone(self.equipo.recibir(
            json.dumps({**m, "porcentaje_exacto": 100.5})))

    def test_mensajes_que_se_ignoran(self):
        bueno = {"estado": "ok", "distancia_cm": 80, "porcentaje": 60,
                 "lecturas_validas": 5, "nombre": "X", "capacidad_litros": 10}
        for cambio in ({"estado": "x"}, {"nombre": ""}, {"nombre": "ñ" * 21},
                       {"capacidad_litros": -1}, {"distancia_cm": 401},
                       {"porcentaje": None}, {"porcentaje": 101},
                       {"distancia_cm": "80"}, {"extra": "x" * 400}):
            self.assertIsNone(self.equipo.recibir(json.dumps({**bueno, **cambio})),
                              cambio)
        for texto in ("", "[]", "{", "3"):
            self.assertIsNone(self.equipo.recibir(texto))
        self.assertNotIn("otro", self.equipo.nivel())
        self.assertIsNone(self.lejano.recibir(json.dumps(bueno)))
        self.assertIsNotNone(self.equipo.recibir(json.dumps(bueno)))


class Simulado(unittest.TestCase):
    def test_historial_simulado(self):
        for intervalo in (10, 60, 75, 90, 1440):
            c = Configuracion(litros=505.0, intervalo_min=intervalo)
            archivos, salieron = historial_simulado.generar(c, time.time(), -10800)
            regs = [r for n in sorted(archivos)
                    for r in REGISTRO.iter_unpack(archivos[n])]
            horas = [t for t, _, _ in regs]
            self.assertEqual(horas, sorted(set(horas)))
            self.assertLessEqual(horas[-1], time.time())
            self.assertGreater(salieron / historial_simulado.DIAS, 100)
            self.assertLessEqual(max(n & 0x3FFF for _, mm, n in regs if mm != 0xFFFF),
                                 10000)


if __name__ == "__main__":
    unittest.main()
