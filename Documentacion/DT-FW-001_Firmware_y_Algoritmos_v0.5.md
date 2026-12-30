# Medidor de nivel de agua — DT-FW-001 — Firmware y algoritmos — v0.5

## Control documental

| Campo | Valor |
|---|---|
| Documento | DT-FW-001 |
| Versión | v0.5 (reemplaza a v0.4, que describe la versión 2.2 del programa y se conserva) |
| Fecha | 28/12/2026 |
| Cambios | Versión 2.3: la página del secundario muestra las estadísticas de los dos tanques (§9 y §10) |
| Estado | Para revisión del usuario |
| Código documentado | Versión 2.3: `src/`, `data/`, `configuraciones/`, `platformio.ini` |
| Cómo se verificó | Compilado para el ESP-01; probado en la PC con sensor, WiFi, hora y memoria simulados (§12). **No se probó en un equipo real** |
| Relacionados | [EST-001](EST-001_Estado_del_Proyecto_v0.6.md), [DE-001](DE-001_Diagrama_Electrico_v0.3.md) |

## 1. Qué hace

Un ESP-01 mide con un HC-SR04 la distancia al agua, la convierte en porcentaje y litros, y la publica en una página web. Además registra el nivel cada hora (o el tiempo que se configure) y muestra estadísticas de llenado y vaciado.

**El mismo programa sirve para los dos tanques.** Lo único que cambia es el archivo de configuración.

| Cómo entrar | Secundario | Principal |
|---|---|---|
| Por la red propia del equipo | `http://192.168.6.1` | `http://192.168.5.1` |
| Por la WiFi de la casa | `http://tanque-secundario.local` | Su nivel y sus estadísticas aparecen en la página del secundario (§10) |

## 2. Organización del código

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

`loop()` llama en cada vuelta a los módulos de red, reloj, sensor, enlace, historial y web. Cada uno mira `millis()` y decide si le toca hacer algo. Ninguno se queda esperando: lo más largo es una lectura del sensor, de unos 30 ms como máximo.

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

### 11.2 Carga en el ESP-01

**Para pasar de una versión 2 anterior a la 2.3 hay que cargar las dos cosas**, el programa y las páginas. Con las páginas viejas no se puede guardar la configuración, porque faltan campos.

**Elegir el tanque**, desde la carpeta del proyecto y antes de cargar las páginas:

```
copy configuraciones\privadas\secundario.json data\configuracion.json
copy configuraciones\privadas\principal.json data\configuracion.json
```

Se usa una sola de las dos líneas, según el equipo, en la terminal de VS Code. Reemplaza el archivo anterior. La carpeta `privadas` tiene las claves reales y Git la ignora. Los archivos de `configuraciones/` son los modelos sin claves de la casa.

1. Desconectar ECHO de RX: el sensor y el programador usan el mismo pin.
2. Unir GPIO0 a GND (jumper de programación) y reiniciar.
3. Cargar el programa: `pio run -t upload`.
4. Reiniciar en modo programación y cargar las páginas: `pio run -t uploadfs`.
5. Quitar el jumper, reconectar ECHO y reiniciar.
6. Conectarse a la red `TanqueSecundario` o `TanquePrincipal`, con la clave inicial `cambiar-1234`. Entrar a Configuración con el usuario `admin` y esa misma clave.
7. Revisar las redes y la clave de la WiFi de la casa, y **cambiar la de la red propia**, porque la inicial es pública.

**Cuidado:** `uploadfs` borra la configuración y el historial guardados en el equipo. Antes de repetirlo, descargar el CSV. Para actualizar solo el programa alcanza con los pasos 1, 2, 3 y 5.

## 12. Pruebas hechas en la PC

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
| Las tres páginas en un navegador, con 33 días de datos simulados | Sin errores |

Con la versión 2.3 se repitieron la compilación y las pruebas de enlace, páginas e historial. Las de WiFi son de la 2.2, y las demás de la 2.0, porque esa parte del código no cambió.

Las pruebas usaron el código real, con reemplazos simples del hardware y del servidor web. **Falta comprobar en el equipo** el alcance entre los dos equipos, el comportamiento de la radio, la memoria libre y la escritura en la flash.

## 13. Fuentes

- [Manual del HC-SR04](https://web.eece.maine.edu/%7Ezhu/book/lab/HC-SR04%20User%20Manual.pdf).
- Código del [núcleo Arduino para ESP8266 3.1.2](https://github.com/esp8266/Arduino/tree/3.1.2) y de [ESP Async WebServer 3.0.6](https://github.com/mathieucarbou/ESPAsyncWebServer/tree/v3.0.6).
