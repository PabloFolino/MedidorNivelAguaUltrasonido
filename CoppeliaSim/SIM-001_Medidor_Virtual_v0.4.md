# Medidor de nivel de agua — SIM-001 — Medidor virtual en CoppeliaSim — v0.4

## Control documental

| Campo | Valor |
|---|---|
| Documento | SIM-001 |
| Versión | v0.4 (la v0.3 corresponde a la versión 2.0 del programa, y se conserva) |
| Cambios | Sigue a la versión 2.1 del programa: segunda red WiFi. Señal de cada red en el panel |
| Fecha | 28/12/2026 |
| Estado | Para revisión del usuario. En la PC del usuario (Windows) la v0.3 llegó a armar y guardar la escena; falta su confirmación de que todo se ve bien |
| Qué reproduce | El programa versión 2.1 (`src/`) y las páginas de `data/` |
| Relacionados | DT-FW-001 v0.3 (algoritmos) y EST-001 (estado), en la carpeta `Documentacion` |

## 1. Qué es

Un tanque con un sensor de ultrasonido dentro de CoppeliaSim, y un programa en la PC que ocupa el lugar del ESP-01. La página web es **la misma del equipo**: se lee directamente de `data/`, sin copiarla ni modificarla.

![Arquitectura](Images/SIM-001_Arquitectura_v0.3.svg)

Así se resuelve la página embebida: el navegador le pide `/nivel` a la PC en lugar de pedírselo al ESP-01, y recibe una respuesta con el mismo formato.

## 2. Cómo se usa

1. Hacer doble clic en `iniciar.bat`. La primera vez instala una biblioteca, así que necesita Internet.
2. El programa abre un CoppeliaSim para el medidor, arma el tanque y lo guarda como `medidor_nivel_v0.3.ttt`. También abre el panel en el navegador.

**No hace falta iniciar la simulación.** Las siguientes veces se abre la escena guardada.

Requiere Python 3.8 o posterior. Las direcciones son:

| Dirección | Qué muestra |
|---|---|
| `http://localhost:8080/` | La página del equipo |
| `http://localhost:8080/estadisticas` | Las estadísticas del equipo |
| `http://localhost:8080/config` | La configuración. Usuario `admin`, clave inicial `cambiar-1234` |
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

![Escena con 75 cm de agua](Images/SIM-001_Escena_v0.3.png)

| Objeto | Medida | Origen |
|---|---|---|
| Diámetro y alto del tanque | 72 cm y 124 cm | Medidas del secundario dadas por el usuario |
| Distancia del sensor al fondo | 140 cm | `configuraciones/secundario.json`. **Falta medirla** |
| Altura de agua con el 100 % | 100 cm | `altura` − `offset` = 140 − 40. **Falta medirla** |
| Boca que sostiene el sensor | 16 cm | Supuesto: diferencia entre 140 y 124 cm |
| Alcance y ángulo del sensor | 2 a 400 cm, 15° | Hoja de datos del HC-SR04 |

El agua es un cilindro que sube y baja. La parte que sobra queda escondida dentro de la torre.

**Las medidas de la escena no cambian con la página de configuración.** La página solo cambia lo que el equipo cree. Por eso se puede ver qué pasa si se configura mal: con el tanque a la mitad y `altura` en 200, el equipo informa 69 % en lugar de 50 %.

**Los litros ya muestran una diferencia.** Con 75 cm de agua, el tanque de la escena tiene 305 litros y el equipo informa 379. Pasa porque la configuración asigna 505 litros a 100 cm de agua, y un tanque de 72 cm de diámetro tiene 407 a esa altura. Es el punto «a verificar» de EST-001 §2: se resuelve midiendo las dos distancias en el tanque real.

Para simular otro tanque hay que editar las constantes del comienzo de `escena.py`, borrar `medidor_nivel_v0.3.ttt`, cerrar el CoppeliaSim del medidor y volver a ejecutar `iniciar.bat`.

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
4. Según el porcentaje de ecos falsos, reemplaza la lectura por una distancia al azar, más corta que la real.
5. Si el resultado está fuera de 2 a 400 cm, no hay eco.
6. Calcula el pulso. Sin eco, o con 30 000 µs o más, vale 0, como `pulseIn()`.

Con esto, el error por temperatura descripto en DT-FW-001 §4.4 aparece solo, sin programarlo aparte.

### 4.3 Réplica del ESP-01

`esp01.py` sigue a los módulos de `src/`. Un hilo hace el trabajo de `loop()`:

| Módulo | En la réplica |
|---|---|
| `logica.h` | Las mismas funciones, con números de 32 bits como el ESP-01 |
| `sensor` | 5 lecturas cada 60 ms, una ronda cada 2 s, mediana con 3 válidas como mínimo |
| `red` | Busca, elige la de mejor señal, prueba la otra si falla, y espera 5, 10, 30, 60 y 300 s |
| `reloj` | Hora estimada al encender, y corrección de los registros al llegar la real |
| `historial` | Archivos de 1024 registros de 8 bytes; conserva los 8 últimos |
| `configuracion` y `web` | Las mismas validaciones, respuestas y pedido de clave |

Si cambia la versión en `src/web.h`, el programa avisa al arrancar que la réplica quedó atrás.

### 4.4 Las dos redes WiFi

El panel fija la señal de cada red, en dBm, y permite apagarlas. Más cerca de 0 es mejor señal. Los nombres son inventados: `WiFi_Simulada` y `WiFi_Simulada_EXT`.

1. Con dos redes, el equipo las busca durante 2 s y las ordena por señal. Si empatan, va primero la primera.
2. Prueba la mejor. Si ya no está, prueba enseguida la otra.
3. Si no hay ninguna, espera 5, 10, 30, 60 o 300 s y vuelve a buscar.
4. Si la red en uso se corta por 5 s o más, vuelve a buscar. **Una red que mejora no hace cambiar al equipo**: compara solo cuando busca.

