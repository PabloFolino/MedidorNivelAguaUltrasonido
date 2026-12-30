"""Escena del medidor virtual: la arma en CoppeliaSim, mueve el agua y lee el sensor.

Se comunica con CoppeliaSim por la "ZeroMQ remote API". Usa un puerto propio
para convivir con otro CoppeliaSim abierto, que normalmente ocupa el 23000.
Medidas en metros dentro de la escena y en centímetros hacia afuera.
"""

import math
import threading
import time

# --- Tanque físico simulado -------------------------------------------------
# Es el tanque "real" de la escena. NO cambia con la página de configuración:
# la página solo cambia lo que el equipo CREE que mide el tanque.
# Diámetro y alto: medidas del tanque secundario dadas por el usuario. La
# ubicación del sensor sale de configuraciones/secundario.json; falta medirla.
DIAMETRO_CM = 72.0
ALTO_TANQUE_CM = 124.0
ALTURA_SENSOR_CM = 140.0   # del fondo del tanque al sensor
NIVEL_LLENO_CM = 100.0     # altura de agua con el tanque lleno
NIVEL_MAXIMO_CM = 105.0    # tope de la simulación (permite probar más de 100 %)
RADIO_AGUA = DIAMETRO_CM / 200
LITROS_POR_CM = math.pi * (DIAMETRO_CM / 2) ** 2 / 1000

# --- HC-SR04 (hoja de datos) ------------------------------------------------
SENSOR_MIN_CM = 2.0
SENSOR_MAX_CM = 400.0
SENSOR_ANGULO_GRADOS = 15.0

# --- Armado de la escena ----------------------------------------------------
RAIZ = "MedidorVirtual"
ALTO_TORRE = 1.10          # la torre oculta la parte del agua que baja del fondo
ALTO_AGUA = NIVEL_MAXIMO_CM / 100
Z_FONDO = ALTO_TORRE
Z_SENSOR = Z_FONDO + ALTURA_SENSOR_CM / 100

PUERTO = 23100
ESPERA_MS = 3000           # sin respuesta en este tiempo: CoppeliaSim no está


class ErrorEscena(Exception):
    """Problema que el usuario tiene que resolver; el texto dice cómo."""


class SensorMatematico:
    """Reemplaza a la escena cuando falta: agua plana y sensor perfecto."""

    def fijar_nivel(self, nivel_cm):
        self._nivel = nivel_cm

    def distancia_cm(self):
        return ALTURA_SENSOR_CM - self._nivel


