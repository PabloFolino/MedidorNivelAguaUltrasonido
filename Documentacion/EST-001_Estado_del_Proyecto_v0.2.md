# Medidor de nivel de agua — EST-001 — Estado del proyecto y próximos pasos — v0.2

## Control documental

| Campo | Valor |
|---|---|
| Documento | EST-001 |
| Versión | v0.2 (reemplaza a v0.1, que se conserva) |
| Fecha | 27/12/2026 |
| Estado | Informe para revisión del usuario |
| Origen | Respuestas del usuario del 27/12/2026 a las preguntas y hallazgos de la v0.1 |
| Cambios | Registra las respuestas, da por resueltos en el código 16 de los 17 hallazgos y actualiza los próximos pasos |
| Qué no se verificó | **La versión 2 del programa no se probó en un ESP-01 real.** Compila para esa placa y se probó en la PC con el sensor y la red simulados |

## 1. Resumen

La **versión 2 del programa está escrita**, con todo lo que pidió el usuario, más la hora por Internet y las estadísticas de llenado y vaciado. Falta cargarla en un equipo y probarla.

| Componente | Estado |
|---|---|
| Programa | Versión 2.0. Ocupa 424 KB de los 762 KB disponibles (56 %) y 37 KB de RAM estática (46 %) |
| Páginas web | Nivel, configuración y estadísticas (nueva) |
| Circuito | Falta ver un equipo armado: [DE-001](DE-001_Diagrama_Electrico_v0.2.md) |
| Caja 3D | Sin cambios: [MEC-001](MEC-001_Piezas_3D_v0.1.md) |
| Simulación | Medidor virtual en `CoppeliaSim/`, documento SIM-001. Reproduce la versión 1 del programa: hay que actualizarlo a la 2 |

## 2. Respuestas del usuario

| Id | Respuesta | Qué se hizo |
|---|---|---|
| C-01 | Pendiente: cuando acceda a un sensor armado | Se mantiene GPIO3 para ECHO |
| C-02 | Se usa una fuente de 5 V a 3,3 V | Incorporado a DE-001. Falta el modelo, y confirmar de dónde salen los 5 V |
| C-03 | Sin respuesta | Los valores del divisor siguen como supuesto |
| C-04 | Dos tanques: principal de 2000 l; secundario redondo, de 72 cm de diámetro y 1,24 m de alto | Un solo programa para los dos, y un archivo de configuración para cada uno |
| C-05 | No se usa el relé, es de otro proyecto | Retirado del código y de los documentos vigentes. Falta borrar `Information.txt` (§5) |

### Capacidad del tanque secundario

```
Volumen total = π · (36 cm)² · 124 cm = 504 874 cm³ ≈ 505 litros
Por cada cm de altura: 4,07 litros
```

**A verificar:** la configuración actual (sensor al fondo 140 cm, sensor al nivel máximo 40 cm) admite 100 cm de agua. Eso son **407 litros**, no 505. El dato «litros» debe corresponder al nivel del 100 %. Se cargó 505; hay que medir las dos distancias en el tanque y ajustarlo.

## 3. Hallazgos de la v0.1

