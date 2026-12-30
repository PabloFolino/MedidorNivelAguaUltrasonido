# Medidor de nivel de agua — DT-FW-001 — Firmware y algoritmos — v0.7

## Control documental

| Campo | Valor |
|---|---|
| Documento | DT-FW-001 |
| Versión | v0.7 (reemplaza a v0.6, que describe la versión 2.3 del programa y se conserva) |
| Fecha | 28/12/2026 |
| Cambios | Versión 2.4: otras páginas web pueden leer el nivel y el historial (§11.1). Ejemplos de consulta en `ejemplos/` |
| Estado | Para revisión del usuario |
| Código documentado | Versión 2.4: `src/`, `data/`, `configuraciones/`, `ejemplos/`, `platformio.ini` |
| Cómo se verificó | Compilado para el ESP-01; probado en la PC con sensor, WiFi, hora y memoria simulados (§14). **No se probó en un equipo real** |
| Relacionados | [EST-001](EST-001_Estado_del_Proyecto_v0.10.md), [DE-001](DE-001_Diagrama_Electrico_v0.6.md) |

## 1. Qué hace

Un ESP-01 mide con un HC-SR04 la distancia al agua, la convierte en porcentaje y litros, y la publica en una página web. Además registra el nivel cada hora (o el tiempo que se configure) y muestra estadísticas de llenado y vaciado.

**El mismo programa sirve para los dos tanques.** Lo único que cambia es el archivo de configuración.

| Cómo entrar | Secundario | Principal |
|---|---|---|
| Por la red propia del equipo | `http://192.168.6.1` | `http://192.168.5.1` |
| Por la WiFi de la casa | `http://tanque-secundario.local` | Su nivel y sus estadísticas aparecen en la página del secundario (§10) |

## 2. Organización del código

![Módulos del programa](Images/DT-FW-001_Modulos_v0.6.svg)

Las flechas muestran hacia dónde van los datos. El detalle de cada archivo, con todas sus funciones, está en el §12.

| Archivo de `src/` | Qué hace |
|---|---|
| `main.cpp` | Arranque y ciclo principal |
| `logica.h` | Cálculos puros: mediana, porcentaje, esperas, validaciones. Se prueban en la PC |
| `configuracion` | Parámetros: valores por omisión, lectura, validación y guardado |
| `sensor` | Rondas de medición |
| `red` | Red propia, elección entre dos WiFi y reintentos |
| `enlace` | Nivel y hora entre los dos medidores |
| `reloj` | Hora por servidores o por el otro medidor, con respaldo interno |
| `historial` | Registro periódico de este equipo y del enlazado |
| `web` | Páginas y respuestas |
| `archivos` | Escritura segura en la memoria flash |

**Versiones fijadas** en `platformio.ini`: plataforma espressif8266 4.2.1, ESP Async WebServer 3.0.6, ESPAsyncTCP-esphome 2.0.0 y ArduinoJson 7.4.2.

## 3. Arranque y ciclo principal

![Arranque](Images/DT-FW-001_Flujo_Setup_v0.2.svg)

**`setup()` corre una sola vez, al encender**, en este orden:

| Orden | Qué hace | Por qué en ese lugar |
|---|---|---|
| 1 | Abre el puerto serie a 115200 baudios | Para poder ver los mensajes de diagnóstico |
| 2 | Prepara los pines del sensor | Después del puerto serie, porque ECHO usa el pin RX |
| 3 | Monta la memoria de archivos, sin formatearla | Ante una falla avisa, y no borra el historial |
| 4 | Lee la configuración, el historial y los datos del otro medidor | Los necesitan los pasos que siguen |
| 5 | Pone el reloj en la hora del último registro | Da una hora aproximada hasta que responda un servidor |
| 6 | Crea la red propia y empieza a buscar la WiFi | Se hace siempre, aunque falle la memoria |
| 7 | Publica las páginas web | Al final, con todo lo demás listo |

**`loop()` se repite sin parar.** En cada vuelta llama a los módulos de red, reloj, sensor, enlace, historial y web, en ese orden, y hace una pausa de 1 ms. Cada uno mira `millis()` y decide si le toca hacer algo. Ninguno se queda esperando: lo más largo es una lectura del sensor, de unos 30 ms como máximo.

## 4. Algoritmo 1: medición con mediana

![Una ronda](Images/DT-FW-001_Flujo_Medicion_v0.2.svg)

### 4.1 Una lectura

![Tiempos](Images/DT-FW-001_Tiempos_HC-SR04_v0.2.svg)

El sensor recibe un pulso de 10 µs en TRIG y devuelve en ECHO un pulso cuya duración es el tiempo de ida y vuelta del sonido.

```
distancia = velocidad · tiempo / 2
Con v = 344,8 m/s (aire a unos 22 °C), cada cm son 58 µs:
distancia (cm) = duración (µs) / 58
```

