# Medidor de nivel de agua — SIM-001 — Medidor virtual en CoppeliaSim — v0.8

## Control documental

| Campo | Valor |
|---|---|
| Documento | SIM-001 |
| Versión | v0.8 (la v0.7 corresponde a la versión 2.4 del programa, y se conserva) |
| Cambios | Sigue a la versión 2.5 del programa: tipo de sensor e intervalos de 75 y 90 minutos |
| Fecha | 30/12/2026 |
| Estado | Para revisión del usuario. En la PC del usuario (Windows) la v0.3 llegó a armar y guardar la escena; falta su confirmación de que todo se ve bien |
| Qué reproduce | El programa versión 2.5 (`src/`) y las páginas de `data/` |
| Relacionados | DT-FW-001 v0.8 (algoritmos) y EST-001 (estado), en la carpeta `Documentacion` |

## 1. Qué es

Un tanque con un sensor de ultrasonido dentro de CoppeliaSim, y un programa en la PC que ocupa el lugar de **los dos ESP-01**: el del tanque secundario y el del principal. Las páginas web son **las mismas de los equipos**: se leen directamente de `data/`, sin copiarlas ni modificarlas.

![Arquitectura](Images/SIM-001_Arquitectura_v0.5.svg)

El secundario es el tanque de la escena. El principal no se ve en 3D: su distancia siempre se calcula, porque todavía no se conocen sus medidas.

Así se resuelve la página embebida: el navegador le pide `/nivel` a la PC en lugar de pedírselo al ESP-01, y recibe una respuesta con el mismo formato.

## 2. Cómo se usa

1. Hacer doble clic en `iniciar.bat`. La primera vez instala una biblioteca, así que necesita Internet.
2. El programa abre un CoppeliaSim para el medidor, arma el tanque y lo guarda como `medidor_nivel_v0.3.ttt`. También abre el panel en el navegador.

**No hace falta iniciar la simulación.** Las siguientes veces se abre la escena guardada.

Requiere Python 3.8 o posterior. Las direcciones son:

| Dirección | Qué muestra |
|---|---|
| `http://localhost:8080/sim` | El panel de la simulación, con la página de cada equipo al lado |
| `http://localhost:8080/` | La página del secundario, que muestra los dos tanques |
| `http://localhost:8081/` | La página del principal, que muestra solo el suyo |

En cada equipo, `/estadisticas` y `/config` llevan a sus otras páginas. La configuración pide el usuario `admin` y la clave inicial `cambiar-1234`.

![Panel con los dos tanques](Images/SIM-001_Panel_v0.5.png)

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
| `--puerto 8090` | Usa los puertos 8090 y 8091 si el 8080 o el 8081 están ocupados |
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

**El tanque principal** usa los mismos números que su configuración: sensor a 140 cm del fondo y 100 cm de agua con el 100 %. Son **supuestos**; del tanque real solo se sabe que tiene 2000 litros.

Para simular otro tanque en la escena hay que editar las constantes del comienzo de `escena.py`, borrar `medidor_nivel_v0.3.ttt`, cerrar el CoppeliaSim del medidor y volver a ejecutar `iniciar.bat`.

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
| `sensor` | 5 lecturas cada 60 ms (100 ms con el JSN-SR04T, y descarta menos de 25 cm), una ronda cada 2 s, mediana con 3 válidas como mínimo |
| `enlace` | El principal manda su medición cada 5 s; el secundario la controla y contesta con la hora |
| `red` | Busca, elige la de mejor señal, prueba la otra si falla, y espera 5, 10, 30, 60 y 300 s |
| `reloj` | Hora estimada al encender, y corrección de los registros al llegar la real |
| `historial` | Archivos de 1023 registros de 8 bytes; conserva los 8 últimos de cada tanque |
| `configuracion` y `web` | Las mismas validaciones, respuestas y pedido de clave |

Los dos equipos usan el mismo código, como en la realidad: solo cambia su configuración. Cada uno guarda la suya y su propio historial.

`/nivel`, `/historial.json` y `/historial` llevan la cabecera `Access-Control-Allow-Origin: *`, igual que el equipo. Sirve para **probar con el simulador una página propia** que lea el nivel, antes de usarla con el equipo real. `/estado`, la configuración y el panel no la llevan.

Si cambia la versión en `src/web.h`, el programa avisa al arrancar que la réplica quedó atrás.

### 4.4 Las dos redes WiFi

El panel fija la señal de cada red, en dBm, y permite apagarlas. Más cerca de 0 es mejor señal. Los nombres son inventados: `WiFi_Simulada` y `WiFi_Simulada_EXT`.

1. Con dos redes, el equipo las busca durante 2 s y las ordena por señal. Si empatan, va primero la primera.
2. Prueba la mejor. Si ya no está, prueba enseguida la otra.
3. Si no hay ninguna, espera 5, 10, 30, 60 o 300 s y vuelve a buscar.
4. Si la red en uso se corta por 5 s o más, vuelve a buscar. **Una red que mejora no hace cambiar al equipo**: compara solo cuando busca.

