"""Medidores virtuales: unen la escena de CoppeliaSim con las páginas del ESP-01.

Son dos equipos: el del tanque secundario, que está en la escena, y el del
principal, que se calcula sin escena y se enlaza con el secundario.

Uso:  python medidor_virtual.py [--sin-coppelia] [--puerto 8080] [--red]

Abre un CoppeliaSim propio en el puerto 23100 y nunca usa otro que esté abierto
con otra simulación. Mientras no haya escena, calcula la distancia sin ella.

  http://localhost:8080/      la página del secundario, la misma de data/
  http://localhost:8081/      la del principal: el puerto que sigue
  http://localhost:8080/sim   el panel para mover el agua y provocar fallas
"""

import argparse
import base64
import binascii
import dataclasses
import email.parser
import email.policy
import json
import random
import re
import socket
import subprocess
import sys
import threading
import time
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import escena
import historial_simulado
from esp01 import (CLAVE_AP_INICIAL, VERSION, Configuracion, ConfigRechazada,
                   Esp01, Radio, RadioEnlace)

AQUI = Path(__file__).resolve().parent
PROYECTO = AQUI.parent
PAGINAS = PROYECTO / "data"
CONFIGURACIONES = PROYECTO / "configuraciones"
COPPELIA = (r"C:\Program Files\CoppeliaRobotics\CoppeliaSimEdu\coppeliaSim.exe"
            if sys.platform == "win32" else "coppeliaSim.sh")
ARCHIVO_ESCENA = AQUI / "medidor_nivel_v0.3.ttt"
PERIODO_S = 0.1
TEXTO = "text/plain; charset=utf-8"
HTML = "text/html; charset=utf-8"
LIMITE_PULSO_US = 30000
# Deja que una página de otro origen lea el nivel y el historial, como el equipo.
OTRAS_PAGINAS = {"Access-Control-Allow-Origin": "*"}

# Ajustes del panel: valor inicial, mínimo y máximo.
AJUSTES = {
    "nivel_cm": (50.0, 0.0, escena.NIVEL_MAXIMO_CM),
    "caudal_cm_s": (0.0, -10.0, 10.0),
    "temperatura_c": (22.0, -10.0, 50.0),
    "ruido_cm": (0.0, 0.0, 10.0),
    "ecos_falsos_pct": (0.0, 0.0, 100.0),
    "senal1_dbm": (-60.0, -90.0, -30.0),
    "senal2_dbm": (-75.0, -90.0, -30.0),
    "nivel_principal_cm": (80.0, 0.0, escena.NIVEL_MAXIMO_CM),
    "senal_enlace_dbm": (-65.0, -90.0, -30.0),
}
INTERRUPTORES = ("sensor_conectado", "hay_red1", "hay_red2", "ver_simulado",
                 "sensor_principal", "hay_enlace")


def pulso_echo_us(distancia_cm, temperatura_c):
    """Lo que hace el HC-SR04: distancia -> duración del pulso ECHO en µs.

    Sin eco devuelve 0, igual que pulseIn() cuando vence su tiempo.
    """
    if (distancia_cm is None
            or not escena.SENSOR_MIN_CM <= distancia_cm <= escena.SENSOR_MAX_CM):
        return 0
    velocidad = (331.3 + 0.606 * temperatura_c) * 100 / 1e6   # cm/µs
    # El redondeo a 6 decimales evita perder 1 µs por el error de coma flotante.
    duracion = int(round(2 * distancia_cm / velocidad, 6))
    return duracion if duracion < LIMITE_PULSO_US else 0