Se descarta la lectura si no hay eco en 30 ms o si da menos de 2 cm o más de 400 cm, que es el alcance del sensor.

### 4.2 La ronda

Cada 2 s se hacen **5 lecturas separadas por 60 ms**, para que se apague el eco anterior. El resultado es la **mediana de las válidas**: se ordenan y se toma la del medio. Si la cantidad es par, se promedian las dos centrales.

| Lecturas (cm) | Promedio | Mediana |
|---|---|---|
| 65 · 300 · 64 · 66 · 65,5 | 112,1 | **65,5** |

Un eco falso arruina el promedio, pero no mueve la mediana. Con 5 lecturas tolera hasta 2 valores equivocados.

### 4.3 Sin lectura

Si hay menos de 3 lecturas válidas, el estado pasa a `sin_lectura`. No se informa distancia, porcentaje ni litros, y la página muestra «Sin lectura». Así una falla del sensor no se confunde con un tanque vacío.

### 4.4 Error por temperatura (aceptado)

El equipo no puede medir la temperatura ambiente. Este es el error por usar siempre 58:

| Temperatura | Error a 40 cm | Error a 90 cm | Error a 140 cm |
|---|---|---|---|
| 0 °C | +1,6 cm | +3,7 cm | +5,7 cm |
| 10 °C | +0,9 cm | +2,0 cm | +3,1 cm |
| 20 °C | +0,2 cm | +0,4 cm | +0,6 cm |
| 30 °C | −0,5 cm | −1,2 cm | −1,9 cm |
| 40 °C | −1,2 cm | −2,7 cm | −4,2 cm |

En las estadísticas, la diferencia entre el día y la noche puede aparecer como un pequeño movimiento de agua que no existió.

## 5. Algoritmo 2: porcentaje y litros

![Geometría](Images/DT-FW-001_Geometria_Tanque_v0.2.svg)

```
porcentaje = (altura − distancia) / (altura − offset) · 100, limitado entre 0 y 100
litros     = porcentaje · litros_al_100 / 100
```

- `altura`: del sensor al fondo. `offset`: del sensor al nivel máximo.
- Se exige `altura ≥ offset + 1 cm`, con ambas entre 2 y 400 cm. Así nunca se divide por cero ni sale invertido.
- Los litros son exactos solo si el tanque tiene la misma sección en toda su altura, como el secundario.

| Distancia (altura 140, offset 40) | Porcentaje | Litros (505 al 100 %) |
|---|---|---|
| 40 cm | 100 % | 505 |
| 65 cm | 75 % | 379 |
| 90 cm | 50 % | 253 |
| 140 cm | 0 % | 0 |

## 6. Algoritmo 3: configuración

Se guarda en `/configuracion.json`, dentro del equipo:

| Campo | Significado | Límites |
|---|---|---|
| `nombre` | Nombre que muestran todas las páginas | 1 a 40 caracteres |
| `litros` | Litros con el nivel al 100 % | Mayor que 0 |
| `altura`, `offset` | Distancias en cm (§5) | 2 a 400 |
| `host` | Dirección `.local` | 24 letras, números o guiones |
| `ssid` | WiFi de la casa. Vacío: solo red propia | Hasta 32 caracteres |
| `ssid2` | Segunda red, por ejemplo un extensor. Vacío: no hay | Hasta 32, distinta de `ssid` |
| `pass` | Clave de la WiFi, **la misma para las dos redes** | 8 a 63 |
| `enlace` | `true`: `ssid` es la red propia de otro medidor (§10) | Sin segunda red |
| `ap_ssid`, `ap_pass`, `ap_ip` | Red propia del equipo | Clave de 8 a 63 |
| `intervalo_min` | Minutos entre registros | 10 a 1440 |
| `servidores_hora` | Lista ordenada | 1 a 6 |

**Lectura.** Si el archivo no existe, está dañado o tiene un valor fuera de límites, se usan los valores por omisión y la página de nivel muestra el motivo.

**Guardado.**

1. Se comprueba que estén los 14 campos y que cada uno sea válido. Si no, responde **400** con el motivo y no cambia nada.
2. Una clave vacía significa «dejar la guardada». Si cambia la primera red WiFi, la clave es obligatoria.
3. Se escribe en un archivo temporal y después se lo renombra. Si se corta la luz en el medio, queda la configuración anterior.
4. A los 1,5 s el equipo se reinicia, con tiempo para que la respuesta llegue al navegador.

**Protección.** La página de configuración pide el usuario `admin` y la clave de la red propia. La conexión es HTTP sin cifrar: protege del uso por terceros en la red, no de alguien que capture el tráfico.

## 7. Algoritmo 4: conexión a la WiFi

