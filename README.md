![Portada](Documentacion/Images/README_Portada_v0.1.png)

***

# Medidor de Nivel de Agua

## Manual del proyecto

### Autor:

- Ing. Pablo Daniel Folino

<div align="center">

Versión: 0.3 --- Documento: README --- Programa: 2.6 --- Fecha: Diciembre de 2026

</div>

***

# Historial de Revisiones

| Versión | Fecha | Autor | Descripción |
| :-----: | :---: | :---: | :--- |
| 0.1 | 28/12/2026 | Pablo D. Folino | Creación del documento |
| 0.2 | 30/12/2026 | Pablo D. Folino | Sensor JSN-SR04T e intervalos de 75 y 90 minutos |
| 0.3 | 30/12/2026 | Pablo D. Folino | Litros totales y litros efectivos |

***

# Índice

- [Lista de Figuras](#lista-de-figuras)
- [Lista de Abreviaturas](#lista-de-abreviaturas)
- [1. Introducción](#1-introducción)
- [2. Objetivos](#2-objetivos)
- [3. Arquitectura](#3-arquitectura)
- [4. Interfaz web](#4-interfaz-web)
- [5. Conexión entre tanques](#5-conexión-entre-tanques)
- [6. Configuración](#6-configuración)
- [7. Hora](#7-hora)
- [8. Consultar el nivel desde otra página o un script](#8-consultar-el-nivel-desde-otra-página-o-un-script)
- [9. Carga del programa](#9-carga-del-programa)
- [10. Estado y documentación](#10-estado-y-documentación)
- [Bibliografía](#bibliografía)

***

# Lista de Figuras

| Figura | Descripción |
| :----: | :--- |
| 1 | Esquema eléctrico |
| 2 | Pantalla de nivel, con los dos tanques |
| 3 | Pantalla de estadísticas |
| 4 | Conexión entre los dos tanques |
| 5 | Más de dos tanques |
| 6 | Pantalla de configuración |

Las pantallas son del programa real, ejecutado en una PC con sensores, red y datos simulados.

***

# Lista de Abreviaturas

| Sigla | Descripción |
| --- | --- |
| ESP-01 | Módulo WiFi con un microcontrolador ESP8266 |
| HC-SR04 | Sensor de distancia por ultrasonido |
| JSN-SR04T | Sensor de distancia por ultrasonido, con la cápsula estanca |
| CORS | Permiso para que una página web lea datos de otro equipo |
| CSV | Tabla en texto, que abre Excel |
| IP | Dirección de un equipo en la red |
| JSON | Formato de texto para intercambiar datos |
| NTP | Protocolo para pedir la hora por Internet |
| UDP | Protocolo de mensajes cortos entre equipos |
| UTC | Hora universal |

***

# 1. Introducción

## 1.1 Motivación

El proyecto mide el nivel de agua de los tanques de una casa y lo muestra en una página web, sin depender de un servicio externo. Cada tanque tiene un medidor con un **ESP-01** y un sensor de ultrasonido, **HC-SR04** o **JSN-SR04T**.

## 1.2 Objetivo del documento

Este manual presenta el proyecto y explica cómo usarlo:

- Interfaz web.
- Conexión entre los tanques.
- Configuración.
- Manejo de la hora.
- Consulta desde otra página o un script.

El detalle técnico está en los documentos del [capítulo 10](#10-estado-y-documentación).

***

# 2. Objetivos

## 2.1 Objetivo General

Conocer en todo momento cuánta agua hay en cada tanque y cómo se llena y se vacía.

## 2.2 Objetivos Específicos

- Mostrar porcentaje, litros y distancia medida.
- Ver los dos tanques en una sola página.
- Funcionar aunque falle la WiFi de la casa.
- Guardar un historial para sacar estadísticas.
- Permitir la consulta desde otros programas.

***

# 3. Arquitectura

## 3.1 Arquitectura General

El sensor se coloca arriba del tanque y mide la distancia hasta el agua. El ESP-01 la convierte en porcentaje y litros:

```
porcentaje = (altura − distancia) / (altura − offset) · 100
litros     = porcentaje · litros efectivos / 100
```

`altura` es la distancia del sensor al fondo, y `offset` la del sensor al nivel máximo.

Cada 2 segundos hace 5 mediciones y toma la del medio, para descartar ecos falsos.

## 3.2 Arquitectura Hardware

![Figura 1. Esquema eléctrico](Documentacion/Images/DE-001_Esquema_Para_Armar_v0.4.svg)

*Figura 1. Esquema eléctrico.*

### Componentes

- ESP-01 (ESP8266, 1 MB)
- JSN-SR04T, de cápsula estanca, o HC-SR04. Se conectan igual
- Regulador AMS1117 de 3,3 V
- Resistencias de 2,7 kΩ y 4,7 kΩ, para bajar la señal del sensor de 5 V a 3,18 V
- Cargador cerrado de 5 V

> **Seguridad:** no poner 220 V dentro de la caja del sensor.

Las conexiones, los pines y los pasos de armado están en [DE-001](Documentacion/DE-001_Diagrama_Electrico_v0.7.md).

## 3.3 Arquitectura Firmware

Los dos medidores usan **el mismo programa**. Solo cambia el archivo de configuración.

| Módulo | Función |
| --- | --- |
| `sensor` | Mide la distancia |
| `red` | Crea la red propia y se conecta a la WiFi |
| `enlace` | Comunica los dos medidores |
| `reloj` | Mantiene la hora |
| `historial` | Guarda un registro cada cierto tiempo |
| `web` | Muestra las páginas y responde las consultas |
| `configuracion` | Lee, comprueba y guarda los parámetros |

***

# 4. Interfaz web

| Desde dónde | Dirección |
| --- | --- |
| La WiFi de la casa | `http://tanque-secundario.local`, o la IP que muestra la página al pie |
| La red propia del secundario, `TanqueSecundario` | `http://192.168.6.1` |
| La red propia del principal, `TanquePrincipal` | `http://192.168.5.1` |

## 4.1 Nivel

![Figura 2. Pantalla de nivel](Documentacion/Images/README_Nivel_v0.2.png)

*Figura 2. Pantalla de nivel, con los dos tanques.*

Se actualiza cada 2 segundos. Al pie muestra la red en uso, la señal y la hora.

| Mensaje | Qué significa |
| --- | --- |
| Midiendo... | El equipo recién enciende |
| Sin lectura | El sensor no responde |
| Sin conexión | No llegan datos de ese tanque. Si es el otro, también muestra su último nivel |

## 4.2 Estadísticas

![Figura 3. Pantalla de estadísticas](Documentacion/Images/README_Estadisticas_v0.1.png)

*Figura 3. Pantalla de estadísticas, con datos simulados.*

Muestra el nivel en el tiempo, los litros que entran y salen por día y el promedio según la hora. Se puede elegir el tanque y el período, y descargar todo en CSV.

***

# 5. Conexión entre tanques

## 5.1 Dos tanques

![Figura 4. Conexión entre los dos tanques](Documentacion/Images/README_Dos_Tanques_v0.1.svg)

*Figura 4. Conexión entre los dos tanques.*

El tanque principal está lejos y no llega a la WiFi de la casa. Por eso se conecta al medidor más cercano, el secundario:

1. El principal se conecta a la red `TanqueSecundario`.
2. Cada 5 segundos le manda su nivel.
3. El secundario muestra los dos tanques y guarda el historial de ambos.
4. El secundario le responde con la hora.

Si el principal deja de responder por 30 segundos, la página muestra «Sin conexión». Cuando vuelve, se reconecta solo.

**Para que funcione:**

- La clave de `TanqueSecundario` debe ser la misma en los dos equipos.
- Las redes propias deben tener IP distintas: `192.168.6.1` y `192.168.5.1`.
- La señal en el lugar del principal debería ser mejor que −75 dBm. Se ve al pie de su página.

## 5.2 Más de dos tanques

**Por ahora el proyecto es para dos tanques.** Esta sección explica cómo se podría ampliar.

![Figura 5. Más de dos tanques](Documentacion/Images/README_Mas_Tanques_v0.1.svg)

*Figura 5. Más de dos tanques.*

### Opción A: cada tanque conectado a la WiFi

**Se puede hacer con el programa actual**, si a cada tanque le llega la WiFi de la casa. Cada medidor lleva su propio nombre, dirección `.local`, red propia e IP. Cada uno tiene su página, y para verlos juntos se usa una página o un script que los consulte a todos ([capítulo 8](#8-consultar-el-nivel-desde-otra-página-o-un-script)).

### Opción B: varios tanques lejanos enlazados al mismo medidor

**No está programada.** Cada tanque lejano se conectaría a la red propia del medidor cercano, igual que hoy el principal. Habría que cambiar:

| Parte | Hoy | Qué haría falta |
| --- | --- | --- |
| `enlace` | Guarda los datos de un solo medidor | Una lista, con un identificador fijo para cada equipo |
| `/nivel` | Un solo campo `otro` | Una lista de tanques |
| Páginas | Dos tanques como máximo | Dibujar todos los de la lista |
| `historial` | Dos historiales, que ocupan hasta 48 de los 64 bloques de memoria | Repartir la memoria: cada tanque guardaría menos tiempo |
| Red propia | Acepta 4 conexiones, contando celulares | Subir el límite y probar la memoria disponible |

> **No enlazar dos medidores a la vez con el programa actual.** Se pisarían los datos: la página mostraría uno u otro, y sus historiales se mezclarían.

Tampoco se pueden enlazar en cadena, uno detrás de otro: un medidor enlazado envía sus datos, pero no recibe los de un tercero.

***

# 6. Configuración

<img src="Documentacion/Images/README_Configuracion_v0.3.png" alt="Figura 6. Pantalla de configuración" width="420">

*Figura 6. Pantalla de configuración.*

Se entra con el botón **Configuración**. El usuario es `admin` y la clave es la de la red propia del equipo.

> La clave inicial es `cambiar-1234` y es pública. **Hay que cambiarla.** Si se cambia la del secundario, también hay que ponerla en el principal, como clave de la red del otro medidor.

| Grupo | Campo | Qué se pone |
| --- | --- | --- |
| Tanque | Nombre | El que muestran las páginas |
| | Litros totales | Los del tanque lleno hasta el borde. Van en el encabezado |
| | Litros efectivos | Los que entran desde el fondo hasta el nivel máximo. Son el 100 % |
| | Tipo de sensor | HC-SR04 o JSN-SR04T |
| | Distancia del sensor al fondo | En cm, medida en el tanque |
| | Distancia del sensor al nivel máximo | En cm, medida en el tanque. Con el JSN-SR04T, 25 o más |
| Conexión | El equipo se conecta a | La WiFi de la casa, o la red de otro medidor |
| | Red y segunda red | La segunda es opcional, por ejemplo un extensor |
| | Clave | La misma para las dos redes. Vacía: no cambia |
| | Dirección en la red | El nombre que va antes de `.local` |
| Red propia | Nombre, clave e IP | Distintos en cada equipo; la clave tiene de 8 a 63 caracteres |
| Hora y estadísticas | Guardar un registro cada | 10, 15, 30, 60, 75 o 90 minutos. Conviene 90 |
| | Servidores de hora | De 1 a 6, en orden |

Al guardar, el equipo comprueba los datos. Si algo está mal, dice qué es y no cambia nada. Si está bien, guarda y se reinicia.

## 6.1 Valores de cada equipo

| Campo | Secundario | Principal |
| --- | --- | --- |
| Se conecta a | La WiFi de la casa | `TanqueSecundario` |
| Red propia | `TanqueSecundario` | `TanquePrincipal` |
| IP de la red propia | `192.168.6.1` | `192.168.5.1` |
| Dirección | `tanque-secundario` | `tanque-principal` |
| Litros totales | 505 | 2000 |
| Litros efectivos | 407 | 2000, a ajustar |

Las distancias y los litros efectivos hay que ajustarlos con las medidas de cada tanque. Si el tanque tiene el mismo ancho en toda su altura:

```
litros efectivos = litros totales · (distancia al fondo − distancia al nivel máximo) / altura interior
```

## 6.2 Tipo de sensor

| | HC-SR04 | JSN-SR04T |
| --- | --- | --- |
| Resiste la humedad del tanque | No | La cápsula sí; la plaqueta va en una caja |
| Distancia mínima | 2 cm | 25 cm |
| Haz | Unos 15° | Unos 75°: alejarlo de paredes y caños |

Si el agua llega a menos de la distancia mínima, la página muestra «Sin lectura».

## 6.3 Dos redes WiFi y reintentos

Con dos redes cargadas, el equipo se conecta a la de mejor señal y usa la otra si esa falla. Si no se conecta a ninguna, reintenta a los 5, 10, 30, 60 y luego cada 300 segundos. **Su red propia sigue siempre activa**, así que se puede entrar igual.

***

# 7. Hora

La hora se usa para el historial y las estadísticas. **No se carga a mano:** el equipo la busca solo.

1. **Busca en Internet.** Consulta los servidores en el orden configurado, 20 segundos cada uno: `ar.pool.ntp.org`, `time.google.com`, `time.cloudflare.com` y `pool.ntp.org`.
2. **Si responde uno, usa esa hora** y la vuelve a consultar cada hora.
3. **Si no responde ninguno, sigue con el reloj interno** y prueba de nuevo cada 5 minutos.
4. **Cuando vuelve Internet,** corrige el reloj y también los registros hechos desde que se encendió.

El principal no tiene Internet: recibe la hora del secundario, siempre que a este se la haya dado un servidor.

Al pie de la página se ve de dónde sale la hora:

| Mensaje | Qué significa |
| --- | --- |
| Hora de Internet | La dio un servidor hace menos de 3 horas |
| Hora del otro medidor | La mandó el secundario |
| Hora del reloj interno, ya ajustado | La tuvo de un servidor, pero ahora no lo alcanza |
| Hora estimada | No se conectó a ningún servidor desde que se encendió |

**Límite:** el ESP-01 no tiene pila. Si se enciende sin Internet, parte de la hora del último registro guardado, y por eso atrasa el tiempo que estuvo apagado.

Los servidores se cambian en Configuración. El equipo guarda la hora en UTC, y el navegador la muestra en la hora local.

***

# 8. Consultar el nivel desde otra página o un script

Cualquier programa conectado a la misma red puede pedir los datos, sin clave. **Consultando al secundario se obtienen los dos tanques.**

## 8.1 Direcciones

| Dirección | Qué devuelve | ¿La puede leer otra página web? |
| --- | --- | :---: |
| `/nivel` | Nivel actual, en JSON | Sí |
| `/historial.json` | Qué archivos de historial hay | Sí |
| `/historial?archivo=N` | Un archivo del historial. Con `&tanque=otro`, el del otro tanque | Sí |
| `/estado` | WiFi, hora y avisos, en JSON | No: solo la propia del equipo o un script |

Respuesta de `http://tanque-secundario.local/nivel`:

```json
{
  "estado": "ok", "distancia_cm": 65, "porcentaje": 75, "litros": 305,
  "lecturas_validas": 5, "nombre": "Tanque secundario", "capacidad_litros": 407,
  "capacidad_total_litros": 505,
  "otro": {
    "vigente": true, "hace_s": 4,
    "estado": "ok", "distancia_cm": 80, "porcentaje": 60, "litros": 1200,
    "lecturas_validas": 5, "nombre": "Tanque principal", "capacidad_litros": 2000,
    "capacidad_total_litros": 2000
  }
}
```

**Antes de usar los valores, revisar:**

- `estado`: solo hay datos si vale `ok`. Con `sin_lectura` o `iniciando`, los valores son `null`.
- `otro.vigente`: si es `false`, el principal no responde y esos datos son viejos. `hace_s` dice hace cuántos segundos llegaron.
- `otro` no aparece si nunca se enlazó otro medidor.

## 8.2 Desde la línea de comandos

```bash
curl http://tanque-secundario.local/nivel
```

En PowerShell:

```powershell
$n = Invoke-RestMethod http://tanque-secundario.local/nivel
"$($n.nombre): $($n.porcentaje) %"
"$($n.otro.nombre): $($n.otro.porcentaje) %"
```

## 8.3 Desde Python

```python
import json, urllib.request

with urllib.request.urlopen("http://tanque-secundario.local/nivel", timeout=10) as r:
    n = json.load(r)
if n["estado"] == "ok":
    print(n["nombre"], n["porcentaje"], "%")
```

El script [ejemplos/consultar_nivel.py](ejemplos/consultar_nivel.py) ya está listo. No necesita instalar bibliotecas:

```bash
python ejemplos/consultar_nivel.py
python ejemplos/consultar_nivel.py --cada 60 --csv nivel.csv
python ejemplos/consultar_nivel.py --historial
```

El primero muestra el nivel, el segundo lo guarda cada 60 segundos y el tercero baja el historial.

## 8.4 Desde otra página web

```html
<p id="nivel"></p>
<script>
  fetch("http://tanque-secundario.local/nivel")
    .then(r => r.json())
    .then(d => {
      document.getElementById("nivel").textContent =
        d.estado === "ok" ? `${d.nombre}: ${d.porcentaje} %` : "Sin lectura";
    })
    .catch(() => document.getElementById("nivel").textContent = "El equipo no contesta");
</script>
```

La página [ejemplos/nivel.html](ejemplos/nivel.html) muestra los dos tanques y se actualiza sola. Alcanza con abrirla en una PC conectada a la WiFi de la casa.

**Requiere la versión 2.4 del programa.** Las anteriores no dan el permiso (CORS) que el navegador exige. Los scripts funcionan con cualquier versión 2.

Si la página está publicada en Internet, tener en cuenta:

- Solo funciona para quien la abre desde la WiFi de la casa, porque el que consulta es su navegador.
- Chrome, desde la versión 142, pide permiso para que una página de Internet acceda a la red local, y exige que la página use `https`. Otros navegadores pueden bloquear la consulta.

## 8.5 Desde fuera de la casa

El medidor solo es visible en la red de la casa. Hay dos formas de llegar desde afuera:

- Conectarse a la casa por **VPN**, si el router lo permite.
- Dejar en la casa una PC que consulte el nivel con un script y lo publique donde se necesite.

**No abrir el puerto del medidor en el router:** la conexión no está cifrada.

## 8.6 Si no responde

- Si `.local` no funciona, usar la IP que aparece al pie de la página. Conviene reservarla en el router, para que no cambie.
- La medición se renueva cada 2 segundos, así que no sirve consultar más seguido. Para un registro alcanza con una vez por minuto.

***

# 9. Carga del programa

Se usa Visual Studio Code con PlatformIO. En PowerShell, desde la carpeta del proyecto:

```powershell
copy configuraciones\privadas\secundario.json data\configuracion.json
pio run -t upload
pio run -t uploadfs
```

- Para el otro equipo, copiar `principal.json`.
- La carpeta `privadas` tiene las claves reales y no se sube a GitHub. En `configuraciones/` están los modelos sin claves, para copiarlos ahí y completarlos.
- Entre las dos cargas hay que volver a poner el ESP-01 en modo programación.
- **`uploadfs` borra la configuración y el historial guardados en el equipo.** Para actualizar solo el programa alcanza con `upload`. **Para pasar a la 2.6 hacen falta las dos cargas**, porque cambia la página de configuración.
- Los archivos de configuración vienen con el sensor `JSN-SR04T`. Si el equipo tiene un HC-SR04, cambiarlo en Configuración.

El cableado para programar está en [DE-001](Documentacion/DE-001_Diagrama_Electrico_v0.7.md), y el procedimiento completo en [DT-FW-001](Documentacion/DT-FW-001_Firmware_y_Algoritmos_v0.9.md).

***

# 10. Estado y documentación

**La versión 2.6 compila para el ESP-01 y se probó en una PC con el hardware simulado. Todavía no se probó en un equipo real ni con un JSN-SR04T.** Con las anteriores, los dos equipos ya se enlazaron.

| Documento | Contenido |
| --- | --- |
| [Índice](Documentacion/INDEX_v0.12.md) | Lista de documentos y versiones |
| [EST-001](Documentacion/EST-001_Estado_del_Proyecto_v0.12.md) | Estado del proyecto, pendientes y prueba de banco |
| [DE-001](Documentacion/DE-001_Diagrama_Electrico_v0.7.md) | Diagrama eléctrico, materiales y armado |
| [DT-FW-001](Documentacion/DT-FW-001_Firmware_y_Algoritmos_v0.9.md) | Programa y algoritmos |
| [MEC-001](Documentacion/MEC-001_Piezas_3D_v0.1.md) | Piezas impresas en 3D |
| [SIM-001](CoppeliaSim/SIM-001_Medidor_Virtual_v0.9.md) | Medidor virtual en CoppeliaSim |

| Carpeta | Contenido |
| --- | --- |
| `src/`, `data/` | Programa y páginas web |
| `configuraciones/` | Modelos de configuración de cada tanque |
| `ejemplos/` | Página y script para consultar el nivel |
| `test/` | Pruebas de los cálculos |
| `Documentacion/` | Documentos en `.md` y `.html` |
| `Modelos3D/` | Piezas de la caja |
| `CoppeliaSim/` | Simulación |

***

# Bibliografía

- [Hoja de datos del ESP8266EX](https://documentation.espressif.com/0a-esp8266ex_datasheet_en.html), Espressif.
- [Manual del HC-SR04](https://web.eece.maine.edu/%7Ezhu/book/lab/HC-SR04%20User%20Manual.pdf).
- [JSN-SR04T V3.0](https://protosupplies.com/product/jsn-sr04t-v3-0-waterproof-ultrasonic-range-finder/), Proto Supplies.
- [Núcleo Arduino para ESP8266](https://github.com/esp8266/Arduino/tree/3.1.2), versión 3.1.2.
- [Acceso a la red local en Chrome](https://developer.chrome.com/blog/local-network-access), Google.
