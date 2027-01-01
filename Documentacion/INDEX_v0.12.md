# Medidor de nivel de agua — Índice de documentación — v0.12

## Control documental

| Campo | Valor |
|---|---|
| Documento | INDEX |
| Versión | v0.12 (reemplaza a v0.11, que se conserva) |
| Fecha | 30/12/2026 |
| Contenido | La última versión de cada documento |
| Manifiesto asociado | `MANIFEST_SHA256_v0.12.json` (huella SHA-256 de cada archivo) |
| Se actualiza | Cuando cambia un documento, sin sobrescribir el anterior |

## Documentos

| Documento | Versión | Qué es | Estado | Archivos |
|---|---|---|---|---|
| **README** — Manual del proyecto | 0.3 | Presentación, pantallas, conexión entre tanques, configuración, hora y consultas externas | Para revisión | [md](../README.md) |
| **EST-001** — Estado del proyecto y próximos pasos | 0.12 | Respuestas del usuario, estado de los hallazgos, tareas pendientes y prueba de banco | Para revisión | [md](EST-001_Estado_del_Proyecto_v0.12.md) · [html](EST-001_Estado_del_Proyecto_v0.12.html) |
| **DT-FW-001** — Firmware y algoritmos | 0.9 | Versión 2.6 del programa: los 7 algoritmos, cada archivo y función, páginas, carga y pruebas | Para revisión | [md](DT-FW-001_Firmware_y_Algoritmos_v0.9.md) · [html](DT-FW-001_Firmware_y_Algoritmos_v0.9.html) |
| **DE-001** — Diagrama eléctrico | 0.7 | Esquema para armar, conexiones, pines, materiales, divisor, armado y seguridad | Completo para armar; en el equipo existente falta comprobar que el divisor llegue a RX | [md](DE-001_Diagrama_Electrico_v0.7.md) · [html](DE-001_Diagrama_Electrico_v0.7.html) |
| **MEC-001** — Piezas impresas en 3D | 0.1 | Medidas, parámetros de impresión y versiones | Para revisión | [md](MEC-001_Piezas_3D_v0.1.md) · [html](MEC-001_Piezas_3D_v0.1.html) |
| **SIM-001** — Medidor virtual | 0.9 | Simulación en CoppeliaSim con la página web | Reproduce la versión 2.6 del programa | [md](../CoppeliaSim/SIM-001_Medidor_Virtual_v0.9.md) · [html](../CoppeliaSim/SIM-001_Medidor_Virtual_v0.9.html) |

## Reglas de versionado

- Nombre: `CÓDIGO_Titulo_vX.Y`, siempre en `.md` y `.html` con el mismo contenido.
- Cada cambio crea una versión nueva. Las anteriores se conservan sin modificar.
- Y sube con cada revisión; X sube cuando el usuario aprueba una versión completa.
