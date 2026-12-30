# Medidor de nivel de agua — DT-FW-001 — Firmware y algoritmos — v0.1

## Control documental

| Campo | Valor |
|---|---|
| Documento | DT-FW-001 |
| Versión | v0.1 (primera versión) |
| Fecha | 26/12/2026 |
| Estado | Describe el código tal como está; para revisión del usuario |
| Código documentado | `src/main.cpp` versión 1 (329 líneas), `data/index.html`, `data/config.html`, `platformio.ini` |
| Cómo se verificó | Lectura completa del código; comparación con el firmware compilado; cálculo de los ejemplos con la misma fórmula. No se probó en el equipo |
| Relacionados | [EST-001](EST-001_Estado_del_Proyecto_v0.1.md) (hallazgos), [DE-001](DE-001_Diagrama_Electrico_v0.1.md) (circuito) |

## 1. Qué hace

Un ESP-01 mide con un HC-SR04 la distancia entre la tapa del tanque y el agua, la convierte en porcentaje de llenado y la publica en una página web. Se puede entrar de dos formas:

- **Por la red propia del equipo** (punto de acceso): `http://192.168.6.1`, según la configuración actual.
- **Por la WiFi de la casa**: con la IP que asigne el router o con `http://tanque-segundario.local`.

No usa Internet ni guarda historial.

## 2. Plataforma

| Elemento | Valor |
|---|---|
| Placa | ESP-01 de 1 MB (`esp01_1m`) |
| Entorno | PlatformIO, `espressif8266`, Arduino |
| Memoria de archivos | LittleFS, 256 KB (`littlefs.bin` de 262 144 bytes) |
| ESP Async WebServer | 3.0.6 (mathieucarbou), instalada en la PC del usuario |
| ESPAsyncTCP | 2.0.0 (esp32async); también está instalada ESPAsyncTCP-esphome 2.0.0 |
| Puerto serie | 115200 baudios, solo para mensajes de diagnóstico |

## 3. Constantes y variables

| Nombre | Valor | Para qué sirve |
|---|---|---|
| `TRIG_PIN` | 0 | Salida que dispara el sensor |
| `ECHO_PIN` | 3 | Entrada que recibe el eco. **El comentario inicial dice GPIO2; el valor usado es 3** |
| `MEASURE_TIMEOUT_US` | 30000 | Espera máxima de una medición, en µs |
| `REINTENTOS` | 50 | Controla la espera de conexión (46 vueltas reales, ver §7.2) |
| `LOOP_PRINCIPAL` | 5000000 | Vueltas de `loop()` entre controles de red |
| `tankHeight` | 140,0 cm | Distancia del sensor al fondo (`altura` en la página) |
| `offset` | 40,0 cm | Distancia del sensor al nivel máximo del agua |
| `LABEL_DEBUG` | `true` | Habilita los mensajes por el puerto serie. Incluyen las claves de WiFi |

## 4. Algoritmo 1: medición de distancia

Función `measureDistanceCm()`, `main.cpp:92-101`.

![Diagrama de tiempos](Images/DT-FW-001_Tiempos_HC-SR04_v0.1.svg)

### 4.1 Pasos

1. Pone TRIG en bajo 2 µs, para partir de un estado conocido.
2. Pone TRIG en alto 10 µs. Es el pulso mínimo que pide el sensor.
3. El sensor emite 8 pulsos de 40 kHz y sube ECHO.
4. ECHO baja cuando vuelve el eco. `pulseIn()` mide cuántos microsegundos estuvo en alto.
5. Si `pulseIn()` devuelve 0, la función devuelve `NAN` («sin lectura»). Si no, devuelve `duration / 58`.

### 4.2 De dónde sale el 58

El sonido recorre el camino dos veces, ida y vuelta:

```
distancia = velocidad · tiempo / 2

Para 1 cm de distancia (2 cm de recorrido), con v = 344,8 m/s = 0,03448 cm/µs:
tiempo = 2 cm / 0,03448 cm/µs = 58 µs
```

Por eso cada 58 µs equivalen a 1 cm. El valor 344,8 m/s corresponde a aire a unos 22 °C, con la aproximación `v = 331,3 + 0,606 · T`.

### 4.3 Error por temperatura

El código no mide la temperatura. Este es el error que resulta de usar siempre 58:

| Temperatura | µs por cm reales | Error a 40 cm | Error a 90 cm | Error a 140 cm |
|---|---|---|---|---|
| 0 °C | 60,37 | +1,6 cm | +3,7 cm | +5,7 cm |
| 10 °C | 59,28 | +0,9 cm | +2,0 cm | +3,1 cm |
| 20 °C | 58,24 | +0,2 cm | +0,4 cm | +0,6 cm |
| 30 °C | 57,23 | −0,5 cm | −1,2 cm | −1,9 cm |
| 40 °C | 56,25 | −1,2 cm | −2,7 cm | −4,2 cm |

Con altura 140 y offset 40, el recorrido útil es de 100 cm: **1 cm de error equivale a 1 punto de porcentaje**.

### 4.4 Alcance y límites

| Límite | Valor | Origen |
|---|---|---|
| Distancia mínima | 2 cm | Hoja de datos del HC-SR04 |
| Distancia máxima del sensor | 400 cm | Hoja de datos del HC-SR04 |
| Distancia máxima por software | Algo menos de 517 cm | 30000 / 58; los 30 ms incluyen también la espera hasta que sube ECHO |
| Tiempo máximo bloqueado | Unos 30 ms por consulta | `MEASURE_TIMEOUT_US` |

El límite por software no recorta el alcance del sensor. Si falta el eco o el sensor está desconectado, la función devuelve `NAN` a los 30 ms.

**No hay filtro:** cada consulta usa una única medición.

## 5. Algoritmo 2: porcentaje de llenado

Ruta `/nivel`, `main.cpp:239-250`, y función `clamp()`, `main.cpp:103-107`.

![Geometría del tanque](Images/DT-FW-001_Geometria_Tanque_v0.1.svg)

### 5.1 Fórmula

```
porcentaje = (altura − d) / (altura − offset) · 100
porcentaje = clamp(porcentaje, 0, 100)
```

- `altura − d` es la altura de agua que hay ahora.
- `altura − offset` es la altura de agua con el tanque lleno.
- `clamp` limita el resultado: nunca informa menos de 0 ni más de 100.

La fórmula mide **altura de agua**. Equivale al volumen solo si el tanque tiene la misma sección de abajo a arriba; en uno cónico es una aproximación.

### 5.2 Ejemplos con altura 140 y offset 40

| Distancia medida | Cuenta | Resultado |
|---|---|---|
| 30 cm | 110 % → limitado | 100 % |
| 40 cm | 100 / 100 | 100 % |
| 65 cm | 75 / 100 | 75 % |
| 90 cm | 50 / 100 | 50 % |
| 140 cm | 0 / 100 | 0 % |
| 150 cm | −10 % → limitado | 0 % |
| Sin eco | No se calcula | **0 %, con distancia −1** |

### 5.3 Casos que la fórmula no protege

| Caso | Resultado |
|---|---|
| `altura` = `offset` = 100 y d = 100 | 0 / 0: el JSON lleva `nan`, no es válido y la página muestra «Error» |
| `altura` = `offset` = 100 y d = 90 | División por cero, limitada a 100 % |
| `altura` 100 menor que `offset` 120 y d = 110 | 50 %, un valor sin sentido: el porcentaje **sube** cuando baja el agua |

### 5.4 Recorrido completo de una consulta

![Consulta de nivel](Images/DT-FW-001_Flujo_Nivel_v0.1.svg)

La medición se hace dentro de la respuesta web, así que **el sensor solo mide cuando alguien consulta**. Con varios navegadores abiertos, cada uno dispara sus propias mediciones cada 2 s.

## 6. Algoritmo 3: configuración

### 6.1 Formato de `/config.txt`

Una sola línea con 7 campos separados por `;`:

```
ssid;pass;altura;offset;ap_ssid;ap_pass;ap_ip
```

### 6.2 Lectura (`main.cpp:163-178`)

1. `loadConfig()` lee el archivo. Si no existe, devuelve una línea fija escrita en el código.
2. Busca la posición de los seis primeros `;`.
3. Si encontró los seis (`sep6 > 0`), corta la línea en 7 partes y convierte `altura` y `offset` a número.
4. Si no, conserva los valores iniciales de las variables, sin red WiFi configurada.

### 6.3 Escritura (`main.cpp:252-265`)

