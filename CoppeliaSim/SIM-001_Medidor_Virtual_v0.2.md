# Medidor de nivel de agua — SIM-001 — Medidor virtual en CoppeliaSim — v0.2

## Control documental

| Campo | Valor |
|---|---|
| Documento | SIM-001 |
| Versión | v0.2 |
| Cambios | Puerto propio (23100); convivencia con otra simulación; medición por cálculo cuando falta la escena |
| Fecha | 26/12/2026 |
| Estado | Para revisión del usuario. Probado con CoppeliaSim Edu 4.11.0 en Linux; falta probarlo en la PC del usuario (Windows) |
| Qué reproduce | `src/main.cpp` versión 1 y las páginas de `data/` |
| Relacionados | DT-FW-001 (algoritmos) y EST-001 (hallazgos), en la carpeta `Documentacion` |

## 1. Qué es

Un tanque con un sensor de ultrasonido dentro de CoppeliaSim, y un programa en la PC que ocupa el lugar del ESP-01. La página web es **la misma del equipo**: se lee directamente de `data/`, sin copiarla ni modificarla.

![Arquitectura](Images/SIM-001_Arquitectura_v0.2.svg)

Así se resuelve la página embebida: el navegador le pide `/nivel` a la PC en lugar de pedírselo al ESP-01, y recibe una respuesta con el mismo formato.

## 2. Cómo se usa

1. Hacer doble clic en `iniciar.bat`. La primera vez instala una biblioteca, así que necesita Internet.
2. El programa abre un CoppeliaSim para el medidor, arma el tanque y lo guarda como `medidor_nivel.ttt`. También abre el panel en el navegador.

**No hace falta iniciar la simulación.** Las siguientes veces se abre la escena guardada.

Requiere Python 3.8 o posterior. Las direcciones son:

| Dirección | Qué muestra |
|---|---|
| `http://localhost:8080/` | La página del equipo |
| `http://localhost:8080/config` | La configuración del equipo |
| `http://localhost:8080/sim` | El panel de la simulación, con la página del equipo al lado |

### 2.1 Con otra simulación abierta

**CoppeliaSim Edu admite una sola ventana a la vez**; se comprobó en la 4.11.0, que indica usar la versión Pro para abrir varias. Si ya hay otra simulación en marcha:

- El medidor funciona igual, pero **sin la vista 3D**: calcula la distancia con la misma geometría. El panel lo avisa.
- La otra simulación no se toca. El medidor usa el puerto 23100, no el 23000 habitual.
- Para ver el tanque en 3D, hay que cerrar la otra simulación cuando termine y volver a ejecutar `iniciar.bat`.

Además, el programa solo arma el tanque en una escena nueva: sin guardar, detenida y sin más formas que el piso.

### 2.2 Opciones

Se agregan al final del comando, por ejemplo `iniciar.bat --sin-coppelia`.

| Opción | Efecto |
|---|---|
| `--sin-coppelia` | No abre CoppeliaSim; siempre calcula la distancia |
| `--coppelia "C:\ruta\coppeliaSim.exe"` | Indica dónde está CoppeliaSim. Por omisión, `C:\Program Files\CoppeliaRobotics\CoppeliaSimEdu` |
| `--puerto-coppelia 23200` | Cambia el puerto del CoppeliaSim del medidor |
| `--puerto 8081` | Usa otro puerto si el 8080 está ocupado |
| `--red` | Permite entrar desde un celular en la misma red, con la IP de la PC. Windows puede pedir permiso |
| `--no-abrir` | No abre el navegador |

## 3. La escena

![Escena con 75 cm de agua](Images/SIM-001_Escena_v0.1.png)

| Objeto | Medida | Origen |
|---|---|---|
| Distancia del sensor al fondo | 140 cm | `altura` por omisión del programa |
| Altura de agua con el tanque lleno | 100 cm | `altura` − `offset` = 140 − 40 |
| Radio del agua | 39,9 cm | Calculado para que 100 cm de agua sean 500 l. **No es una medida del tanque real** |
| Alcance del sensor | 2 a 400 cm | Hoja de datos del HC-SR04 |
| Ángulo del haz | 15° | Hoja de datos del HC-SR04 |

El agua es un cilindro que sube y baja. La parte que sobra queda escondida dentro de la torre.

**Las medidas de la escena no cambian con la página de configuración.** La página solo cambia lo que el equipo cree. Por eso se puede ver qué pasa si se configura mal: con el tanque a la mitad y `altura` en 200, el equipo informa 69 % en lugar de 50 %.

Para simular otro tanque hay que editar las constantes del comienzo de `escena.py`, borrar `medidor_nivel.ttt`, cerrar el CoppeliaSim del medidor y volver a ejecutar `iniciar.bat`.

## 4. Algoritmos

### 4.1 Movimiento del agua

Cada 0,1 s el programa actualiza la altura y mueve el cilindro:

```
nivel = nivel + caudal · tiempo transcurrido      (limitado entre 0 y 105 cm)
```

«Llenar» y «Vaciar» usan 2 cm/s. Se admite hasta 105 cm para comprobar que el equipo no informe más de 100 %.

### 4.2 Del sensor virtual al pulso ECHO

CoppeliaSim entrega una distancia, pero el HC-SR04 entrega **un tiempo**. El programa hace la conversión inversa a la del ESP-01:

```
velocidad = 331,3 + 0,606 · T              (m/s, T en °C)
pulso     = 2 · distancia / velocidad      (µs enteros)
```

1. Pide la distancia al sensor de proximidad. Si no hay escena, calcula `140 − altura de agua`.
2. Si el cable está desconectado, o no hay detección, no hay eco.
3. Suma el ruido: un valor al azar con distribución normal y el desvío elegido en el panel.
4. Si el resultado está fuera de 2 a 400 cm, no hay eco.
5. Calcula el pulso. Sin eco, o con 30 000 µs o más, vale 0, como `pulseIn()`.

Con esto, el error por temperatura descripto en DT-FW-001 §4.3 aparece solo, sin programarlo aparte.

### 4.3 Réplica del ESP-01

`esp01.py` sigue a `main.cpp` función por función:

| En `main.cpp` | En `esp01.py` |
|---|---|
| `measureDistanceCm()` | `measure_distance_cm()`: divide por 58; sin pulso devuelve `NAN` |
| `clamp()` y fórmula de `/nivel` | `clamp()` y `porcentaje()`, con números de 32 bits como el ESP-01 |
| `loadConfig()` y `setup()` | `setup()`: una línea con 7 campos separados por `;` |
| `saveConfig()` y `ESP.restart()` | `guardar_config()` y `reiniciar()` |

**Los defectos conocidos se conservan a propósito**, para poder verlos y comprobar después la corrección:

| Hallazgo | Cómo verlo |
|---|---|
| A-03 | «Desconectar sensor»: la página muestra 0 % y −1.0 cm |
| M-01 | Subir «Olas o ruido»: el valor salta en cada lectura |
| M-02 | Configurar `altura` y `offset` en 90: al pasar de 50 a 51 cm de agua, el resultado salta de 0 % a 100 % |
| M-03 | Escribir un `;` en el nombre de la red: se corren todos los campos |
| M-04 | Cambiar la temperatura y comparar las dos columnas del panel |

## 5. Diferencias con el equipo real

| Tema | En la simulación |
|---|---|
| WiFi, red propia y mDNS | No se simulan. Los nombres y claves se guardan, pero no tienen efecto |
| Claves | Son inventadas. **Nunca se lee `data/config.txt`**; se usa `config_virtual.txt` |
| Reinicio | El equipo no responde durante 3 s. El tiempo real depende de la WiFi |
| Campo faltante en `/config` (A-04) | Se corta la conexión y se reinicia, que es lo esperable en el equipo; no se comprobó en el ESP-01 |
| Ecos falsos, paredes y espuma | No se simulan. El sensor virtual devuelve el punto más cercano dentro del haz |
| Cambios futuros en `main.cpp` | **No pasan solos** a `esp01.py`; hay que repetirlos. Los de `data/` sí |

## 6. Pruebas

| Prueba | Resultado |
|---|---|
| Réplica del ESP-01: ejemplos de DT-FW-001 §5.2, falta de eco, temperatura, división por cero y configuración | 7 pruebas, todas correctas |
| Página del equipo y panel en Chromium, con `--sin-coppelia` | Correcto: con 75 cm de agua muestra 75 % y 65.0 cm; sin sensor, 0 % y −1.0 cm; guarda la configuración y reinicia |
| Escena y sensor en CoppeliaSim Edu 4.11.0 | Correcto: 0, 50, 75, 100 y 105 cm de agua dan 140, 90, 65, 40 y 35 cm |
| Iniciar y detener la simulación mientras mide | Correcto: el nivel elegido se conserva |
| Otra simulación en marcha en CoppeliaSim Edu | Correcto: el medidor mide por cálculo y avisa; la otra sigue en marcha, con los mismos objetos |
| Conectarse por error a una escena ajena, en marcha o detenida sin guardar | Correcto: la rechaza y no la modifica |
| Cerrar CoppeliaSim durante el uso y volver a ejecutar | Correcto: sigue por cálculo; después abre la escena guardada |
| `iniciar.bat` en Windows | **Pendiente** |
| Versiones de CoppeliaSim anteriores a la 4.11 | **Sin probar** |

Las pruebas de la réplica se repiten con `python -m unittest prueba_esp01`.

## 7. Archivos

| Archivo | Contenido |
|---|---|
| `iniciar.bat` | Arranque en Windows |
| `medidor_virtual.py` | Programa principal y servidor web |
| `escena.py` | Tanque, agua y sensor en CoppeliaSim |
| `esp01.py` | Réplica del programa del ESP-01 |
| `panel.html` | Panel de la simulación |
| `prueba_esp01.py` | Pruebas de la réplica |
| `requirements.txt` | Biblioteca necesaria |
| `medidor_nivel.ttt` | Escena; la crea el programa |
| `config_virtual.txt` | Configuración guardada desde la página; la crea el programa |

## 8. Fuentes

- [Manual de CoppeliaSim: ZeroMQ remote API](https://manual.coppeliarobotics.com/en/zmqRemoteApiOverview.htm).
- [Manual de CoppeliaSim: `sim.checkProximitySensor`](https://manual.coppeliarobotics.com/en/regularApi/simCheckProximitySensor.htm).
- [Biblioteca de Python para CoppeliaSim](https://pypi.org/project/coppeliasim-zmqremoteapi-client/).
- DT-FW-001 v0.1, para los algoritmos y los datos del HC-SR04.