class Mundo:
    """Lo que rodea a los equipos: el agua, el aire, los cables y las redes."""

    def __init__(self):
        self._escena = None
        self._reserva = escena.SensorMatematico()   # mide si no hay escena
        self._reserva.fijar_nivel(AJUSTES["nivel_cm"][0])
        self._candado = threading.Lock()
        self.aviso = ""
        self.sensor_conectado = self.hay_red1 = self.hay_red2 = True
        self.sensor_principal = self.hay_enlace = True
        self.ver_simulado = False
        for nombre, (inicial, _, _) in AJUSTES.items():
            setattr(self, nombre, inicial)

    # -- Agua ----------------------------------------------------------------

    def ajustar(self, datos):
        nuevos = {}
        for nombre, (_, minimo, maximo) in AJUSTES.items():
            if nombre in datos:
                valor = float(datos[nombre])
                if not minimo <= valor <= maximo:
                    raise ValueError("%s fuera de rango" % nombre)
                nuevos[nombre] = valor
        with self._candado:
            for nombre, valor in nuevos.items():
                setattr(self, nombre, valor)
            for nombre in INTERRUPTORES:
                if nombre in datos:
                    setattr(self, nombre, bool(datos[nombre]))

    def _avanzar(self, segundos):
        with self._candado:
            if self.caudal_cm_s:
                _, minimo, maximo = AJUSTES["nivel_cm"]
                nivel = self.nivel_cm + self.caudal_cm_s * segundos
                self.nivel_cm = min(max(nivel, minimo), maximo)
                if self.nivel_cm != nivel:
                    self.caudal_cm_s = 0.0
            return self.nivel_cm

    def ciclo(self):
        """Hilo de fondo: hace avanzar el agua."""
        anterior = time.monotonic()
        while True:
            ahora = time.monotonic()
            nivel = self._avanzar(ahora - anterior)
            anterior = ahora
            self._reserva.fijar_nivel(nivel)
            actual = self._escena
            if actual is not None:
                try:
                    actual.fijar_nivel(nivel)
                except Exception as e:
                    self._perder(actual, e)
            time.sleep(PERIODO_S)

    def conexion(self, conectar):
        """Hilo de fondo: busca la escena cada vez que falta."""
        while True:
            if self._escena is None:
                try:
                    nueva = conectar()
                    nueva.fijar_nivel(self.nivel_cm)
                except Exception as e:
                    self._avisar("Sin escena 3D, la distancia se calcula. %s" % e)
                else:
                    self._escena = nueva
                    self._avisar("")
            time.sleep(1)

    def _perder(self, perdida, error):
        if self._escena is perdida:
            self._escena = None
            print("Se perdió la conexión con CoppeliaSim (%s)."
                  % (error or type(error).__name__), flush=True)

    def _avisar(self, texto):
        if texto != self.aviso:
            self.aviso = texto
            print(texto or "Escena conectada.", flush=True)

    # -- Sensor --------------------------------------------------------------

    def distancia_cm(self):
        """Distancia sin ruido ni cable. None si el sensor no detecta nada."""
        actual = self._escena
        if actual is not None:
            try:
                return actual.distancia_cm()
            except Exception as e:
                self._perder(actual, e)
        return self._reserva.distancia_cm()

    def pulso_us(self):
        """Reemplaza a pulseIn(): lo que el ESP-01 recibe por ECHO."""
        return self._pulso(self.distancia_cm() if self.sensor_conectado else None)

    def pulso_principal_us(self):
        """El tanque principal no está en la escena: siempre se calcula."""
        return self._pulso(escena.ALTURA_SENSOR_CM - self.nivel_principal_cm
                           if self.sensor_principal else None)

    def _pulso(self, distancia):
        if distancia is not None and self.ruido_cm:
            distancia += random.gauss(0, self.ruido_cm)
        if distancia and random.random() * 100 < self.ecos_falsos_pct:
            distancia = random.uniform(10, distancia)   # rebotó antes del agua
        return pulso_echo_us(distancia, self.temperatura_c)

    # -- WiFi ----------------------------------------------------------------

    def senales_casa(self):
        """Señal en dBm de cada red de la casa, o None si está apagada."""
        return (int(self.senal1_dbm) if self.hay_red1 else None,
                int(self.senal2_dbm) if self.hay_red2 else None)

    def senal_enlace(self):
        """Con cuánta señal le llega al principal la red del secundario."""
        return int(self.senal_enlace_dbm) if self.hay_enlace else None

    def estado(self):
        return {
            **{nombre: getattr(self, nombre) for nombre in AJUSTES},
            **{nombre: getattr(self, nombre) for nombre in INTERRUPTORES},
            "distancia_real_cm": escena.ALTURA_SENSOR_CM - self.nivel_cm,
            "porcentaje_real": self.nivel_cm / escena.NIVEL_LLENO_CM * 100,
            "litros": self.nivel_cm * escena.LITROS_POR_CM,
            "nivel_maximo_cm": escena.NIVEL_MAXIMO_CM,
            "aviso": self.aviso,
        }


class RadioCasa(Radio):
    """La WiFi de la casa, con las señales que fija el panel.

    La señal vale para la primera y la segunda red, se llamen como se llamen.
    """

    def __init__(self, mundo):
        self._mundo = mundo

    def senales(self, config):
        return self._mundo.senales_casa()