Con una sola red se conecta directo, sin buscar. Los 2 s de búsqueda y de conexión son valores elegidos; en el equipo dependen de la radio.

### 4.5 El enlace entre los dos equipos

En la realidad, el principal se conecta a la red propia del secundario y le manda mensajes UDP al puerto 4210. En la simulación **no se abre ese puerto**: el mismo texto pasa de un equipo al otro dentro del programa. Todo lo demás sigue los pasos de `enlace.cpp`:

1. El principal encuentra la red solo si el nombre configurado es el de la red propia del secundario, y si el panel no cortó el enlace.
2. Si la clave no es la misma en los dos equipos, el intento falla con «clave incorrecta».
3. Conectado, manda cada 5 s su medición, con el mismo formato que `/nivel` más el porcentaje con dos decimales (`porcentaje_exacto`).
4. El secundario ignora el mensaje si tiene 400 bytes o más, o si algún valor está fuera de los límites:

| Dato | Límites |
|---|---|
| Estado | `ok`, `sin_lectura` o `iniciando` |
| Nombre | 1 a 40 bytes |
| Capacidad | 0 a 1 000 000 litros |
| Distancia y porcentaje (el exacto, si viene), si el estado es `ok` | 0 a 400 cm y 0 a 100 % |

5. Si lo acepta, lo guarda en memoria y contesta con su hora, indicando si se la dio un servidor de Internet.
6. El principal usa esa hora **solo si está confirmada**. Ajusta su reloj si no tenía hora confirmada o si la diferencia supera 1 s, y la primera vez corrige los registros ya hechos.
7. Sin mensajes por 30 s, la página del secundario muestra «Sin conexión» y el principal informa «sin respuesta».

**El secundario también registra al principal**, para las estadísticas:

1. Usa su propio intervalo y el mismo formato de registro.
2. Registra solo si el último mensaje llegó hace menos de 30 s y el principal ya midió. Con el enlace cortado, esos registros faltan.
3. Si la hora real llega más tarde, corrige los dos historiales.
4. Guarda aparte el nombre y la capacidad del principal.

Por ese último paso, si el secundario se reinicia el segundo tanque sigue en la página, como «Sin conexión», hasta que llega el primer mensaje.

### 4.6 Historial simulado

![Estadísticas del principal con datos simulados](Images/SIM-001_Estadisticas_v0.6.png)

El botón «Ver estadísticas con datos simulados» muestra 35 días inventados **de cada tanque**; en la página del secundario se elige cuál. El título de la página dice **DATOS SIMULADOS**. No se guardan ni se mezclan con el historial del equipo.

1. Cada minuto sale agua: unos 180 litros por día, con más uso a la mañana y a la noche. Cada día varía entre 0,7 y 1,4 veces ese valor.
2. La bomba arranca por debajo del 40 % y para en el 95 %, con 15 litros por minuto.
3. A cada distancia se le suma un ruido de 0,3 cm y se la convierte con las funciones del equipo.
4. Hay un corte de luz de 7 horas y una falla del sensor de 5 horas, para ver cómo aparecen.

Los 180 litros y los datos de la bomba son **supuestos para la demostración**, no mediciones de la casa.

### 4.7 Qué se puede probar

| Acción en el panel | Qué debe pasar |
|---|---|
| «Desconectar sensor» | «Sin lectura» en unos 4 s |
| Ecos falsos en 20 % | El valor casi no se mueve, gracias a la mediana |
| Ecos falsos en 60 % o más | La mediana ya no alcanza y el valor salta |
| Apagar la primera red | En unos 10 s el equipo pasa a la segunda |
| Apagar las dos | Se ven los reintentos en la página de nivel. La página no se corta, porque se llega por la PC |
| «Cortar el enlace» | A los 30 s del último mensaje, el principal queda «Sin conexión» en la página del secundario, con el último nivel |
| Reiniciar el programa con el enlace andando | El principal figura «Sin conexión» unos segundos y después vuelve |
| «Restablecer el enlace» | Vuelve cuando el principal reintenta: cuanto más duró el corte, más tarda, hasta 5 minutos |
| «Desconectar su sensor» | «Sin lectura» en el tanque principal, en unos 10 s |
| Cambiar la clave de la red propia del secundario | El principal informa «clave incorrecta» hasta que se la cambie también a él |
| Cambiar la temperatura | Diferencia entre las dos columnas de la comparación |
| Guardar `offset` mayor que `altura` | La configuración lo rechaza y dice por qué |

## 5. Diferencias con el equipo real

