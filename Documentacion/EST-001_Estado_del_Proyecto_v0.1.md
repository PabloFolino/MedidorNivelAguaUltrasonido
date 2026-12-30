# Medidor de nivel de agua — EST-001 — Estado del proyecto y próximos pasos — v0.1

## Control documental

| Campo | Valor |
|---|---|
| Documento | EST-001 |
| Versión | v0.1 (primera versión) |
| Fecha | 26/12/2026 |
| Estado | Informe para revisión del usuario |
| Origen | Pedido del usuario del 26/12/2026: estudiar el código, hacer un estado general y proponer los pasos siguientes |
| Qué se revisó | `src/main.cpp`, `data/`, `platformio.ini`, `Information.txt`, `include/`, `Modelos3D/` (STL y G-code), y el último firmware compilado (`.pio/build/esp01_1m/firmware.elf`) |
| Qué no se verificó | El equipo físico, el cableado, la fuente y la medición real. No se modificó ni se volvió a compilar el código |

## 1. Resumen

El medidor está **programado y compilado**: el ESP-01 lee un HC-SR04, calcula el porcentaje de llenado y lo muestra en una página web propia, con otra página para configurarlo. La caja está diseñada hasta la versión 7, con G-code listo para imprimir.

Faltan tres cosas para darlo por terminado: **confirmar el circuito**, **corregir las fallas de la §4** y **probarlo con agua**. No hay registro de pruebas en la carpeta del proyecto.

## 2. Estado por componente

| Componente | Estado | Detalle |
|---|---|---|
| Firmware | Compilado el 02/08/2025 | 368 752 bytes; ocupa el 48 % del espacio para programa (761 840 bytes) y 30 148 bytes de RAM estática (37 % de 80 KB) |
| Página de nivel | Funciona según el código | Se actualiza cada 2 s |
| Página de configuración | Funciona según el código | Guarda 7 parámetros y reinicia |
| Circuito | **Sin documentar hasta hoy** | Primer diagrama en [DE-001](DE-001_Diagrama_Electrico_v0.1.md), con 3 supuestos a verificar |
| Caja 3D | Diseño v7 con G-code | Detalle en [MEC-001](MEC-001_Piezas_3D_v0.1.md) |
| Pruebas | **No hay** | `test/` solo tiene el texto de ejemplo de PlatformIO |
| Documentación | Empezada con esta versión | `README.rst` es el de un ejemplo de PlatformIO, no describe este proyecto |
| Simulación en CoppeliaSim | No empezada | El contrato a simular está en [DT-FW-001 §9](DT-FW-001_Firmware_y_Algoritmos_v0.1.md) |

## 3. Datos a confirmar por el usuario

| Id | Pregunta | Por qué importa |
|---|---|---|
| C-01 | ¿ECHO está cableado a GPIO3 (RX)? | El comentario del código dice GPIO2, pero el programa y el firmware compilado usan GPIO3. |
| C-02 | ¿Qué fuente es, y de dónde salen los 3,3 V del ESP-01? | El ESP-01 no admite 5 V en su alimentación. |
| C-03 | ¿Qué resistencias tiene el divisor de ECHO? | Protegen la entrada del ESP-01. |
| C-04 | ¿Hay uno o dos equipos (tanque principal de 2000 l y secundario de 500 l)? | El código actual es el del secundario, pero quedan restos del principal. |
| C-05 | ¿Se va a usar el relé de estado sólido de `Information.txt`? | No hay código que lo maneje. |

## 4. Hallazgos

### 4.1 Gravedad alta

| Id | Hallazgo | Consecuencia | Corrección propuesta |
|---|---|---|---|
| A-01 | Las claves de WiFi están escritas en `data/config.txt` y en `main.cpp:76`, y ya se subieron a un repositorio **público**. | Cualquiera puede leerlas, también en el historial de Git. | Cambiar las claves; sacar `config.txt` del repositorio y dejar un ejemplo sin datos reales. |
| A-02 | `/config.json` entrega las dos claves sin pedir contraseña, y `/config` permite cambiarlas. | Quien esté en la misma red las ve y puede reconfigurar el equipo. | No devolver las claves y pedir usuario y contraseña para configurar. |
| A-03 | Si el sensor no responde, el equipo informa **0 %**. | Una falla del sensor parece un tanque vacío. Solo la distingue el texto «-1.0 cm». | Agregar un campo de estado al JSON y mostrar «Sin lectura». |
| A-04 | `POST /config` usa cada parámetro sin comprobar que exista (`main.cpp:253-259`). | Un pedido incompleto lee un puntero nulo y puede reiniciar el equipo. | Validar antes de usar y responder error 400. |