def leer_formulario(tipo, cuerpo):
    """Campos de un POST, tanto multipart (el de la página) como urlencoded."""
    if tipo.startswith("multipart/form-data"):
        mensaje = email.parser.BytesParser(policy=email.policy.HTTP).parsebytes(
            b"Content-Type: " + tipo.encode("latin-1") + b"\r\n\r\n" + cuerpo)
        return {p.get_param("name", header="content-disposition"):
                p.get_payload(decode=True).decode("utf-8")
                for p in mensaje.iter_parts()}
    return dict(urllib.parse.parse_qsl(cuerpo.decode("utf-8"),
                                       keep_blank_values=True))


class Pedido(BaseHTTPRequestHandler):
    """Las páginas de un equipo. Hay una subclase para cada uno."""

    equipo = None
    mundo = None

    # -- Rutas del equipo (web.cpp) ------------------------------------------

    PAGINAS_EQUIPO = {"/": "index.html", "/index": "index.html",
                      "/estadisticas": "estadisticas.html", "/config": "config.html"}
    CON_CLAVE = ("/config", "/config.json")

    def do_GET(self):
        partes = urllib.parse.urlsplit(self.path)
        ruta, consulta = partes.path, urllib.parse.parse_qs(partes.query)
        if self._apagado() or (ruta in self.CON_CLAVE and not self._autorizado()):
            return
        if ruta in self.PAGINAS_EQUIPO:
            self._archivo(PAGINAS / self.PAGINAS_EQUIPO[ruta])
        elif ruta == "/nivel":
            self._json(self.equipo.nivel(), OTRAS_PAGINAS)
        elif ruta == "/estado":
            self._json(self.equipo.estado())
        elif ruta == "/config.json":
            self._json(self.equipo.config_json())
        elif ruta == "/historial.json":
            self._lista_historial()
        elif ruta == "/historial":
            self._archivo_historial(consulta.get("archivo", ["0"])[0],
                                    consulta.get("tanque") == ["otro"])
        else:
            self._no_encontrada()

    def do_POST(self):
        ruta = urllib.parse.urlsplit(self.path).path
        cuerpo = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        tipo = self.headers.get("Content-Type", "")
        if self._apagado():
            return
        if ruta != "/config":
            return self._no_encontrada()
        if not self._autorizado():
            return
        try:
            self.equipo.guardar_config(leer_formulario(tipo, cuerpo))
        except ConfigRechazada as e:
            self._responder(e.codigo, TEXTO, str(e))
        else:
            self._responder(200, TEXTO, "Guardado. Reiniciando...")

    def _autorizado(self):
        tipo, _, datos = self.headers.get("Authorization", "").partition(" ")
        try:
            usuario, _, clave = base64.b64decode(datos).decode("utf-8").partition(":")
        except (binascii.Error, UnicodeDecodeError):
            usuario = clave = ""
        if tipo.lower() == "basic" and self.equipo.autorizado(usuario, clave):
            return True
        self._responder(401, TEXTO, "", {
            "WWW-Authenticate": 'Basic realm="Medidor de nivel"'})
        return False

    def _apagado(self):
        """Mientras reinicia, el equipo no contesta."""
        if self.equipo.apagado:
            self.close_connection = True
            return True
        return False

    def _no_encontrada(self):
        self._responder(404, TEXTO,
                        self.equipo.config.nombre + ": página no encontrada")

    # -- Historial: el del equipo, o el inventado si lo pide el panel ---------

    def _simulado(self, tanque, semilla):
        """tanque es el de historial.json: de ahí sale la capacidad."""
        config = dataclasses.replace(self.equipo.config,
                                     litros=float(tanque["capacidad_litros"]))
        return historial_simulado.generar(
            config, time.time(), time.localtime().tm_gmtoff, semilla)[0]

    def _lista_historial(self):
        datos = self.equipo.historial_json()
        if self.mundo.ver_simulado:
            for semilla, tanque in enumerate((datos, datos.get("otro")), 1):
                if tanque:
                    tanque["primero"] = 1
                    tanque["ultimo"] = len(self._simulado(tanque, semilla))
                    tanque["nombre"] += " (DATOS SIMULADOS)"
        self._json(datos, OTRAS_PAGINAS)

    def _archivo_historial(self, texto, otro):
        n = int(texto) if re.fullmatch(r"[0-9]{1,9}", texto) else 0
        if self.mundo.ver_simulado:
            lista = self.equipo.historial_json()
            tanque = lista.get("otro") if otro else lista
            datos = self._simulado(tanque, 2 if otro else 1).get(n) if tanque else None
        else:
            datos = (self.equipo.historial_otro if otro
                     else self.equipo.historial).leer(n)
        if datos is None:
            return self._responder(404, TEXTO, "No existe ese archivo")
        self._responder(200, "application/octet-stream", datos, OTRAS_PAGINAS)

    # -- Respuestas ----------------------------------------------------------

    def _archivo(self, archivo):
        self._responder(200, HTML, archivo.read_bytes())

    def _json(self, datos, encabezados=None):
        self._responder(200, "application/json",
                        json.dumps(datos, ensure_ascii=False), encabezados)

    def _responder(self, codigo, tipo, contenido, encabezados=None):
        datos = contenido.encode("utf-8") if isinstance(contenido, str) else contenido
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(datos)))
        self.send_header("Cache-Control", "no-store")
        for nombre, valor in (encabezados or {}).items():
            self.send_header(nombre, valor)
        self.end_headers()
        self.wfile.write(datos)

    def log_message(self, *args):
        pass