1. La página envía los 7 campos con `POST /config`.
2. El firmware los une con `;` y reescribe el archivo completo.
3. Responde «Guardado. Reiniciando...», espera 1 s y reinicia. Los cambios valen desde ese arranque.

El texto de la respuesta podría no llegar al navegador, porque la espera ocurre dentro de la atención del pedido. Falta comprobarlo en el equipo.

**Límite del formato:** un `;` dentro de un nombre o una clave corre todos los campos siguientes.

## 7. Algoritmo 4: arranque y red

### 7.1 Arranque

![Arranque](Images/DT-FW-001_Flujo_Setup_v0.1.svg)

El ESP-01 trabaja como **cliente y punto de acceso a la vez** (`WIFI_AP_STA`). Si la WiFi de la casa falla, la red propia se crea igual, y así se puede corregir la configuración.

### 7.2 Espera de conexión (`connectionWiFi()`, `main.cpp:109-127`)

El contador empieza en 50, baja de a uno cada 200 ms y corta cuando es menor que 5. Son 46 vueltas: **9,2 s como máximo**, no los 10 s que sugiere la constante.

### 7.3 Ciclo principal

![Ciclo principal](Images/DT-FW-001_Flujo_Loop_v0.1.svg)

En cada vuelta atiende mDNS. Cada 5 000 000 de vueltas vuelve a iniciar mDNS y, si se perdió la WiFi, intenta reconectar. Ese intervalo no es un tiempo fijo:

| Si una vuelta tarda | El control ocurre cada |
|---|---|
| 10 µs | 50 s |
| 50 µs | 4 min 10 s |

Los tiempos por vuelta son ejemplos; el real no se midió.

## 8. Rutas web y carga del programa

### 8.1 Rutas

| Método y ruta | Qué devuelve |
|---|---|
| `GET /` y `GET /index` | Página de nivel (`index.html`) |
| `GET /nivel` | JSON con la medición del momento |
| `GET /config` | Página de configuración (`config.html`) |
| `GET /config.json` | JSON con los 7 parámetros, **incluidas las claves** |
| `POST /config` | Guarda los 7 parámetros y reinicia |
| Cualquier otra | Error 404 |

```json
{"distancia_cm":65.00,"porcentaje":75}
```

La página de nivel consulta `/nivel` cada 2 s y mueve la altura del agua dibujada según `porcentaje`.

### 8.2 Carga en el ESP-01

1. Desconectar ECHO de RX: el sensor y el programador usan el mismo pin.
2. Unir GPIO0 a GND (jumper de programación) y reiniciar.
3. Cargar el programa: `pio run -t upload`.
4. Reiniciar otra vez en modo programación y cargar los archivos web: `pio run -t uploadfs`.
5. Quitar el jumper, reconectar ECHO y reiniciar.

`uploadfs` reemplaza toda la memoria de archivos: **la configuración guardada en el equipo vuelve a la de `data/config.txt`**. Para actualizar solo el programa alcanza con los pasos 1, 2, 3 y 5.

## 9. Qué hay que simular en CoppeliaSim

La página usa solo direcciones relativas (`/nivel`, `/config.json`, `/config`). Entonces puede funcionar **sin cambios** si un pequeño servidor en la PC entrega los mismos archivos de `data/` y responde las mismas rutas. Ese servidor reemplaza al ESP-01 y pide la distancia al sensor virtual de la escena.

| Elemento real | Equivalente en la simulación |
|---|---|
| HC-SR04 | Sensor de proximidad de la escena, de 2 a 400 cm |
| Agua | Un cuerpo cuya altura se pueda cambiar |
| `measureDistanceCm()` | Distancia leída, redondeada a pasos de 1/58 cm; sin detección → `NAN` |
| Fórmula y `clamp()` | Los mismos de la §5 |
| `/config.txt` | Un archivo con el mismo formato, sin claves reales |
| Reinicio | Volver a leer la configuración |

## 10. Fuentes

- [Manual del HC-SR04](https://web.eece.maine.edu/%7Ezhu/book/lab/HC-SR04%20User%20Manual.pdf): alimentación, alcance, pulso de 10 µs y división por 58.
- Código de `pulseIn()` del [núcleo Arduino para ESP8266 3.1.2](https://github.com/esp8266/Arduino/blob/3.1.2/cores/esp8266/core_esp8266_wiring_pulse.cpp): el límite de tiempo cubre la espera y el pulso.