| Tema | En la simulación |
|---|---|
| Tipo de sensor | Se elige en Configuración, y cambian la distancia mínima y el tiempo entre lecturas. **La escena dibuja siempre un HC-SR04**, con su ángulo de 15°: no muestra los rebotes en las paredes que puede tener el haz más ancho del JSN-SR04T |
| WiFi y red propia | Solo se simulan los estados. Las IP son inventadas y la señal se elige en el panel. **Una señal débil no corta la conexión**: solo se informa. La clave incorrecta se simula en el enlace, no en la WiFi de la casa |
| Enlace | No se pierden mensajes sueltos ni se simula el cambio de canal del secundario, que en la realidad puede cortar el enlace por unos segundos |
| Servidores de hora | Se usa la hora de la PC, como si respondiera siempre el primero |
| Claves | Son inventadas. **Nunca se lee `data/configuracion.json`**, que tiene la clave real, ni se la puede pedir desde el navegador |
| Reinicio | El equipo no responde durante 3 s; el tiempo real no se midió |
| Memoria libre | No se simula: vale 0 en `/estado` |
| Espuma y rebotes en las paredes | No se simulan, salvo como «ecos falsos» al azar |
| Cambios futuros en `src/` | **No pasan solos** a `esp01.py`; hay que repetirlos. Los de `data/` sí |

## 6. Pruebas

| Prueba | Resultado |
|---|---|
| Réplica completa (`prueba_esp01.py`) | 34 pruebas, todas correctas; 10 son del enlace |
| Elegir sensor e intervalo, y estadísticas con registros cada 90 minutos, en Chromium | Se guardan; los totales por hora y por día coinciden |
| Leer desde una página de otro origen, en Chromium | Se leen `/nivel` y los historiales de los dos equipos; el navegador bloquea `/estado`, `/config.json` y `/sim/estado` |
| Los dos historiales por HTTP (hecha en la v0.6) | El secundario entrega el suyo y el del principal; responde 404 si se pide un archivo que no existe |
| Estadísticas de los dos tanques en Chromium, con datos simulados (hecha en la v0.6) | El selector cambia de tanque. Calcula 177 litros por día en el secundario y 179 en el principal, en 30 días |
| Reiniciar el programa en Chromium (hecha en la v0.6) | El principal sigue en la página: «Sin datos desde que se encendió este equipo» |
| Una clave de prueba en `data/configuracion.json` (hecha en la v0.6) | No aparece en ninguna respuesta de los dos equipos ni en los archivos del simulador |
| CoppeliaSim Edu 4.11.0 con los dos equipos y 75 cm de agua en el secundario (hecha en la v0.5; la escena no cambió) | Correcto: 75 % y 65,0 cm; el principal aparece al lado |
| Corte del enlace, configuración del principal y pedido de clave, en Chromium (hecha en la v0.5) | «Sin conexión» con el último nivel; rechaza una red con su propio nombre; responde 401 sin clave |
| Funciones de `logica.h`: el código C++ real contra la réplica, con 80 000 casos al azar (hecha en la v0.3; en la v0.8 solo se agregó el mínimo de cada sensor) | Resultados idénticos |
| Elección entre las dos redes de la casa, en Chromium (hecha en la v0.4) | Se conecta a la de mejor señal, pasa a la otra y muestra los reintentos |
| Otra simulación abierta en CoppeliaSim Edu (hecha en la v0.2) | El medidor mide por cálculo y no toca la otra |
| `enlace.cpp` e `historial.cpp` compilados contra la réplica | **Sin hacer**: la réplica se escribió siguiendo el código |
| Esta versión en Windows | **Pendiente** |
| Versiones de CoppeliaSim anteriores a la 4.11 | **Sin probar** |

Las pruebas de la réplica se repiten con `python -m unittest prueba_esp01`.

## 7. Archivos

| Archivo | Contenido |
|---|---|
| `iniciar.bat` | Arranque en Windows |
| `medidor_virtual.py` | Programa principal y servidor web |
| `escena.py` | Tanque, agua y sensor en CoppeliaSim |
| `esp01.py` | Réplica del programa del ESP-01, y la WiFi simulada |
| `historial_simulado.py` | Datos inventados para las estadísticas |
| `panel.html` | Panel de la simulación |
| `prueba_esp01.py` | Pruebas de la réplica |
| `requirements.txt` | Biblioteca necesaria |
| `.gitignore` | Evita subir a GitHub la configuración y el historial virtuales |
| `medidor_nivel_v0.3.ttt` | Escena; la crea el programa |
| `configuracion_virtual.json` y `historial_virtual/` | Configuración y registros del secundario; los crea el programa |
| `configuracion_virtual_principal.json` y `historial_virtual_principal/` | Lo mismo, del principal |
| `configuracion_virtual_otro.json` y `historial_virtual_otro/` | Lo que el secundario guarda del principal; en el equipo son `/otro.json` y la carpeta `/o` |

`medidor_nivel.ttt`, si existe, es la escena de la versión anterior y ya no se usa.

## 8. Fuentes

- [Manual de CoppeliaSim: ZeroMQ remote API](https://manual.coppeliarobotics.com/en/zmqRemoteApiOverview.htm).
- [Manual de CoppeliaSim: `sim.checkProximitySensor`](https://manual.coppeliarobotics.com/en/regularApi/simCheckProximitySensor.htm).
- [Biblioteca de Python para CoppeliaSim](https://pypi.org/project/coppeliasim-zmqremoteapi-client/).
- DT-FW-001 v0.8, para los algoritmos y los datos del HC-SR04.
