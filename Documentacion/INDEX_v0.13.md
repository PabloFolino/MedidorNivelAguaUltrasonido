# Medidor de nivel de agua — Índice de documentación — v0.13

## Control documental

| Campo | Valor |
|---|---|
| Documento | INDEX |
| Versión | v0.13 (reemplaza a v0.12, que se conserva) |
| Fecha | 01/01/2027 |
| Contenido | La última versión de cada documento |
| Manifiesto asociado | `MANIFEST_SHA256_v0.13.json` (huella SHA-256 de cada archivo) |
| Se actualiza | Cuando cambia un documento, sin sobrescribir el anterior |

## Documentos

| Documento | Versión | Qué es | Estado | Archivos |
|---|---|---|---|---|
| **README** — Manual del proyecto | 0.4 | Presentación, lugar del sensor, cajas 3D, pantallas, conexión entre tanques, configuración, hora y consultas externas | Para revisión | [md](../README.md) |
| **EST-001** — Estado del proyecto y próximos pasos | 0.12 | Respuestas del usuario, estado de los hallazgos, tareas pendientes y prueba de banco | Para revisión | [md](EST-001_Estado_del_Proyecto_v0.12.md) · [html](EST-001_Estado_del_Proyecto_v0.12.html) |
| **DT-FW-001** — Firmware y algoritmos | 0.9 | Versión 2.6 del programa: los 7 algoritmos, cada archivo y función, páginas, carga y pruebas | Para revisión | [md](DT-FW-001_Firmware_y_Algoritmos_v0.9.md) · [html](DT-FW-001_Firmware_y_Algoritmos_v0.9.html) |
| **DE-001** — Diagrama eléctrico | 0.7 | Esquema para armar, conexiones, pines, materiales, divisor, armado y seguridad | Completo para armar; en el equipo existente falta comprobar que el divisor llegue a RX | [md](DE-001_Diagrama_Electrico_v0.7.md) · [html](DE-001_Diagrama_Electrico_v0.7.html) |
| **MEC-001** — Piezas impresas en 3D | 0.1 | Medidas, parámetros de impresión y versiones | Para revisión | [md](MEC-001_Piezas_3D_v0.1.md) · [html](MEC-001_Piezas_3D_v0.1.html) |
| **MEC-002** — Caja de la plaqueta JSN-SR04T | 0.2 | Caja estanca para la plaqueta del sensor | Diseñada. No se imprimió ni se probó | [md](MEC-002_Caja_Estanca_JSN-SR04T_v0.2.md) · [html](MEC-002_Caja_Estanca_JSN-SR04T_v0.2.html) |
| **MEC-003** — Cápsula del sensor con corneta | 0.2 | Cápsula estanca con corneta de 10 cm, para los tanques Affinity | Diseñada. No se imprimió ni se probó. Falta definir el ancho de la boca | [md](MEC-003_Capsula_Estanca_Sensor_v0.2.md) · [html](MEC-003_Capsula_Estanca_Sensor_v0.2.html) |
| **MEC-003** — Cápsula del sensor sin corneta | 0.1 | Cápsula estanca para una tapa plana | Diseñada. No se imprimió ni se probó | [md](MEC-003_Capsula_Estanca_Sensor_v0.1.md) · [html](MEC-003_Capsula_Estanca_Sensor_v0.1.html) |
| **MEC-004** — Cápsula para tapa inclinada | 0.1 | Cápsula estanca del tanque chico | Preliminar: falta medir la tapa | [md](MEC-004_Capsula_Tapa_Inclinada_v0.1.md) · [html](MEC-004_Capsula_Tapa_Inclinada_v0.1.html) |
| **MEC-005** — Caja de la fuente y el ESP-01 | 0.1 | Caja estanca para la fuente de 220 V y el ESP-01 | Preliminar: falta medir la fuente y la tapa | [md](MEC-005_Caja_Estanca_Fuente_ESP01_v0.1.md) · [html](MEC-005_Caja_Estanca_Fuente_ESP01_v0.1.html) |
| **ACU-001** — Dónde poner el JSN-SR04T | 0.6 | Rebotes del sonido y lugar del sensor en cada tanque | Simulación. Falta probar en los tanques | [md](ACU-001_Rebotes_Tanques_v0.6.md) · [html](ACU-001_Rebotes_Tanques_v0.6.html) |
| **SIM-001** — Medidor virtual | 0.9 | Simulación en CoppeliaSim con la página web | Reproduce la versión 2.6 del programa | [md](../CoppeliaSim/SIM-001_Medidor_Virtual_v0.9.md) · [html](../CoppeliaSim/SIM-001_Medidor_Virtual_v0.9.html) |

## Reglas de versionado

- Nombre: `CÓDIGO_Titulo_vX.Y`, siempre en `.md` y `.html` con el mismo contenido.
- Cada cambio crea una versión nueva. Las anteriores se conservan sin modificar.
- Y sube con cada revisión; X sube cuando el usuario aprueba una versión completa.