| Id | Estado | Cómo quedó |
|---|---|---|
| A-01 | **Requiere al usuario** | El programa ya no tiene claves de la casa. La configuración real va en `data/configuracion.json`, que Git ignora. Las claves viejas siguen en el historial público de GitHub: ver §5 |
| A-02 | Resuelto | La configuración pide usuario y clave, y las claves guardadas nunca se envían (§4) |
| A-03 | Resuelto | Campo `estado` en el JSON; la página muestra «Sin lectura» |
| A-04 | Resuelto | Se comprueban todos los campos; si algo falta o está mal, responde error 400 con el motivo |
| M-01 | Resuelto | Mediana de 5 mediciones, con 3 válidas como mínimo |
| M-02 | Resuelto | La distancia al fondo debe superar a la del nivel máximo en 1 cm o más |
| M-03 | Resuelto | Configuración en JSON con ArduinoJson |
| M-04 | **Error aceptado** | El ESP8266 y el HC-SR04 no miden la temperatura ambiente. El error está en [DT-FW-001 §4.4](DT-FW-001_Firmware_y_Algoritmos_v0.2.md) |
| M-05 | Resuelto | Todos los tiempos usan `millis()` |
| M-06 | Resuelto | La red propia se crea siempre, y la página explica la falla |
| M-07 | Resuelto | Se quitó `targets = uploadfs` |
| B-01 | Resuelto | Nombre y litros salen solo del archivo de configuración |
| B-02 | Resuelto | Un único juego de valores por omisión, en `configuracion.h` |
| B-03 | Resuelto | «Secundario» en todos lados, incluida la dirección `tanque-secundario.local` |
| B-04 | Resuelto, ampliado | Hora por lista de servidores, con respaldo en el reloj interno, y registro para estadísticas |
| B-05 | Resuelto | Versiones fijas en `platformio.ini` |
| B-06 | Resuelto | `step="0.1"` |

**Reintentos de WiFi.** La versión 1 esperaba 9,2 s al encender y después hacía un intento cada 5 000 000 de vueltas del programa, sin límite ni tiempo definido. La versión 2 tiene una secuencia propia: 5, 10, 30, 60 y 300 s entre intentos. El detalle está en DT-FW-001 §7.

## 4. ¿Dónde está `/config.json`? (A-02)

No es un archivo de la carpeta: es una **dirección web** que atiende el programa, como `http://192.168.6.1/config.json`. En la versión 1, cualquiera conectado a la red podía abrirla y leer las claves. En la versión 2 pide usuario (`admin`) y clave (la de la red propia del equipo), y no incluye ninguna clave.

El archivo donde se guardan los datos se llama `configuracion.json`, para no confundirlos.

## 5. Lo que tiene que hacer el usuario

1. **Borrar los archivos que ya no se usan**, desde la carpeta del proyecto:

```
del Information.txt data\config.txt include\NTPClient.h include\NPTClient.h include\TimeLib.h include\Timezone.h
```

2. **Proteger las claves.** Los archivos subidos a GitHub incluyen claves en el historial. Conviene pasar el repositorio a privado y no volver a usar esas claves.
3. **Cargar la versión 2**, con los pasos de DT-FW-001 §10.
4. **Medir en cada tanque** las distancias del sensor al fondo y al nivel máximo.

## 6. Próximos pasos

| Paso | Qué se hace | Quién | Depende de |
|---|---|---|---|
| 1 | Cargar la versión 2 en un equipo y hacer la prueba de banco (§7) | Usuario | — |
| 2 | Confirmar el circuito (C-01, C-02, C-03) y emitir DE-001 sin supuestos | Usuario y Claude | Acceso a un equipo |
| 3 | Actualizar el medidor virtual a la versión 2 | Claude | — |
| 4 | Instalar y dejar registrar un mes | Usuario | Paso 1 |
| 5 | Manual de usuario y versión 1.0 de los documentos | Claude | Pasos 1 y 2 |

## 7. Prueba de banco propuesta

| Prueba | Resultado esperado |
|---|---|
| Medir a 40, 65, 90, 115 y 140 cm con cinta métrica | Diferencia de hasta 2 cm |
| Desconectar ECHO | «Sin lectura» en unos 4 s |
| Encender con el router apagado | Se puede entrar por la red propia; la página muestra los reintentos |
| Encender el router | Se conecta solo, como máximo 5 minutos y medio después |
| Mirar la hora en la página de nivel | «Hora de Internet», correcta |
| Guardar la configuración con una distancia mal puesta | La rechaza y dice por qué |
| Cortar la alimentación y volver a encender | Conserva la configuración y el historial |