class PedidoConPanel(Pedido):
    """El del secundario, que además tiene el panel de la simulación."""

    principal = None
    puerto_principal = 0

    def do_GET(self):
        ruta = urllib.parse.urlsplit(self.path).path
        if ruta == "/sim":
            self._archivo(AQUI / "panel.html")
        elif ruta == "/sim/estado":
            wifi = self.principal.estado()["wifi"]
            self._json({**self.mundo.estado(),
                        "reiniciando": self.equipo.apagado,
                        "puerto_principal": self.puerto_principal,
                        "principal_reiniciando": self.principal.apagado,
                        "principal_wifi": {c: wifi[c] for c in
                                           ("estado", "red", "motivo",
                                            "proximo_intento_s")}})
        else:
            super().do_GET()

    def do_POST(self):
        if urllib.parse.urlsplit(self.path).path == "/sim/ajustar":
            self._ajustar()
        else:
            super().do_POST()

    def _ajustar(self):
        cuerpo = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        # Exigir JSON impide que otra página abierta maneje el panel.
        if not self.headers.get("Content-Type", "").startswith("application/json"):
            return self._responder(415, TEXTO, "Se espera JSON")
        try:
            self.mundo.ajustar(json.loads(cuerpo))
        except (ValueError, TypeError) as e:
            return self._responder(400, TEXTO, str(e))
        self._json({})


class Servidor(ThreadingHTTPServer):
    daemon_threads = True
    # En Windows, reutilizar la dirección dejaría abrir dos copias a la vez.
    allow_reuse_address = sys.platform != "win32"


class Coppelia:
    """El CoppeliaSim del medidor: lo abre y se conecta a él."""

    def __init__(self, programa, puerto):
        self.puerto = puerto
        self._proceso = None if self._responde() else self._abrir(programa)

    def _responde(self):
        with socket.socket() as s:
            s.settimeout(1)
            return s.connect_ex(("127.0.0.1", self.puerto)) == 0

    def _abrir(self, programa):
        orden = [str(programa), "-GzmqRemoteApi.rpcPort=%d" % self.puerto]
        if ARCHIVO_ESCENA.exists():
            orden.append(str(ARCHIVO_ESCENA))
        # Separado de esta ventana: Ctrl+C acá no debe cerrarlo.
        aparte = ({"creationflags": subprocess.DETACHED_PROCESS}
                  if sys.platform == "win32" else {"start_new_session": True})
        try:
            proceso = subprocess.Popen(
                orden, cwd=Path(programa).parent, stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **aparte)
        except OSError as e:
            print("No se pudo abrir CoppeliaSim (%s).\nIndicá dónde está con "
                  '--coppelia "C:\\ruta\\coppeliaSim.exe".' % e)
            return None
        print("Abriendo un CoppeliaSim para el medidor, en el puerto %d..."
              % self.puerto)
        return proceso

    def conectar(self):
        if not self._responde():
            if self._proceso and self._proceso.poll() is None:
                raise escena.ErrorEscena("CoppeliaSim se está abriendo.")
            raise escena.ErrorEscena(
                "El CoppeliaSim del medidor no está abierto. La versión Edu "
                "admite uno solo a la vez: si estás usando otra simulación, "
                "cuando termines cerrala y volvé a ejecutar iniciar.bat.")
        nueva = escena.EscenaCoppelia(self.puerto)
        if not ARCHIVO_ESCENA.exists():
            nueva.guardar(ARCHIVO_ESCENA)
            print("Escena guardada en", ARCHIVO_ESCENA)
        return nueva