![Estados de la WiFi](Images/DT-FW-001_Estados_WiFi_v0.3.svg)

El equipo cumple dos funciones a la vez: **crea su red propia**, siempre, y **se conecta a la WiFi de la casa**. Puede tener configuradas dos redes, por ejemplo la del router y la de un extensor:

1. Busca las redes disponibles, lo que tarda unos segundos, y ordena las dos configuradas por señal.
2. Intenta con la de mejor señal, hasta 20 s. Termina antes si la red no aparece o la clave es incorrecta.
3. Si falla, prueba enseguida con la otra.
4. Si no se conecta a ninguna, espera **5, 10, 30, 60 y luego 300 s** entre intentos, sin límite de cantidad.
5. Al conectarse, la cuenta vuelve a cero.
6. Si se corta por más de 5 s, vuelve a buscar y elige de nuevo.

Si hay varios equipos con el mismo nombre de red, usa el de mejor señal. Si la búsqueda falla, prueba las dos redes en el orden configurado. Con una sola red configurada, se conecta directamente, sin buscar.

**No cambia de red mientras la conexión funciona**, aunque la otra tenga mejor señal: cambia cuando se corta o al reiniciar.

**Canal compartido.** El ESP8266 tiene una sola radio, así que la red propia pasa al canal de la WiFi de la casa. Al conectarse, quien esté en la red propia puede perder la conexión unos segundos.

**Excepción:** si alguien está conectado a la red propia, espera siempre 300 s. El otro medidor, cuando está enlazado, no cuenta. Buscar la WiFi puede cortarle la conexión a esa persona mientras configura.

La página de nivel muestra el motivo de la última falla y cuánto falta para el próximo intento.

## 8. Algoritmo 5: hora

![Reloj](Images/DT-FW-001_Flujo_Reloj_v0.2.svg)

Lista inicial: `ar.pool.ntp.org`, `time.google.com`, `time.cloudflare.com` y `pool.ntp.org`. Se puede cambiar en la página de configuración.

| Origen de la hora | Cuándo |
|---|---|
| `servidor` | Un servidor, o el otro medidor, dio la hora hace menos de 3 horas |
| `interno_ajustado` | Respondió antes; ahora la mantiene el reloj interno |
| `interno_estimado` | No respondió ninguno desde que se encendió |

**La hora del servidor siempre manda.** Mientras hay conexión, la consulta se repite cada hora para corregir la desviación del reloj interno.

**Encendido sin red.** El ESP-01 no tiene un reloj con pila. Al encender sin red, parte de la hora del último registro guardado, así que atrasa el tiempo que estuvo apagado. Cuando un servidor responde, se calcula la diferencia y **se corrigen los registros hechos desde ese encendido**. Los de encendidos anteriores que nunca tuvieron red quedan marcados como estimados.

## 9. Algoritmo 6: historial y estadísticas

### 9.1 Registro

Se guarda uno al encender (cuando llega la hora, o a los 90 s) y después uno en cada múltiplo del intervalo: con 60 minutos, a cada hora en punto. Cada registro ocupa 8 bytes:

| Bytes | Contenido |
|---|---|
| 0 a 3 | Hora UTC, en segundos desde 1970 |
| 4 y 5 | Distancia en mm (65535: sin lectura) |
| 6 y 7 | Bits 0 a 13: centésimas de porcentaje (16383: sin lectura). Bit 14: hora de servidor. Bit 15: primer registro tras encender |

Se guardan en archivos de 1023 registros. Se conservan 8 por tanque: al empezar uno nuevo se borra el más viejo.

| Carpeta | Contenido |
|---|---|
| `/h` | Registros de este equipo |
| `/o` | Registros del medidor enlazado, solo en el secundario |

| Intervalo | Período que conserva, como mínimo |
|---|---|
| 60 min | 298 días |
| 30 min | 149 días |
| 10 min | 49 días |

**Espacio y desgaste.** La memoria de archivos tiene 256 KB, en 64 bloques de 4 KB. Con las páginas y los dos historiales completos se usan **48 bloques como máximo**. Con archivos de 1024 registros, cada uno ocupa un bloque más y los dos historiales no entran: por eso son de 1023.

Cada registro borra alrededor de un bloque, y LittleFS reparte ese trabajo entre los libres. Una estimación con 10 000 borrados por bloque, para el secundario, que guarda los dos tanques:

| Intervalo | Duración estimada de la memoria |
|---|---|
| 60 min | Unos 9 años |
| 30 min | Unos 4 años y medio |
| 10 min | Un año y medio |

**Conviene usar 60 minutos** y bajar el intervalo solo por un tiempo, para un estudio puntual.

### 9.2 Cálculo de lo que entra y sale

Lo hace el navegador, para no cargar al ESP-01:

1. Toma como referencia el nivel del primer registro.
2. Compara cada registro con la referencia. Si cambió **menos de 1,5 %**, lo ignora: puede ser una ola o el error del sensor.
3. Si cambió 1,5 % o más, suma los litros a «entra» o «sale», según el signo, y ese nivel pasa a ser la nueva referencia.
4. Agrupa por día y por hora del día. Si hay más de 24 horas sin datos, empieza de nuevo con otra referencia.

En el secundario, la página permite **elegir el tanque**. Muestra el nivel en el tiempo, los litros por día y el promedio según la hora. También permite descargar todo en CSV, que abre Excel.

**Límite del método:** si entre dos registros entra y sale agua, solo se ve la diferencia. Si la bomba arranca mientras se usa agua, conviene un intervalo de 10 o 15 minutos.

## 10. Algoritmo 7: enlace entre los dos medidores

![Enlace](Images/DT-FW-001_Enlace_v0.5.svg)

El tanque principal queda lejos de la WiFi de la casa. Por eso se conecta a la red propia del secundario, y **la página del secundario muestra los dos tanques**.

1. El principal manda su medición cada 5 s, en un mensaje UDP al puerto 4210 del secundario.
2. El secundario comprueba que el mensaje venga de su red propia y que los valores estén dentro de los límites. Si algo no cumple, lo ignora.
3. Le contesta con la hora. El principal la usa **solo si al secundario se la dio un servidor de Internet**.
4. Si pasan 30 s sin mensajes, la página muestra «Sin conexión», hace cuánto y el último nivel.
5. El secundario registra el nivel del principal junto con el propio, con su mismo intervalo, y lo usa para las estadísticas.

**El principal no tiene Internet.** Solo intercambia estos mensajes con el secundario, que no le comparte su conexión.

**Si el enlace se corta**, en el secundario faltan los registros de ese período: el gráfico queda cortado y los litros se calculan entre el último registro anterior y el primero posterior. Con más de 24 horas de corte, ese cambio no se cuenta. El principal guarda además su historial completo, que se puede ver desde su propia red.

| Qué se quiere ver del principal | Dónde |
|---|---|
| Nivel, litros, estadísticas y si el sensor responde | Página del secundario, desde la WiFi de la casa |
| Configuración e historial completo | Conectándose a la red `TanquePrincipal`, en `http://192.168.5.1` |

**Condiciones:**

- La clave de `TanqueSecundario` debe ser la misma en los dos equipos. Si se cambia en el secundario, hay que ponerla también en el principal.
- Las redes propias deben tener IP distintas: `192.168.6.1` y `192.168.5.1`. La red de la casa tampoco puede usar esos rangos.
- El principal tiene que recibir bien la señal de `TanqueSecundario`. Como guía, conviene que sea mejor que −75 dBm; el valor aparece al pie de su página.
- Cuando el secundario se conecta a la WiFi de la casa puede cambiar de canal. El principal pierde el enlace y se reconecta solo.
- El secundario acepta un solo medidor enlazado.
- El secundario recuerda el nombre y la capacidad del principal, aunque se reinicie. Para quitarlo hay que volver a cargar las páginas (`uploadfs`), que también borra el historial.

## 11. Rutas web y carga del programa

### 11.1 Rutas

| Ruta | Qué devuelve | Pide clave |
|---|---|---|
| `GET /` o `/index` | Página de nivel | No |
| `GET /nivel` | Medición actual, en JSON | No |
| `GET /estado` | WiFi, hora, memoria y avisos, en JSON | No |
| `GET /estadisticas` | Página de estadísticas | No |
| `GET /historial.json` | Números del primer y último archivo del historial, de los dos tanques | No |
| `GET /historial?archivo=N` | Un archivo del historial, en binario. Con `&tanque=otro`, el del enlazado | No |
| `GET /config` | Página de configuración | **Sí** |
| `GET /config.json` | Configuración sin claves | **Sí** |
| `POST /config` | Valida, guarda y reinicia | **Sí** |

```json
{"estado":"ok","distancia_cm":65,"porcentaje":75,"litros":379,
 "lecturas_validas":5,"nombre":"Tanque secundario","capacidad_litros":505}
```

En el secundario, si hay un medidor enlazado, se agrega `otro` con esos mismos campos más `vigente` y `hace_s` (segundos desde el último mensaje).

Con el sensor desconectado, `estado` vale `sin_lectura` y los tres valores son `null`. Hasta terminar la primera ronda vale `iniciando`.

**Consulta desde otras páginas (CORS).** Un navegador no deja que una página lea datos de otro equipo sin permiso. `/nivel`, `/historial.json` y `/historial` lo dan con la cabecera `Access-Control-Allow-Origin: *`. `/estado` no, porque incluye el nombre y la IP de la WiFi, y la configuración tampoco. Los scripts no necesitan ese permiso. Los ejemplos están en el [README, capítulo 8](../README.md).

