# Medidor de nivel de agua — Índice de documentación — v0.2

## Control documental

| Campo | Valor |
|---|---|
| Documento | INDEX |
| Versión | v0.2 (reemplaza a v0.1, que se conserva) |
| Fecha | 27/12/2026 |
| Contenido | La última versión de cada documento |
| Manifiesto asociado | `MANIFEST_SHA256_v0.2.json` (huella SHA-256 de cada archivo) |
| Se actualiza | Cuando cambia un documento, sin sobrescribir el anterior |

## Documentos

| Documento | Versión | Qué es | Estado | Archivos |
|---|---|---|---|---|
| **EST-001** — Estado del proyecto y próximos pasos | 0.2 | Respuestas del usuario, estado de los 17 hallazgos, tareas pendientes y prueba de banco | Para revisión | [md](EST-001_Estado_del_Proyecto_v0.2.md) · [html](EST-001_Estado_del_Proyecto_v0.2.html) |
| **DT-FW-001** — Firmware y algoritmos | 0.2 | Versión 2 del programa: los 6 algoritmos, rutas web, carga y pruebas | Para revisión | [md](DT-FW-001_Firmware_y_Algoritmos_v0.2.md) · [html](DT-FW-001_Firmware_y_Algoritmos_v0.2.html) |
| **DE-001** — Diagrama eléctrico | 0.2 | Esquema, conexiones, cálculos y seguridad | Preliminar | [md](DE-001_Diagrama_Electrico_v0.2.md) · [html](DE-001_Diagrama_Electrico_v0.2.html) |
| **MEC-001** — Piezas impresas en 3D | 0.1 | Medidas, parámetros de impresión y versiones | Para revisión | [md](MEC-001_Piezas_3D_v0.1.md) · [html](MEC-001_Piezas_3D_v0.1.html) |
| **SIM-001** — Medidor virtual | Ver carpeta | Simulación en CoppeliaSim con la página web | Reproduce la versión 1 del programa | En `CoppeliaSim/` |

## Reglas de versionado

- Nombre: `CÓDIGO_Titulo_vX.Y`, siempre en `.md` y `.html` con el mismo contenido.
- Cada cambio crea una versión nueva. Las anteriores se conservan sin modificar.
- Y sube con cada revisión; X sube cuando el usuario aprueba una versión completa.