Con una sola red se conecta directo, sin buscar. Los 2 s de búsqueda y de conexión son valores elegidos; en el equipo dependen de la radio.

### 4.5 Historial simulado

El botón «Ver estadísticas con datos simulados» muestra 35 días inventados. El título de la página dice **DATOS SIMULADOS**. No se guardan ni se mezclan con el historial del equipo.

1. Cada minuto sale agua: unos 180 litros por día, con más uso a la mañana y a la noche. Cada día varía entre 0,7 y 1,4 veces ese valor.
2. La bomba arranca por debajo del 40 % y para en el 95 %, con 15 litros por minuto.
3. A cada distancia se le suma un ruido de 0,3 cm y se la convierte con las funciones del equipo.
4. Hay un corte de luz de 7 horas y una falla del sensor de 5 horas, para ver cómo aparecen.

Los 180 litros y los datos de la bomba son **supuestos para la demostración**, no mediciones de la casa.

### 4.6 Qué se puede probar

| Acción en el panel | Qué debe pasar |
|---|---|
| «Desconectar sensor» | «Sin lectura» en unos 4 s |
| Ecos falsos en 20 % | El valor casi no se mueve, gracias a la mediana |
| Ecos falsos en 60 % o más | La mediana ya no alcanza y el valor salta |
| Apagar la primera red | En unos 10 s el equipo pasa a la segunda |
| Apagar las dos | Se ven los reintentos en la página de nivel. La página no se corta, porque se llega por la PC |
| Cambiar la temperatura | Diferencia entre las dos columnas de la comparación |
| Guardar `offset` mayor que `altura` | La configuración lo rechaza y dice por qué |

## 5. Diferencias con el equipo real

| Tema | En la simulación |
|---|---|
| WiFi y red propia | Solo se simulan los estados. La IP es inventada y la señal se elige en el panel. No se simulan una clave incorrecta ni una red que rechaza la conexión |
| Servidores de hora | Se usa la hora de la PC, como si respondiera siempre el primero |
| Claves | Son inventadas. **Nunca se lee `data/configuracion.json`**, que tiene la clave real, ni se la puede pedir desde el navegador |
| Reinicio | El equipo no responde durante 3 s; el tiempo real no se midió |
| Memoria libre | No se simula: vale 0 en `/estado` |
| Espuma y rebotes en las paredes | No se simulan, salvo como «ecos falsos» al azar |
| Cambios futuros en `src/` | **No pasan solos** a `esp01.py`; hay que repetirlos. Los de `data/` sí |

## 6. Pruebas

| Prueba | Resultado |
|---|---|
| Funciones de `logica.h`: el código C++ real contra la réplica, con 80 000 casos al azar (hecha en la v0.3; ese archivo no cambió) | Resultados idénticos |
| Réplica completa (`prueba_esp01.py`) | 21 pruebas, todas correctas |
| CoppeliaSim Edu 4.11.0, con 75 cm de agua (hecha en la v0.3; la escena no cambió) | Correcto: 75 % y 65,0 cm |
| Página de nivel con dos redes, en Chromium | Se conecta a la de mejor señal, pasa a la otra y muestra los reintentos |
| Una clave de prueba en `data/configuracion.json` | No aparece en ninguna respuesta ni en los archivos del simulador |
| Las tres páginas y el panel en Chromium (hecha en la v0.3; en la v0.4, nivel y configuración) | Sin errores; guarda la configuración, reinicia y rechaza datos inválidos |
| Pedir `/config` sin clave | Responde 401 |
| Estadísticas con datos simulados (hecha en la v0.3) | La página calcula 173 litros por día en 30 días; el generador sacó 184 en 35 días |
| Otra simulación abierta en CoppeliaSim Edu (hecha en la v0.2) | El medidor mide por cálculo y no toca la otra |
| Esta versión en Windows | **Pendiente** |
| Versiones de CoppeliaSim anteriores a la 4.11 | **Sin probar** |

Las pruebas de la réplica se repiten con `python -m unittest prueba_esp01`.

## 7. Archivos

| Archivo | Contenido |
|---|---|
| `iniciar.bat` | Arranque en Windows |
| `medidor_virtual.py` | Programa principal y servidor web |
| `escena.py` | Tanque, agua y sensor en CoppeliaSim |
| `esp01.py` | Réplica del programa del ESP-01 |
| `historial_simulado.py` | Datos inventados para las estadísticas |
| `panel.html` | Panel de la simulación |
| `prueba_esp01.py` | Pruebas de la réplica |
| `requirements.txt` | Biblioteca necesaria |
| `.gitignore` | Evita subir a GitHub la configuración y el historial virtuales |
| `medidor_nivel_v0.3.ttt` | Escena; la crea el programa |
| `configuracion_virtual.json` | Configuración guardada desde la página; la crea el programa |
| `historial_virtual/` | Registros del equipo virtual; los crea el programa |

`medidor_nivel.ttt`, si existe, es la escena de la versión anterior y ya no se usa.

## 8. Fuentes

- [Manual de CoppeliaSim: ZeroMQ remote API](https://manual.coppeliarobotics.com/en/zmqRemoteApiOverview.htm).
- [Manual de CoppeliaSim: `sim.checkProximitySensor`](https://manual.coppeliarobotics.com/en/regularApi/simCheckProximitySensor.htm).
- [Biblioteca de Python para CoppeliaSim](https://pypi.org/project/coppeliasim-zmqremoteapi-client/).
- DT-FW-001 v0.3, para los algoritmos y los datos del HC-SR04.