### 11.2 Carga en el ESP-01

**De la 2.3 a la 2.4 alcanza con cargar el programa.** Desde una versión anterior hay que cargar las dos cosas, el programa y las páginas. Con las páginas viejas no se puede guardar la configuración, porque faltan campos.

**Elegir el tanque**, desde la carpeta del proyecto y antes de cargar las páginas:

```
copy configuraciones\privadas\secundario.json data\configuracion.json
copy configuraciones\privadas\principal.json data\configuracion.json
```

Se usa una sola de las dos líneas, según el equipo, en la terminal de VS Code. Reemplaza el archivo anterior. La carpeta `privadas` tiene las claves reales y Git la ignora. Los archivos de `configuraciones/` son los modelos sin claves de la casa.

1. Sacar el ESP-01 del equipo, o desconectar ECHO de RX: el sensor y el programador usan el mismo pin. El cableado para programar está en [DE-001 §6](DE-001_Diagrama_Electrico_v0.6.md).
2. Unir GPIO0 a GND (jumper de programación) y reiniciar.
3. Cargar el programa: `pio run -t upload`.
4. Reiniciar en modo programación y cargar las páginas: `pio run -t uploadfs`.
5. Quitar el jumper, volver a colocar el ESP-01 (o reconectar ECHO) y encender.
6. Conectarse a la red `TanqueSecundario` o `TanquePrincipal`, con la clave inicial `cambiar-1234`. Entrar a Configuración con el usuario `admin` y esa misma clave.
7. Revisar las redes y la clave de la WiFi de la casa, y **cambiar la de la red propia**, porque la inicial es pública.

**Cuidado:** `uploadfs` borra la configuración y el historial guardados en el equipo. Antes de repetirlo, descargar el CSV. Para actualizar solo el programa alcanza con los pasos 1, 2, 3 y 5.

## 12. El programa, archivo por archivo

Cada módulo tiene dos archivos: el `.h` declara lo que pueden usar los demás, y el `.cpp` tiene el código. Las funciones marcadas como *interna* solo se usan dentro de su archivo.

### 12.1 `main.cpp`: arranque y ciclo

| Función | Qué hace |
|---|---|
| `setup()` | Prepara todo al encender, en el orden del §3 |
| `loop()` | Toma la hora de `millis()` una sola vez y se la pasa a todos los módulos. Le avisa al reloj si hay Internet: conectado a la WiFi y sin ser el medidor enlazado |

### 12.2 `logica.h`: cálculos

No usa el hardware. Por eso se prueba en la PC.

| Función | Qué recibe | Qué devuelve |
|---|---|---|
| `pulsoACm` | Duración del eco, en µs | Distancia en cm, o «sin valor» si no hubo eco o está fuera de 2 a 400 cm |
| `medianaValida` | Las lecturas de una ronda | La mediana de las válidas y cuántas fueron. Con menos de 3, «sin valor» |
| `medidasValidas` | Altura y offset | Si se pueden usar: entre 2 y 400 cm, y con 1 cm o más de diferencia |
| `porcentajeLleno` | Altura, offset y distancia | Porcentaje de 0 a 100, o «sin valor» |
| `esperaReintentoMs` | Cantidad de fallas seguidas | Espera de 5, 10, 30, 60 o 300 s |
| `armarRegistro` | Hora, distancia, porcentaje y dos avisos | Un registro de 8 bytes (§9.1) |
| `ipValida` | Un texto | Si es una dirección IP que se puede usar |
| `nombreDeRedValido` | Un texto y su largo máximo | Si tiene solo letras, números y guiones; con puntos, para los servidores |

### 12.3 `configuracion`: parámetros del equipo

Guarda en `config` todos los campos del §6. En `errorConfig` queda el motivo, si algo falló al leerlos.

| Función | Qué hace |
|---|---|
| `configuracionLeer` | Lee `/configuracion.json`. Lo que falta toma su valor por omisión. Si algún dato es inválido, usa todos los valores por omisión |
| `configuracionValidar` | Revisa cada campo y devuelve el primer error, en palabras. Vacío significa que está bien |
| `configuracionGuardar` | Escribe en `/configuracion.tmp`, comprueba que se haya escrito todo y lo renombra |
| `configuracionPonerServidores` | Separa la lista de servidores escrita con comas, espacios o renglones |

### 12.4 `sensor`: medición

Define los pines: `TRIG_PIN` es GPIO0 y `ECHO_PIN` es GPIO3 (RX). El resultado queda en `medicion`: distancia, porcentaje, cantidad de lecturas válidas y si ya terminó una ronda.