class EscenaCoppelia:
    """Conexión con CoppeliaSim. Se puede usar desde varios hilos."""

    def __init__(self, puerto=PUERTO):
        import zmq
        from coppeliasim_zmqremoteapi_client import RemoteAPIClient

        self._candado = threading.Lock()
        self._nivel_enviado = None
        self._ultimo_envio = 0.0
        self._cliente = RemoteAPIClient(port=puerto)
        # Sin estos límites, el programa queda esperando para siempre si
        # CoppeliaSim está cerrado.
        self._cliente.socket.setsockopt(zmq.RCVTIMEO, ESPERA_MS)
        self._cliente.socket.setsockopt(zmq.LINGER, 0)
        try:
            self.sim = self._cliente.require("sim")
        except zmq.Again:
            raise ErrorEscena(
                "El CoppeliaSim del medidor no responde en el puerto %d. Puede "
                "estar cargando; si no abre, cerrá este programa y volvé a "
                "ejecutar iniciar.bat." % puerto) from None
        self._buscar_o_crear()

    # -- Escena --------------------------------------------------------------

    def _buscar(self, ruta):
        return self.sim.getObject(ruta, {"noError": True})

    def _buscar_o_crear(self):
        if self._buscar("/" + RAIZ) == -1:
            if not self._escena_vacia():
                raise ErrorEscena(
                    "La escena abierta en CoppeliaSim no es la del medidor. Abrí "
                    "medidor_nivel.ttt, o una escena nueva con File > New scene.")
            self._crear()
        self._agua = self.sim.getObject("/%s/Agua" % RAIZ)
        self._sensor = self.sim.getObject("/%s/SensorHCSR04" % RAIZ)

    def _escena_vacia(self):
        """Solo se arma el tanque en una escena nueva: sin archivo, detenida y
        sin más formas que el piso. Así no se toca el trabajo de otro proyecto."""
        sim = self.sim
        if sim.getStringParam(sim.stringparam_scene_path_and_name):
            return False
        if sim.getSimulationState() != sim.simulation_stopped:
            return False
        for h in sim.getObjectsInTree(sim.handle_scene, sim.sceneobject_shape):
            raiz = h
            while (padre := sim.getObjectParent(raiz)) != -1:
                raiz = padre
            if "floor" not in sim.getObjectAlias(raiz).lower():
                return False
        return True

    def _forma(self, nombre, tipo, medidas, posicion, color,
               transparencia=0.0, detectable=False, opciones=0):
        sim = self.sim
        h = sim.createPrimitiveShape(tipo, medidas, opciones)
        sim.setObjectAlias(h, nombre)
        sim.setObjectPosition(h, posicion, sim.handle_world)
        # Fija y sin choques: la simulación no necesita física.
        sim.setObjectInt32Param(h, sim.shapeintparam_static, 1)
        sim.setObjectInt32Param(h, sim.shapeintparam_respondable, 0)
        sim.setObjectSpecialProperty(
            h, sim.objectspecialproperty_detectable if detectable else 0)
        sim.setShapeColor(h, None, sim.colorcomponent_ambient_diffuse, color)
        if transparencia:
            sim.setShapeColor(h, None, sim.colorcomponent_transparency,
                              [transparencia])
        return h

    def _crear(self):
        sim = self.sim
        cubo, cilindro = sim.primitiveshape_cuboid, sim.primitiveshape_cylinder
        d_agua = 2 * RADIO_AGUA
        d_tanque = d_agua + 0.02
        alto_tanque = ALTO_TANQUE_CM / 100
        alto_boca = ALTURA_SENSOR_CM / 100 - alto_tanque

        torre = self._forma(RAIZ, cubo, [1.0, 1.0, ALTO_TORRE - 0.004],
                            [0, 0, (ALTO_TORRE - 0.004) / 2], [0.62, 0.60, 0.57])
        piezas = [
            self._forma("Fondo", cilindro, [d_tanque, d_tanque, 0.004],
                        [0, 0, Z_FONDO - 0.002], [0.25, 0.27, 0.30],
                        detectable=True),
            self._forma("Pared", cilindro, [d_tanque, d_tanque, alto_tanque],
                        [0, 0, Z_FONDO + alto_tanque / 2], [0.75, 0.80, 0.85],
                        transparencia=0.85, detectable=True, opciones=4),
            self._forma("Boca", cilindro, [0.20, 0.20, alto_boca],
                        [0, 0, Z_SENSOR - alto_boca / 2], [0.75, 0.80, 0.85],
                        transparencia=0.75, detectable=True, opciones=4),
            self._forma("Agua", cilindro, [d_agua, d_agua, ALTO_AGUA],
                        [0, 0, self._z_agua(0)], [0.15, 0.50, 0.90],
                        transparencia=0.25, detectable=True),
            self._forma("Caja", cubo, [0.09, 0.06, 0.04],
                        [0, 0, Z_SENSOR + 0.03], [0.10, 0.10, 0.12]),
            self._forma("Transmisor", cilindro, [0.016, 0.016, 0.012],
                        [-0.013, 0, Z_SENSOR + 0.006], [0.80, 0.80, 0.80]),
            self._forma("Receptor", cilindro, [0.016, 0.016, 0.012],
                        [0.013, 0, Z_SENSOR + 0.006], [0.80, 0.80, 0.80]),
        ]

        minimo, maximo = SENSOR_MIN_CM / 100, SENSOR_MAX_CM / 100
        angulo = math.radians(SENSOR_ANGULO_GRADOS)
        sensor = sim.createProximitySensor(
            sim.proximitysensor_cone, 16,
            1,                                  # solo mide cuando se lo piden
            [32, 32, 4, 4, 0, 0, 0, 0],
            [minimo, maximo - minimo,           # comienzo y largo del haz
             0, 0, 0, 0, 0,
             0.008, 0,                          # radio al comienzo
             angulo, 0, 0, 0.01, 0, 0])
        sim.setObjectAlias(sensor, "SensorHCSR04")
        sim.setObjectPosition(sensor, [0, 0, Z_SENSOR], sim.handle_world)
        sim.setObjectOrientation(sensor, [math.pi, 0, 0], sim.handle_world)
        piezas.append(sensor)

        for h in piezas:
            sim.setObjectParent(h, torre, True)
        self._encuadrar([2.6, -2.6, 2.4], [0, 0, 1.35])
        sim.setObjectSel([])

    def _encuadrar(self, desde, hacia):
        """Apunta la cámara de la escena al tanque."""
        camara = self._buscar("/DefaultCamera")
        if camara == -1:
            return
        # Ejes de la cámara: z mira hacia el objetivo, y apunta hacia arriba.
        dx, dy, dz = (b - a for a, b in zip(desde, hacia))
        largo, plano = math.hypot(dx, dy, dz), math.hypot(dx, dy)
        z = (dx / largo, dy / largo, dz / largo)
        x = (-dy / plano, dx / plano, 0)
        y = (z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2],
             z[0] * x[1] - z[1] * x[0])
        self.sim.setObjectMatrix(
            camara, [v for i in range(3) for v in (x[i], y[i], z[i], desde[i])],
            self.sim.handle_world)

    @staticmethod
    def _z_agua(nivel_cm):
        """Centro del cilindro de agua para que su cara superior dé el nivel."""
        # Con 0 cm el agua queda 2 mm bajo el fondo, y el sensor ve el fondo.
        superficie = Z_FONDO + (nivel_cm / 100 if nivel_cm > 0 else -0.002)
        return superficie - ALTO_AGUA / 2

    def guardar(self, archivo):
        with self._candado:
            self.sim.saveScene(str(archivo))

    # -- Uso continuo --------------------------------------------------------

    def fijar_nivel(self, nivel_cm):
        """Mueve el agua. Repite el envío cada 1 s porque, al detener la
        simulación, CoppeliaSim devuelve cada objeto a su posición inicial."""
        with self._candado:
            ahora = time.monotonic()
            if nivel_cm == self._nivel_enviado and ahora - self._ultimo_envio < 1:
                return
            self.sim.setObjectPosition(
                self._agua, [0, 0, self._z_agua(nivel_cm)], self.sim.handle_world)
            self._nivel_enviado, self._ultimo_envio = nivel_cm, ahora

    def distancia_cm(self):
        """Distancia que ve el sensor virtual, o None si no detecta nada."""
        with self._candado:
            r = self.sim.checkProximitySensor(self._sensor, self.sim.handle_all)
        if isinstance(r, (tuple, list)):
            return r[1] * 100 if r[0] == 1 else None
        return None
