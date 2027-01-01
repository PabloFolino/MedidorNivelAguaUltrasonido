"""Réplica en Python de la versión 2.6 del programa del ESP-01 (carpeta src/).

Sigue a cada módulo: logica.h, configuracion, sensor, red, enlace, reloj,
historial y web. La WiFi y los servidores de hora se simulan; el resto hace lo
mismo que el equipo. Si cambia src/, hay que repetir el cambio acá.
"""

import json
import math
import re
import struct
import threading
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

VERSION = "2.6"
SEGUNDOS_ARRANQUE = 3.0        # valor elegido: apagado durante el reinicio

NAN = math.nan


def f32(x):
    """Redondea a float de 32 bits, como las variables del ESP-01."""
    return struct.unpack("f", struct.pack("f", x))[0]


def lround(x):
    """lroundf() de C: los medios se alejan de cero."""
    return int(math.copysign(math.floor(abs(x) + 0.5), x))


def numero(x):
    """Un decimal como máximo, y sin decimales si es entero (ArduinoJson)."""
    x = lround(f32(x * 10)) / 10
    return int(x) if x == int(x) else x


# ------------------------------------------------------------------- logica.h
US_POR_CM = 58.0
DISTANCIA_MIN_CM, DISTANCIA_MAX_CM = 2.0, 400.0
LECTURAS_POR_RONDA, LECTURAS_MINIMAS = 5, 3
ESPERAS_S = (5, 10, 30, 60, 300)
SIN_LECTURA_MM, NIVEL_SIN_LECTURA = 0xFFFF, 0x3FFF
NIVEL_HORA_CONFIRMADA, NIVEL_ARRANQUE = 0x4000, 0x8000
REGISTRO = struct.Struct("<IHH")


@dataclass(frozen=True)
class TipoSensor:
    """Lo que cambia de un sensor a otro. El pulso de TRIG no se simula."""
    minimo_cm: float
    entre_lecturas_s: float


SENSORES = {"HC-SR04": TipoSensor(DISTANCIA_MIN_CM, 0.060),
            "JSN-SR04T": TipoSensor(25.0, 0.100)}


def pulso_a_cm(us, minimo_cm):
    if us == 0:
        return NAN
    cm = f32(us / US_POR_CM)
    return cm if minimo_cm <= cm <= DISTANCIA_MAX_CM else NAN