| Función | Qué hace |
|---|---|
| `sensorIniciar` | Configura los pines y deja lista la primera ronda |
| `leerDistanciaCm` (*interna*) | Manda el pulso de 10 µs y mide el eco, con un límite de 30 ms |
| `sensorActualizar` | Hace como máximo una lectura por vuelta. Al completar 5, calcula la mediana y el porcentaje |

### 12.5 `red`: red propia y WiFi de la casa

Es una máquina de estados: en cada vuelta mira en cuál está y si debe pasar a otro.

| Estado | Qué espera | A cuál pasa |
|---|---|---|
| `RED_SIN_CONFIGURAR` | Nada: no hay una WiFi cargada | Queda ahí; la red propia funciona |
| `RED_BUSCANDO` | El resultado de la búsqueda, hasta 10 s | `INTENTANDO`, o `ESPERANDO` si no aparece ninguna |
| `RED_INTENTANDO` | La conexión, hasta 20 s | `CONECTADA`, la otra red, o `ESPERANDO` |
| `RED_ESPERANDO` | El tiempo entre intentos | `BUSCANDO`, o `INTENTANDO` si hay una sola red |
| `RED_CONECTADA` | Un corte de más de 5 s | Igual que el anterior |

| Función | Qué hace |
|---|---|
| `redIniciar` | Crea la red propia, la dirección `.local` y empieza el primer intento |
| `redActualizar` | Recorre la tabla de estados |
| `empezar`, `elegir` (*internas*) | Buscan las redes y las ordenan por señal |
| `candidatasSinBuscar` (*interna*) | Arma la lista en el orden configurado, cuando hay una sola red o falla la búsqueda |
| `intentar`, `seguir`, `fallar` (*internas*) | Se conectan a una red, pasan a la otra o calculan la espera |
| `iniciarMDNS`, `nombreRed` (*internas*) | Publican la dirección `.local`; dan el nombre de cada red |
| `redEstadoTexto`, `redNombre`, `redProximoIntentoS` | Informan el estado, la red en uso y los segundos que faltan, para la página |

### 12.6 `enlace`: el otro medidor

| Función | Qué hace |
|---|---|
| `enlaceIniciar` | En el que recibe, lee de `/otro.json` el nombre y la capacidad del otro medidor |
| `enlaceActualizar` | Atiende los mensajes que llegan. En el principal, además envía su medición cada 5 s |
| `recibir`, `enviar` (*internas*) | Leen y mandan un mensaje UDP de hasta 400 bytes. `recibir` también contesta con la hora |
| `guardarOtro`, `enRango` (*internas*) | Comprueban los límites de cada dato y guardan la medición |
| `vieneDeLaRedPropia` (*interna*) | Rechaza mensajes de equipos que no están en la red propia |
| `enlaceGuardarDatos` | Escribe `/otro.json`, solo si cambiaron el nombre o la capacidad |
| `enlaceHayOtro`, `enlaceOtroVigente`, `enlaceResponde` | Dicen si hay otro medidor, si llegaron datos en los últimos 30 s y si el otro contesta |
| `enlaceOtroAJson`, `enlaceOtroMedicion`, `enlaceOtroNombre`, `enlaceOtroCapacidad` | Entregan los datos del otro a la página y al historial |

### 12.7 `reloj`: hora

El programa trabaja en hora universal (UTC). El navegador la muestra en la hora local.

| Función | Qué hace |
|---|---|
| `relojIniciar` | Pone el reloj en la última hora conocida, o en el 01/01/2026 si no hay ninguna |
| `relojActualizar` | Consulta los servidores en orden, 20 s a cada uno. Si no responde ninguno, reintenta a los 5 min |
| `consultar`, `aceptar` (*internas*) | Preguntan a un servidor; registran la respuesta y cuánto estaba corrido el reloj |
| `relojRecibir` | Toma la hora que manda el otro medidor. Ignora diferencias de hasta 1 s |
| `relojTomarCorreccion` | Entrega una sola vez la diferencia, para corregir el historial |
| `relojHora`, `relojConfirmado`, `relojVigente`, `relojServidor` | Informan la hora, si alguna vez la dio un servidor, si fue hace menos de 3 horas y cuál fue |

### 12.8 `historial`: registros

La clase `Historial` maneja una carpeta. Hay dos: `historialPropio` (`/h`) e `historialOtro` (`/o`).

| Función | Qué hace |
|---|---|
| `historialIniciar` | Prepara las dos carpetas |
| `historialActualizar` | Decide si toca corregir, registrar el propio, registrar el otro o guardar los datos del otro. Hace **una sola escritura por vuelta** |
| `Historial::iniciar` | Recorre los archivos y encuentra el primero, el último y la hora del último registro |
| `Historial::toca`, `esElPrimero` | Dicen si empezó un intervalo nuevo y si es el primer registro desde el encendido |
| `Historial::registrar`, `agregar` | Arman el registro y lo escriben. Si el archivo está lleno o cortado, empiezan otro y borran el más viejo |
| `Historial::pedirCorreccion`, `corregirPendiente`, `corregir` | Corrigen la hora de los registros de este encendido, sobre una copia que reemplaza al original |
| `Historial::ruta`, `ultimaHora`, `primerArchivo`, `ultimoArchivo`, `cantidad` | Dan el nombre de un archivo y los datos del historial |