### 4.2 Gravedad media

| Id | Hallazgo | Consecuencia | Corrección propuesta |
|---|---|---|---|
| M-01 | Cada resultado sale de **una sola medición**. | Las olas o un eco falso hacen saltar el valor. | Mediana de 5 mediciones. |
| M-02 | No se comprueba que `altura` sea mayor que `offset`. | Si son iguales puede dividir 0 por 0 y la página muestra «Error»; si es menor, el porcentaje sale invertido. | Validar en la página y en el firmware. |
| M-03 | La configuración se separa con `;` y el JSON se arma a mano. | Un nombre o clave con `;`, comillas o `\` la rompe. | Guardar en JSON con ArduinoJson. |
| M-04 | La velocidad del sonido es fija (equivale a unos 22 °C). | A 0 °C y 140 cm mide 5,7 cm de más; a 40 °C, 4,2 cm de menos. | Corregir por temperatura, o aceptar el error y documentarlo. |
| M-05 | La reconexión se decide contando 5 000 000 de vueltas del ciclo, no con un reloj. | El tiempo real depende de la carga y no se conoce sin medirlo. | Usar `millis()`. |
| M-06 | Si no monta la memoria de archivos, el arranque termina sin red ni página. | El equipo queda inaccesible, sin aviso. | Crear la red propia igual y mostrar el error. |
| M-07 | `targets = uploadfs` en `platformio.ini` hace que «compilar» suba los archivos web. | Obliga al procedimiento de doble carga anotado en el código, y **pisa la configuración guardada**. | Quitar esa línea y usar los dos comandos de [DT-FW-001 §8](DT-FW-001_Firmware_y_Algoritmos_v0.1.md). |

### 4.3 Gravedad baja

| Id | Hallazgo | Corrección propuesta |
|---|---|---|
| B-01 | El nombre y la capacidad del tanque están fijos en 5 lugares (`main.cpp`, `index.html`, `config.html`). El error 404 dice «TANQUE PRINCIPAL» en el equipo secundario. | Que sean parámetros de configuración: un solo firmware para los dos tanques. |
| B-02 | Hay dos juegos distintos de valores por omisión (variables globales y `loadConfig()`). | Dejar uno solo. |
| B-03 | «Segundario» debería ser «Secundario». Cambiarlo modifica también el nombre de la red y la dirección `.local`. | Decidirlo junto con B-01. |
| B-04 | `NTPClient.h`, `NPTClient.h` (duplicado), `TimeLib.h` y `Timezone.h` no se usan. | Eliminarlos. |
| B-05 | Las versiones de las bibliotecas no están fijadas. | Fijar las que hoy funcionan (DT-FW-001 §2). |
| B-06 | El formulario solo acepta centímetros enteros. | Agregar `step="0.1"`. |

## 5. Próximos pasos propuestos

El orden está pensado para terminar en pocos días: primero lo que bloquea lo demás.

| Paso | Qué se hace | Quién | Depende de |
|---|---|---|---|
| 1 | Cambiar las claves de WiFi (A-01) | Usuario | — |
| 2 | Contestar C-01 a C-05; con eso se emite DE-001 v0.2 sin supuestos | Usuario y Claude | — |
| 3 | Firmware versión 2: A-02, A-03, A-04, M-01, M-02, M-05, M-06 y M-07 | Claude | C-01 y C-04 |
| 4 | Medidor virtual en `CoppeliaSim/`, con la misma página web | Claude | — |
| 5 | Prueba en banco: comparar con cinta métrica a 40, 65, 90, 115 y 140 cm, y desconectar el sensor | Usuario | Paso 3 |
| 6 | Instalación en el tanque y prueba de llenado | Usuario | Paso 5 |
| 7 | Manual de usuario y versión final de los documentos | Claude | Paso 6 |

Quedan para después, sin frenar la entrega: M-03, M-04 y los hallazgos de gravedad baja, salvo B-01 si hay dos equipos.