def mediana_valida(lecturas, minimo):
    """Devuelve (mediana, cantidad de lecturas válidas)."""
    orden = sorted(v for v in lecturas if not math.isnan(v))
    c = len(orden)
    if c < minimo or c == 0:
        return NAN, c
    if c % 2:
        return orden[c // 2], c
    return f32(f32(orden[c // 2 - 1] + orden[c // 2]) / 2), c


def medidas_validas(altura, offset, minimo_cm=DISTANCIA_MIN_CM):
    return (offset >= minimo_cm and altura <= DISTANCIA_MAX_CM
            and altura >= f32(offset + 1))


def porcentaje_lleno(altura, offset, distancia):
    if math.isnan(distancia) or not medidas_validas(altura, offset):
        return NAN
    p = f32(f32(f32(altura - distancia) / f32(altura - offset)) * 100)
    return min(max(p, 0.0), 100.0)


def espera_reintento_s(fallos):
    return ESPERAS_S[min(fallos, len(ESPERAS_S)) - 1] if fallos else 0


def armar_registro(t, cm, pct, confirmada, arranque):
    mm = SIN_LECTURA_MM if math.isnan(cm) else lround(f32(cm * 10))
    nivel = NIVEL_SIN_LECTURA if math.isnan(pct) else lround(f32(pct * 100))
    if confirmada:
        nivel |= NIVEL_HORA_CONFIRMADA
    if arranque:
        nivel |= NIVEL_ARRANQUE
    return REGISTRO.pack(t, mm, nivel)


def ip_valida(texto):
    if not re.fullmatch(r"[0-9]{1,3}(\.[0-9]{1,3}){3}", texto):
        return False
    a, b, c, d = map(int, texto.split("."))
    return (max(a, b, c, d) <= 255 and a not in (0, 127) and a < 224
            and d not in (0, 255))


def nombre_de_red_valido(texto, maximo, puntos):
    letras = r"[A-Za-z0-9.-]" if puntos else r"[A-Za-z0-9-]"
    return (0 < len(texto) <= maximo and texto[0] not in "-."
            and texto[-1] not in "-."
            and re.fullmatch(letras + "+", texto) is not None)


# -------------------------------------------------------------- configuracion
MAX_SERVIDORES = 6
CLAVE_AP_INICIAL = "cambiar-1234"
CAMPOS = ("nombre", "litros_total", "litros", "altura", "offset", "sensor", "host", "ssid",
          "ssid2", "pass", "enlace", "ap_ssid", "ap_pass", "ap_ip", "intervalo_min",
          "servidores_hora")
SIN_CLAVES = [c for c in CAMPOS if c not in ("pass", "ap_pass")]


@dataclass
class Configuracion:
    nombre: str = "Tanque sin configurar"
    litros_total: float = 1000.0
    litros: float = 1000.0         # efectivos: los del 100 %
    altura: float = 140.0
    offset: float = 40.0
    sensor: str = "HC-SR04"
    host: str = "medidor-nivel"
    ssid: str = ""
    ssid2: str = ""                # segunda red, opcional
    pass_: str = ""
    enlace: bool = False           # True: ssid es la red propia de otro medidor
    ap_ssid: str = "MedidorNivel"
    ap_pass: str = CLAVE_AP_INICIAL
    ap_ip: str = "192.168.6.1"
    intervalo_min: int = 90
    servidores_hora: list = field(default_factory=lambda: [
        "ar.pool.ntp.org", "time.google.com", "time.cloudflare.com",
        "pool.ntp.org"])

    @classmethod
    def desde_json(cls, texto):
        """Lo que falte, o sea de otro tipo, queda con su valor por omisión."""
        datos = json.loads(texto)
        if not isinstance(datos, dict):
            raise ValueError("no es un objeto JSON")
        datos["pass_"] = datos.pop("pass", "")
        # Hasta la versión 2.5 había un solo dato.
        datos.setdefault("litros_total", datos.get("litros"))
        c = cls()
        for campo, omision in asdict(c).items():
            valor = datos.get(campo)
            tipo = (int, float) if isinstance(omision, float) else type(omision)
            # En Python un bool también es int; para el equipo son distintos.
            if (isinstance(valor, tipo)
                    and isinstance(valor, bool) == isinstance(omision, bool)):
                setattr(c, campo, valor)
        c.servidores_hora = [str(s) for s in c.servidores_hora[:MAX_SERVIDORES]]
        c._a_float()
        return c

    def _a_float(self):
        for campo in ("litros_total", "litros", "altura", "offset"):
            setattr(self, campo, f32(getattr(self, campo)))

    def a_json(self):
        datos = {k.rstrip("_"): v for k, v in asdict(self).items()}
        for campo in ("litros_total", "litros", "altura", "offset"):
            datos[campo] = numero(datos[campo])
        return json.dumps(datos, ensure_ascii=False, indent=2)

    def validar(self):
        """Devuelve "" si es válida, o el motivo. Cuenta bytes, como String."""
        def largo(texto):
            return len(texto.encode("utf-8"))

        if not 1 <= largo(self.nombre) <= 40:
            return "el nombre del tanque debe tener de 1 a 40 caracteres"
        if not (self.litros > 0 and self.litros_total <= 1000000):
            return "los litros deben ser mayores que 0"
        if self.litros > self.litros_total:
            return "los litros efectivos no pueden superar a los totales"
        tipo = SENSORES.get(self.sensor)
        if not tipo:
            return "el tipo de sensor no es válido"
        if not medidas_validas(self.altura, self.offset, tipo.minimo_cm):
            return ("la distancia al fondo debe superar a la del nivel máximo en "
                    "1 cm o más, y con el sensor %s ambas deben estar entre %d y "
                    "400 cm" % (self.sensor, tipo.minimo_cm))
        if not nombre_de_red_valido(self.host, 24, False):
            return ("la dirección .local solo admite letras, números y guiones "
                    "(24 como máximo)")
        if max(largo(self.ssid), largo(self.ssid2)) > 32:
            return "el nombre de la red WiFi admite 32 caracteres como máximo"
        if self.ssid2 and not self.ssid:
            return "para usar una segunda red hay que completar la primera"
        if self.ssid2 and self.ssid2 == self.ssid:
            return ("las dos redes WiFi tienen el mismo nombre: dejar vacía la "
                    "segunda")
        if self.enlace and not self.ssid:
            return ("para enlazar con otro medidor hay que poner el nombre de su "
                    "red")
        if self.enlace and self.ssid2:
            return "al enlazar con otro medidor no se usa una segunda red"
        if self.enlace and self.ssid == self.ap_ssid:
            return ("la red del otro medidor no puede llamarse igual que la "
                    "propia")
        if self.pass_ and not 8 <= largo(self.pass_) <= 63:
            return "la clave WiFi debe tener de 8 a 63 caracteres"
        if not 1 <= largo(self.ap_ssid) <= 32:
            return "el nombre de la red propia debe tener de 1 a 32 caracteres"
        if not 8 <= largo(self.ap_pass) <= 63:
            return "la clave de la red propia debe tener de 8 a 63 caracteres"
        if not ip_valida(self.ap_ip):
            return "la IP de la red propia no es válida"
        if not 10 <= self.intervalo_min <= 1440:
            return "el intervalo de registro debe estar entre 10 y 1440 minutos"
        if not self.servidores_hora:
            return "falta al menos un servidor de hora"
        if not all(nombre_de_red_valido(s, 63, True) for s in self.servidores_hora):
            return "un servidor de hora no es válido"
        return ""


class ConfigRechazada(Exception):
    """El POST /config responde con este código y este texto."""

    def __init__(self, codigo, texto):
        super().__init__(texto)
        self.codigo = codigo


# ------------------------------------------------------------------ historial
REGISTROS_POR_ARCHIVO = 1023
ARCHIVOS_HISTORIAL = 8
ESPERA_HORA_S = 90


class Historial:
    """Archivos 000001.bin, 000002.bin... iguales a los del equipo."""

    def __init__(self, carpeta):
        self.carpeta = Path(carpeta)
        numeros = [int(a.stem) for a in self.carpeta.glob("*.bin")
                   if a.stem.isdigit() and int(a.stem)]
        self.primero, self.ultimo = min(numeros, default=0), max(numeros, default=0)
        self.inicio = None         # (archivo, posición) de este encendido
        self.hora_ultima = 0
        self.primer_registro = True
        self._periodo_ultimo = 0
        self._correccion = None
        if self.ultimo:
            datos = self.leer(self.ultimo)
            completos = len(datos) // REGISTRO.size
            if completos:
                self.hora_ultima = REGISTRO.unpack_from(
                    datos, (completos - 1) * REGISTRO.size)[0]

    def ruta(self, n):
        return self.carpeta / ("%06d.bin" % n)

    def leer(self, n):
        """Contenido del archivo n, o None si no existe."""
        try:
            return self.ruta(n).read_bytes() if n else None
        except FileNotFoundError:
            return None

    @property
    def cantidad(self):
        if not self.ultimo:
            return 0
        return sum(len(self.leer(n) or b"") // REGISTRO.size
                   for n in range(self.primero, self.ultimo + 1))

    def toca(self, periodo):
        return self.primer_registro or periodo > self._periodo_ultimo

    def registrar(self, periodo, hora, cm, pct, confirmada):
        self.agregar(armar_registro(hora, cm, pct, confirmada,
                                    self.primer_registro))
        self.primer_registro = False
        self._periodo_ultimo = periodo

    def pedir_correccion(self, segundos, intervalo_s):
        if not self.primer_registro:
            self._correccion = segundos
            self._periodo_ultimo = (self.hora_ultima + segundos) // intervalo_s

    def corregir_pendiente(self):
        """Devuelve True si había algo para corregir."""
        if self._correccion is None:
            return False
        segundos, self._correccion = self._correccion, None
        self.corregir(segundos)
        return True

    def agregar(self, registro):
        self.carpeta.mkdir(exist_ok=True)
        tamano = len(self.leer(self.ultimo) or b"")
        if (self.ultimo == 0 or tamano >= REGISTROS_POR_ARCHIVO * REGISTRO.size
                or tamano % REGISTRO.size):
            self.ultimo += 1
            tamano = 0
            self.primero = self.primero or self.ultimo
            while self.ultimo - self.primero >= ARCHIVOS_HISTORIAL:
                self.ruta(self.primero).unlink(missing_ok=True)
                self.primero += 1
        if self.inicio is None:
            self.inicio = (self.ultimo, tamano)
        with self.ruta(self.ultimo).open("ab") as f:
            f.write(registro)
        self.hora_ultima = REGISTRO.unpack(registro)[0]

    def corregir(self, segundos):
        """Pone la hora real a los registros hechos desde el encendido."""
        if self.inicio is None:
            return
        desde, posicion = self.inicio
        for n in range(max(desde, self.primero), self.ultimo + 1):
            datos = bytearray(self.leer(n))
            for i in range(posicion if n == desde else 0,
                           len(datos) - REGISTRO.size + 1, REGISTRO.size):
                t, mm, nivel = REGISTRO.unpack_from(datos, i)
                self.hora_ultima = t + segundos
                REGISTRO.pack_into(datos, i, self.hora_ultima, mm,
                                   nivel | NIVEL_HORA_CONFIRMADA)
            temporal = self.carpeta / "tmp"
            temporal.write_bytes(datos)
            temporal.replace(self.ruta(n))


# --------------------------------------------------------------------- enlace
ENTRE_ENVIOS_S, VIGENCIA_ENLACE_S = 5.0, 30.0
LARGO_MENSAJE = 400


def medicion_a_json(estado, cm, pct, validas, nombre, capacidad, total):
    """Una medición con el formato de /nivel. Sin lectura, tres valores en null."""
    hay = not math.isnan(cm)
    return {
        "estado": estado,
        "distancia_cm": numero(cm) if hay else None,
        "porcentaje": lround(pct) if hay else None,
        "litros": lround(f32(f32(pct * capacidad) / 100)) if hay else None,
        "lecturas_validas": validas,
        "nombre": nombre,
        "capacidad_litros": numero(capacidad),
        "capacidad_total_litros": numero(total),
    }


def leer_medicion(datos):
    """Valores del mensaje de otro medidor, o None si alguno no cumple."""
    def valor(campo, maximo):
        v = datos.get(campo)
        es_numero = isinstance(v, (int, float)) and not isinstance(v, bool)
        return f32(v) if es_numero and 0 <= v <= maximo else None

    nombre, estado = datos.get("nombre"), datos.get("estado")
    capacidad = valor("capacidad_litros", 1000000)
    total = (valor("capacidad_total_litros", 1000000)
             if "capacidad_total_litros" in datos else capacidad)   # la 2.5 no lo manda
    if (estado not in ("ok", "sin_lectura", "iniciando") or capacidad is None or total is None
            or not isinstance(nombre, str)
            or not 1 <= len(nombre.encode("utf-8")) <= 40):
        return None
    cm = pct = NAN
    if estado == "ok":
        cm = valor("distancia_cm", 400)
        exacto = datos.get("porcentaje_exacto")
        es_numero = isinstance(exacto, (int, float)) and not isinstance(exacto, bool)
        pct = valor("porcentaje_exacto" if es_numero else "porcentaje", 100)
        if cm is None or pct is None:
            return None
    validas = datos.get("lecturas_validas")
    if not isinstance(validas, int) or not 0 <= validas <= 255:
        validas = 0
    return estado, cm, pct, validas, nombre, capacidad, total


# ------------------------------------------------------------ la WiFi simulada
class Radio:
    """Lo que el equipo encuentra en el aire. Esta es una casa con una red."""

    ip = "192.168.0.50"            # la que recibe el equipo; inventada
    internet = True

    def senales(self, config):
        """Señal en dBm de ssid y de ssid2. None si no llega."""
        return -60, None

    def rechazo(self, config):
        """Por qué la red no acepta al equipo, o "" si lo acepta."""
        return ""

    def sesion(self):
        """Si cambia, la red se reinició y desconectó al equipo."""
        return 0

    def enviar(self, texto):
        """Mensaje para el otro medidor. Devuelve su respuesta, o None."""
        return None


class RadioEnlace(Radio):
    """La del medidor lejano: la única red que le llega es la propia del otro."""

    internet = False

    def __init__(self, otro, senal=lambda: -65):
        self._otro, self._senal = otro, senal

    @property
    def ip(self):
        return self._otro.config.ap_ip.rpartition(".")[0] + ".100"

    def senales(self, config):
        llega = not self._otro.apagado and config.ssid == self._otro.config.ap_ssid
        return self._senal() if llega else None, None

    def rechazo(self, config):
        return ("" if config.pass_ == self._otro.config.ap_pass
                else "clave incorrecta")

    def sesion(self):
        return self._otro.encendido

    def enviar(self, texto):
        return self._otro.recibir(texto)


# ------------------------------------------------------------------ el equipo
ENTRE_RONDAS_S = 2.0
DEMORA_REINICIO_S = 1.5
VIGENCIA_S = 3 * 3600
HORA_BASE = 1767225600             # 01/01/2026
BUSQUEDA_S = INTENTO_S = 2.0       # lo que tarda la radio simulada; elegido
TOLERANCIA_CORTE_S = 5.0


class Esp01:
    """El equipo completo. actualizar() es una vuelta de loop()."""

    def __init__(self, archivo_config, carpeta_historial, leer_pulso_us,
                 radio=None, config_inicial=None,
                 millis=time.monotonic, hora_real=time.time):
        self.archivo = Path(archivo_config)
        self.carpeta_historial = Path(carpeta_historial)
        # En el equipo son /otro.json y la carpeta /o.
        self.archivo_otro = self.archivo.with_name(self.archivo.stem + "_otro.json")
        self.carpeta_otro = self.carpeta_historial.with_name(
            self.carpeta_historial.name + "_otro")
        self.leer_pulso_us = leer_pulso_us
        self.radio = radio or Radio()
        self.config_inicial = config_inicial or Configuracion()
        self._millis, self._hora_real = millis, hora_real
        self._candado = threading.Lock()
        self._vuelve = -math.inf
        self.setup()

    # -- Arranque ------------------------------------------------------------

    def setup(self):
        ahora = self._millis()
        self.encendido = ahora
        self._leer_config()
        self.historial = Historial(self.carpeta_historial)
        self.historial_otro = Historial(self.carpeta_otro)
        # sensor: (distancia, porcentaje, válidas), o None hasta la primera ronda
        self.medicion = None
        self._lecturas = []
        self._inicio_ronda = ahora - ENTRE_RONDAS_S
        self._ultima_lectura = ahora
        # reloj
        self._hora_inicial = max(self.historial.hora_ultima, HORA_BASE)
        self._desfase = self._hora_inicial - ahora
        self.confirmado = False
        self._ultima_respuesta = 0.0
        self._servidor = ""
        # enlace
        # Última medición del otro medidor, y cuándo llegó. None si no se conoce
        # a ninguno; la hora es None si no mandó nada desde el encendido.
        self._otro = self._leer_otro()
        self._otro_por_guardar = False
        self._ultimo_envio = ahora
        self._respuesta_enlace = None
        # web
        self._nueva = None
        self._guardado_desde = 0.0
        # red
        self.fallos, self.motivo = 0, ""
        self.red = "sin_configurar"
        self._red_desde = ahora
        self._sesion = None
        self._candidatas = []      # redes para probar: 0 es ssid, 1 es ssid2
        if self.config.ssid:
            self._empezar(ahora)

    def _leer_config(self):
        self.config, self.error_config = self.config_inicial, ""
        try:
            c = Configuracion.desde_json(self.archivo.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return
        except (ValueError, TypeError) as e:
            self.error_config = ("El archivo de configuración está dañado (%s): se "
                                 "usan los valores por omisión" % e)
        else:
            error = c.validar()
            if error:
                self.error_config = ("Configuración rechazada: %s. Se usan los "
                                     "valores por omisión" % error)
            else:
                self.config = c
                return
        self.config = Configuracion()

    @property
    def apagado(self):
        return self._millis() < self._vuelve

    def actualizar(self):
        if self.apagado:
            return
        with self._candado:
            ahora = self._millis()
            self._actualizar_red(ahora)
            self._actualizar_reloj(ahora)
            self._actualizar_sensor(ahora)
            self._actualizar_enlace(ahora)
            self._actualizar_historial(ahora)
            self._actualizar_web(ahora)

    # -- sensor.cpp ----------------------------------------------------------

    def _actualizar_sensor(self, ahora):
        tipo = SENSORES[self.config.sensor]
        if not self._lecturas:
            if ahora - self._inicio_ronda < ENTRE_RONDAS_S:
                return
            self._inicio_ronda = ahora
        elif ahora - self._ultima_lectura < tipo.entre_lecturas_s:
            return
        self._ultima_lectura = ahora
        self._lecturas.append(pulso_a_cm(self.leer_pulso_us(), tipo.minimo_cm))
        if len(self._lecturas) < LECTURAS_POR_RONDA:
            return
        cm, validas = mediana_valida(self._lecturas, LECTURAS_MINIMAS)
        self._lecturas = []
        pct = porcentaje_lleno(self.config.altura, self.config.offset, cm)
        self.medicion = (cm, pct, validas)

    # -- red.cpp: una red funciona si su señal llega; si no, no se la encuentra -

    def _pasar_a(self, estado, ahora):
        self.red, self._red_desde = estado, ahora

    def _empezar(self, ahora):
        """Con una sola red se conecta directo. Con dos, primero las busca."""
        if self.config.ssid2:
            self._candidatas = []
            self._pasar_a("buscando", ahora)
        else:
            self._candidatas = [0]
            self._pasar_a("intentando", ahora)

    def _fallar(self, ahora, motivo):
        self.fallos += 1
        self.motivo = motivo
        self._pasar_a("esperando", ahora)

    def _senal(self):
        """Señal de la red en uso o a prueba; None si no llega."""
        if not self._candidatas:
            return None
        return self.radio.senales(self.config)[self._candidatas[0]]

    def nombre_red(self):
        segunda = self._candidatas and self._candidatas[0] == 1
        return self.config.ssid2 if segunda else self.config.ssid

    def _con_red(self):
        """Conectado, y sin un corte en este momento."""
        return (self.red == "conectada" and self._senal() is not None
                and self.radio.sesion() == self._sesion)

    def _actualizar_red(self, ahora):
        pasado = ahora - self._red_desde
        if self.red == "buscando" and pasado >= BUSQUEDA_S:
            senales = self.radio.senales(self.config)
            # A igual señal queda primero ssid, porque sorted() es estable.
            self._candidatas = sorted(
                (i for i in (0, 1) if senales[i] is not None),
                key=lambda i: -senales[i])
            if self._candidatas:
                self._pasar_a("intentando", ahora)
            else:
                self._fallar(ahora, "no se encuentra ninguna de las dos redes")
        elif self.red == "intentando" and pasado >= INTENTO_S:
            motivo = ("no se encuentra la red" if self._senal() is None
                      else self.radio.rechazo(self.config))
            if not motivo:
                self.fallos, self.motivo = 0, ""
                self._sesion = self.radio.sesion()
                self._pasar_a("conectada", ahora)
            elif len(self._candidatas) > 1:
                self._candidatas.pop(0)          # prueba enseguida la otra
                self._pasar_a("intentando", ahora)
            else:
                self._fallar(ahora, motivo)
        elif self.red == "esperando" and pasado >= espera_reintento_s(self.fallos):
            self._empezar(ahora)
        elif self.red == "conectada":
            if self._con_red():
                self._red_desde = ahora          # última vez con señal
            elif pasado >= TOLERANCIA_CORTE_S:
                self._empezar(ahora)

    # -- reloj.cpp: el primer servidor de la lista responde enseguida ---------

    def _actualizar_reloj(self, ahora):
        if self.config.enlace or not self.radio.internet or not self._con_red():
            return
        if self.confirmado and ahora - self._ultima_respuesta < 3600:
            return
        self._aceptar_hora(ahora, self._hora_real(), self.config.servidores_hora[0])

    def _recibir_hora(self, ahora, utc):
        """Hora que manda el otro medidor."""
        if utc <= HORA_BASE:
            return
        # 1 s: demora del mensaje y redondeo
        cambia = not self.confirmado or abs(utc - self.hora(ahora)) > 1
        self._aceptar_hora(ahora, utc if cambia else None, "otro medidor")

    def _aceptar_hora(self, ahora, nueva, origen):
        anterior = self.hora(ahora)
        if nueva is not None:
            self._desfase = nueva - ahora
        if not self.confirmado:
            self.confirmado = True
            for historial in (self.historial, self.historial_otro):
                historial.pedir_correccion(self.hora(ahora) - anterior,
                                           self.config.intervalo_min * 60)
        self._ultima_respuesta, self._servidor = ahora, origen

    def hora(self, ahora=None):
        return int(self._desfase + (self._millis() if ahora is None else ahora))

    def _origen_hora(self, ahora):
        if not self.confirmado:
            return "interno_estimado"
        vigente = ahora - self._ultima_respuesta < VIGENCIA_S
        return "servidor" if vigente else "interno_ajustado"

    # -- enlace.cpp: el mensaje UDP pasa por la radio simulada ----------------

    def _actualizar_enlace(self, ahora):
        """Lado lejano: manda su medición y recibe la hora."""
        if (not self.config.enlace or not self._con_red()
                or ahora - self._ultimo_envio < ENTRE_ENVIOS_S):
            return
        self._ultimo_envio = ahora
        datos = self._medicion_json()
        if datos["estado"] == "ok":
            # /nivel redondea a enteros; las estadísticas necesitan los decimales.
            datos["porcentaje_exacto"] = lround(f32(self.medicion[1] * 100)) / 100
        texto = self.radio.enviar(json.dumps(datos, ensure_ascii=False))
        if texto is None:
            return
        respuesta = json.loads(texto)
        self._respuesta_enlace = ahora
        if respuesta["confirmada"]:
            self._recibir_hora(ahora, respuesta["utc"])

    def recibir(self, texto):
        """Lado que muestra los dos tanques. Contesta solo si acepta el mensaje."""
        if len(texto.encode("utf-8")) >= LARGO_MENSAJE:
            return None
        try:
            datos = json.loads(texto)
        except ValueError:
            return None
        medicion = leer_medicion(datos) if isinstance(datos, dict) else None
        with self._candado:
            if medicion is None or self.config.enlace or self.apagado:
                return None
            ahora = self._millis()
            if self._otro is None or self._otro[0][4:] != medicion[4:]:
                self._otro_por_guardar = True
            self._otro = medicion, ahora
            return json.dumps({"utc": self.hora(ahora),
                               "confirmada": self.confirmado})

    def _leer_otro(self):
        """Nombre y capacidades guardados, para cuando el otro no responde."""
        if self.config.enlace:
            return None
        try:
            datos = json.loads(self.archivo_otro.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        medicion = (leer_medicion({**datos, "estado": "iniciando"})
                    if isinstance(datos, dict) else None)
        return medicion and (medicion, None)

    def _guardar_otro(self):
        if self._otro_por_guardar:
            self._otro_por_guardar = False
            *_, nombre, capacidad, total = self._otro[0]
            self.archivo_otro.write_text(
                json.dumps({"nombre": nombre, "capacidad_litros": numero(capacidad),
                            "capacidad_total_litros": numero(total)},
                           ensure_ascii=False), encoding="utf-8")

    def _otro_vigente(self, ahora):
        recibida = self._otro and self._otro[1]
        return recibida is not None and ahora - recibida < VIGENCIA_ENLACE_S

    # -- historial.cpp: una escritura por vuelta -----------------------------

    def _actualizar_historial(self, ahora):
        if (self.historial.corregir_pendiente()
                or self.historial_otro.corregir_pendiente()):
            return
        hora = self.hora(ahora)
        periodo = hora // (self.config.intervalo_min * 60)
        esperar = not self.confirmado and ahora - self.encendido < ESPERA_HORA_S

        def toca(historial):
            return (historial.toca(periodo)
                    and not (historial.primer_registro and esperar))

        if self.medicion is not None and toca(self.historial):
            cm, pct, _ = self.medicion
            self.historial.registrar(periodo, hora, cm, pct, self.confirmado)
        elif (toca(self.historial_otro) and self._otro_vigente(ahora)
              and self._otro[0][0] != "iniciando"):
            _, cm, pct, *_ = self._otro[0]
            self.historial_otro.registrar(periodo, hora, cm, pct, self.confirmado)
        else:
            self._guardar_otro()

    # -- web.cpp -------------------------------------------------------------

    def _actualizar_web(self, ahora):
        if self._nueva and ahora - self._guardado_desde >= DEMORA_REINICIO_S:
            temporal = self.archivo.with_suffix(".tmp")
            try:
                temporal.write_text(self._nueva.a_json(), encoding="utf-8")
                temporal.replace(self.archivo)
            except OSError:
                self._nueva = None
                self.error_config = ("No se pudo escribir la configuración nueva: "
                                     "sigue la anterior")
                return
            self.setup()
            self._vuelve = ahora + SEGUNDOS_ARRANQUE

    def autorizado(self, usuario, clave):
        return usuario == "admin" and clave == self.config.ap_pass

    def _medicion_json(self):
        cm, pct, validas = self.medicion or (NAN, NAN, 0)
        estado = ("iniciando" if self.medicion is None
                  else "sin_lectura" if math.isnan(cm) else "ok")
        return medicion_a_json(estado, cm, pct, validas, self.config.nombre,
                               self.config.litros, self.config.litros_total)

    def nivel(self):
        datos = self._medicion_json()
        if self._otro:
            medicion, recibida = self._otro
            ahora = self._millis()
            datos["otro"] = {
                "vigente": self._otro_vigente(ahora),
                "hace_s": None if recibida is None else int(ahora - recibida),
                **medicion_a_json(*medicion)}
        return datos

    def historial_json(self):
        def lista(historial, nombre, capacidad):
            return {"nombre": nombre, "capacidad_litros": numero(capacidad),
                    "intervalo_min": self.config.intervalo_min,
                    "primero": historial.primero, "ultimo": historial.ultimo}

        datos = lista(self.historial, self.config.nombre, self.config.litros)
        if self._otro:
            datos["otro"] = lista(self.historial_otro, *self._otro[0][4:6])
        return datos

    def estado(self):
        ahora = self._millis()
        espera = 0
        if self.red == "esperando":
            espera = max(0, math.ceil(espera_reintento_s(self.fallos)
                                      - (ahora - self._red_desde)))
        wifi = {"estado": self.red, "red": self.nombre_red(), "fallos": self.fallos,
                "motivo": self.motivo, "proximo_intento_s": espera}
        if self.red == "conectada":
            wifi.update(ip=self.radio.ip, senal_dbm=self._senal())
        enlace = {}
        if self.config.enlace:
            responde = (self._respuesta_enlace is not None
                        and ahora - self._respuesta_enlace < VIGENCIA_ENLACE_S)
            enlace["enlace"] = "ok" if responde else "sin_respuesta"
        return {
            "version": VERSION,
            "encendido_s": int(ahora - self.encendido),
            "memoria_libre": 0,        # no se simula
            "sensor": self.config.sensor,
            "archivos_ok": True,
            "aviso_config": self.error_config,
            "wifi": wifi,
            **enlace,
            "hora": {"utc": self.hora(ahora), "origen": self._origen_hora(ahora),
                     "servidor": self._servidor},
            "registros": self.historial.cantidad,
        }

    def config_json(self):
        datos = json.loads(self.config.a_json())
        return {**{c: datos[c] for c in SIN_CLAVES},
                "pass_guardada": bool(self.config.pass_),
                "ap_pass_inicial": self.config.ap_pass == CLAVE_AP_INICIAL}

    def guardar_config(self, campos):
        """POST /config. Si algo está mal, lanza ConfigRechazada."""
        for campo in CAMPOS:
            # Las páginas anteriores no mandan estos dos: queda lo que está.
            if campo not in campos and campo not in ("sensor", "litros_total"):
                raise ConfigRechazada(400, "Falta el campo " + campo)
        try:
            litros, altura, offset, intervalo = (
                self._a_numero(campos[c])
                for c in ("litros", "altura", "offset", "intervalo_min"))
            total = (self._a_numero(campos["litros_total"])
                     if "litros_total" in campos
                     else max(self.config.litros_total, litros))
        except ValueError:
            raise ConfigRechazada(400, "Hay un número mal escrito") from None
        c = Configuracion(
            nombre=campos["nombre"], litros_total=total, litros=litros, altura=altura, offset=offset,
            sensor=campos.get("sensor", self.config.sensor), host=campos["host"], ssid=campos["ssid"],
            ssid2=campos["ssid2"],
            # Una clave vacía significa «dejar la que está».
            pass_=campos["pass"] or (self.config.pass_ if campos["ssid"]
                                     == self.config.ssid else ""),
            enlace=campos["enlace"] == "1",
            ap_ssid=campos["ap_ssid"],
            ap_pass=campos["ap_pass"] or self.config.ap_pass,
            ap_ip=campos["ap_ip"],
            intervalo_min=int(intervalo) if 0 <= intervalo <= 65535 else 0,
            servidores_hora=re.findall(r"[^, \n\r\t]+",
                                       campos["servidores_hora"])[:MAX_SERVIDORES])
        error = c.validar()
        if not error and c.ssid and not c.pass_:
            error = "falta la clave de la red WiFi"
        if error:
            raise ConfigRechazada(400, "No se guardó: " + error)
        with self._candado:
            if self._nueva:
                raise ConfigRechazada(503, "Ya se está guardando otra configuración")
            self._nueva, self._guardado_desde = c, self._millis()

    @staticmethod
    def _a_numero(texto):
        if not re.fullmatch(r"\s*[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?", texto):
            raise ValueError(texto)
        return f32(float(texto))