### 12.9 `web`: servidor

| Función | Qué hace |
|---|---|
| `webIniciar` | Asocia cada ruta del §11.1 con su función y arranca el servidor en el puerto 80 |
| `webActualizar` | Guarda la configuración nueva y reinicia a los 1,5 s. Si no se pudo guardar, sigue con la anterior y avisa |
| `responderNivel`, `responderEstado`, `responderConfig` (*internas*) | Arman las respuestas de `/nivel`, `/estado` y `/config.json`, esta última sin las claves |
| `recibirConfig` (*interna*) | Comprueba usuario, campos y valores de `POST /config`. No guarda: lo deja pendiente para `webActualizar` |
| `responderListaHistorial`, `listaHistorial`, `responderHistorial` (*internas*) | Informan qué archivos hay y entregan uno |
| `medicionAJson`, `webMedicionAJson` | Dan el formato de `/nivel`. También lo usa `enlace` |
| `permitirOtrasPaginas` (*interna*) | Agrega el permiso para que otra página web lea la respuesta |
| `enviarJson`, `enviarPagina` (*internas*) | Mandan la respuesta. Si falta una página, explican cómo cargarla |
| `autorizado`, `aNumero` (*internas*) | Piden usuario y clave; comprueban que un texto sea un número |

### 12.10 `archivos`: escritura segura

El servidor web puede leer un archivo mientras el programa escribe otro. Para que no se crucen, **todas las escrituras posteriores al arranque pasan por acá**, de a una.

| Función | Qué hace |
|---|---|
| `archivosEjecutar` | Hace la escritura en un temporizador del sistema, que no se interrumpe para atender la red |
| `archivosOcupados` | Dice si hay una en curso; en ese caso, los demás esperan |

### 12.11 Archivos que guarda el equipo

| Archivo | Contenido | Quién lo escribe |
|---|---|---|
| `/index.html`, `/config.html`, `/estadisticas.html` | Páginas | Se cargan con `uploadfs` |
| `/configuracion.json` | Parámetros, con las claves | `uploadfs` y la página de configuración |
| `/h/000001.bin`… | Historial propio | `historial` |
| `/o/000001.bin`… | Historial del otro medidor | `historial` |
| `/otro.json` | Nombre y capacidad del otro medidor | `enlace` |

### 12.12 Valores fijos del programa

Para cambiarlos hay que editar el código y volver a cargarlo.

| Valor | Constante | Archivo |
|---|---|---|
| 58 µs por cm | `US_POR_CM` | `logica.h` |
| Alcance de 2 a 400 cm | `DISTANCIA_MIN_CM`, `DISTANCIA_MAX_CM` | `logica.h` |
| 5 lecturas por ronda, 3 válidas como mínimo | `LECTURAS_POR_RONDA`, `LECTURAS_MINIMAS` | `logica.h` |
| 2 s entre rondas, 60 ms entre lecturas | `ENTRE_RONDAS_MS`, `ENTRE_LECTURAS_MS` | `sensor.cpp` |
| Eco: 30 ms como máximo | `LIMITE_PULSO_US` | `sensor.cpp` |
| Pines 0 y 3 | `TRIG_PIN`, `ECHO_PIN` | `sensor.h` |
| Búsqueda de 10 s, intento de 20 s, corte de 5 s | `LIMITE_BUSQUEDA_MS`, `LIMITE_INTENTO_MS`, `TOLERANCIA_CORTE_MS` | `red.cpp` |
| Enlace: puerto 4210, envío cada 5 s, vence a los 30 s | `PUERTO`, `PERIODO_MS`, `VIGENCIA_MS` | `enlace.cpp` |
| Hora: 20 s por servidor, reintento a los 5 min, vale 3 h | `LIMITE_SERVIDOR_MS`, `ESPERA_LISTA_MS`, `VIGENCIA_MS` | `reloj.cpp` |
| 1023 registros por archivo, 8 archivos | `REGISTROS_POR_ARCHIVO`, `ARCHIVOS_HISTORIAL` | `historial.h` |
| Primer registro sin hora: a los 90 s | `ESPERA_HORA_MS` | `historial.cpp` |
| Usuario `admin`, reinicio a los 1,5 s | `USUARIO`, `DEMORA_REINICIO_MS` | `web.cpp` |
| Cambio mínimo de 1,5 % en las estadísticas | `UMBRAL` | `data/estadisticas.html` |

## 13. Las páginas web