def config_inicial(archivo, **redes):
    """La de configuraciones/, con redes y claves inventadas.

    Nunca lee data/configuracion.json, que tiene la clave real de la casa.
    """
    try:
        c = Configuracion.desde_json(
            (CONFIGURACIONES / archivo).read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        c = Configuracion()
    c.ap_pass = CLAVE_AP_INICIAL
    for campo, valor in redes.items():
        setattr(c, campo, valor)
    return c


def crear_equipos(mundo, carpeta):
    """Devuelve el secundario y el principal, ya enlazados."""
    secundario = Esp01(
        carpeta / "configuracion_virtual.json", carpeta / "historial_virtual",
        mundo.pulso_us, radio=RadioCasa(mundo),
        config_inicial=config_inicial(
            "secundario.json", ssid="WiFi_Simulada", ssid2="WiFi_Simulada_EXT",
            pass_="clave-simulada", enlace=False, ap_ssid="TanqueSecundario"))
    principal = Esp01(
        carpeta / "configuracion_virtual_principal.json",
        carpeta / "historial_virtual_principal", mundo.pulso_principal_us,
        radio=RadioEnlace(secundario, mundo.senal_enlace),
        config_inicial=config_inicial(
            "principal.json", ssid="TanqueSecundario", ssid2="",
            pass_=CLAVE_AP_INICIAL, enlace=True, ap_ssid="TanquePrincipal"))
    return secundario, principal


def avisar_si_cambio_el_programa():
    try:
        texto = (PROYECTO / "src" / "web.h").read_text(encoding="utf-8")
    except OSError:
        return
    m = re.search(r'VERSION_PROGRAMA\s+"([^"]+)"', texto)
    if m and m[1] != VERSION:
        print("Atención: el programa del ESP-01 es la versión %s y esta réplica "
              "sigue a la %s." % (m[1], VERSION))


def hacer_andar(equipo):
    """Hilo de fondo: el loop() del ESP-01."""
    while True:
        try:
            equipo.actualizar()
        except OSError as e:
            print("No se pudo usar el historial virtual (%s)." % e, flush=True)
            time.sleep(5)
        time.sleep(0.01)


def en_segundo_plano(funcion, *args):
    threading.Thread(target=funcion, args=args, daemon=True).start()


def main():
    p = argparse.ArgumentParser(description="Medidor de nivel de agua virtual")
    p.add_argument("--puerto", type=int, default=8080,
                   help="el del secundario (%(default)s); el principal usa el que sigue")
    p.add_argument("--sin-coppelia", action="store_true",
                   help="calcula la distancia sin usar CoppeliaSim")
    p.add_argument("--puerto-coppelia", type=int, default=escena.PUERTO,
                   help="puerto del CoppeliaSim del medidor (%(default)s)")
    p.add_argument("--coppelia", default=COPPELIA, metavar="ARCHIVO",
                   help="ubicación de coppeliaSim.exe")
    p.add_argument("--red", action="store_true",
                   help="permite entrar desde otros equipos de la red, como un celular")
    p.add_argument("--no-abrir", action="store_true", help="no abre el navegador")
    args = p.parse_args()

    if not args.sin_coppelia:
        try:
            import coppeliasim_zmqremoteapi_client  # noqa: F401
        except ImportError:
            sys.exit("Falta una biblioteca. Instalala con:\n"
                     "  python -m pip install -r requirements.txt")

    mundo = Pedido.mundo = Mundo()
    secundario, principal = crear_equipos(mundo, AQUI)
    avisar_si_cambio_el_programa()

    PedidoConPanel.equipo, PedidoConPanel.principal = secundario, principal
    PedidoConPanel.puerto_principal = args.puerto + 1
    PedidoPrincipal = type("PedidoPrincipal", (Pedido,), {"equipo": principal})
    servidores = []
    for puerto, pedido in ((args.puerto, PedidoConPanel),
                           (args.puerto + 1, PedidoPrincipal)):
        try:
            servidores.append(Servidor(
                ("0.0.0.0" if args.red else "127.0.0.1", puerto), pedido))
        except OSError as e:
            sys.exit("No se pudo usar el puerto %d (%s). Probá con --puerto 8090."
                     % (puerto, e))

    if not args.sin_coppelia:
        coppelia = Coppelia(args.coppelia, args.puerto_coppelia)
        en_segundo_plano(mundo.conexion, coppelia.conectar)
    en_segundo_plano(hacer_andar, secundario)
    en_segundo_plano(hacer_andar, principal)
    en_segundo_plano(mundo.ciclo)
    en_segundo_plano(servidores[1].serve_forever)
    direccion = "http://localhost:%d" % args.puerto
    print("Tanque secundario: %s/\nTanque principal:  http://localhost:%d/\n"
          "Panel:             %s/sim\nCtrl+C para salir."
          % (direccion, args.puerto + 1, direccion), flush=True)
    if not args.no_abrir:
        webbrowser.open(direccion + "/sim")
    try:
        servidores[0].serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