Están en `data/`. El equipo solo las entrega; los dibujos y las cuentas los hace el navegador, sin usar Internet.

### 13.1 `index.html`: nivel

- Pide `/nivel` cada 2 s y dibuja el tanque con porcentaje, litros y distancia. Si hay un medidor enlazado, muestra los dos tanques.
- Pide `/estado` cada 10 s y muestra al pie la WiFi, el enlace, la hora y los avisos.

| Mensaje | Qué significa |
|---|---|
| Midiendo... | Todavía no terminó la primera ronda |
| Sin lectura | El sensor no responde, o hubo menos de 3 lecturas válidas |
| Sin conexión, en el tanque propio | El navegador no llega al equipo |
| Sin conexión, en el otro tanque | Hace 30 s o más que no llegan sus datos |

### 13.2 `config.html`: configuración

Carga los valores de `/config.json` y los envía a `POST /config`. Antes comprueba que la distancia al fondo supere a la del nivel máximo. Después muestra la respuesta del equipo, con el motivo si la rechazó. Si se elige el enlace con otro medidor, oculta la segunda red.

### 13.3 `estadisticas.html`: estadísticas

1. Pide `/historial.json` para saber qué tanques y archivos hay.
2. Baja los archivos de a uno y separa los registros de 8 bytes.
3. Filtra por período. Deja afuera los registros con hora estimada, salvo que se pida incluirlos o no haya otros.
4. Calcula lo que entra y sale (§9.2) y dibuja el nivel, los litros por día y el promedio por hora.
5. Con el botón de descarga arma el CSV: fecha, porcentaje, litros, distancia, origen de la hora y si es el primer registro tras encender.

## 14. Pruebas hechas en la PC

| Qué se probó | Resultado |
|---|---|
| Compilación para ESP-01 (núcleo 3.1.2) | Sin errores ni advertencias en el código propio |
| Pruebas de `logica.h` (`test/test_logica`) | 6 de 6 correctas |
| 2 de 5 lecturas falsas; sensor sin eco | Mediana correcta; «Sin lectura» |
| Dos redes: elige la de mejor señal; una se cae o rechaza la clave | Pasa a la otra |
| Búsqueda que falla o no termina | Prueba las dos en orden |
| Configuración de la versión 2.0, sin segunda red | Sigue funcionando |
| Los dos equipos a la vez: nivel, sensor sin eco, principal apagado y regreso | La página del secundario muestra cada caso |
| Hora del secundario al principal; hora sin confirmar | La toma; la ignora |
| Registro del principal en el secundario durante 9 horas; cambio de tanque en la página; descarga | Correcto, con decimales y en horas en punto |
| Secundario reiniciado con el principal apagado | Lo recuerda y avisa «Sin conexión» |
| Memoria: LittleFS real en la PC, con los dos historiales llenos y rotando | 48 de 64 bloques, sin fallas |
| 9 mensajes de enlace inválidos o de otra red | Ignorados |
| Redes ausentes, clave incorrecta, corte y regreso | Cumple la secuencia de esperas y se reconecta |
| Primer servidor de hora caído; todos caídos | Pasa al siguiente; sigue con el reloj interno |
| Encendido sin red y hora que llega después | Corrige los registros anteriores |
| 400 días con un registro por hora | Quedan 8 archivos y 7555 registros |
| Registro cortado por falta de luz | Sigue en un archivo nuevo |
| Archivos dañados o memoria que no monta | Red propia activa y aviso en la página |
| Configuración: 17 envíos inválidos | Los 17 con error 400 y su motivo |
| Nombre y clave con comillas, `;` y `\` | Se guardan bien |
| Lectura desde otra página web y con el script de `ejemplos/` | Lee el nivel y el historial de los dos tanques; `/estado` queda bloqueado para otras páginas |
| Las tres páginas en un navegador, con 33 días de datos simulados | Sin errores |

Con la versión 2.4 se repitió la compilación y se probaron las rutas de lectura y las páginas. Con la 2.3 se repitieron la compilación y las pruebas de enlace, páginas e historial. Las de WiFi son de la 2.2, y las demás de la 2.0, porque esa parte del código no cambió.

Las pruebas usaron el código real, con reemplazos simples del hardware y del servidor web. **Falta comprobar en el equipo** el alcance entre los dos equipos, el comportamiento de la radio, la memoria libre y la escritura en la flash.

## 15. Fuentes

- [Manual del HC-SR04](https://web.eece.maine.edu/%7Ezhu/book/lab/HC-SR04%20User%20Manual.pdf).
- Código del [núcleo Arduino para ESP8266 3.1.2](https://github.com/esp8266/Arduino/tree/3.1.2) y de [ESP Async WebServer 3.0.6](https://github.com/mathieucarbou/ESPAsyncWebServer/tree/v3.0.6).
