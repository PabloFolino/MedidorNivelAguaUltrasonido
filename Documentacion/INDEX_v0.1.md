# Medidor de nivel de agua — Índice de documentación — v0.1

## Control documental

| Campo | Valor |
|---|---|
| Documento | INDEX |
| Versión | v0.1 (primera versión) |
| Fecha | 26/12/2026 |
| Contenido | La última versión de cada documento |
| Manifiesto asociado | `MANIFEST_SHA256_v0.1.json` (huella SHA-256 de cada archivo) |
| Se actualiza | Cuando cambia un documento, creando `INDEX_v0.2`, sin sobrescribir |

## Documentos

| Documento | Versión | Qué es | Estado | Archivos |
|---|---|---|---|---|
| **EST-001** — Estado del proyecto y próximos pasos | 0.1 | Situación de cada componente, 17 hallazgos por gravedad, datos a confirmar y plan | Para revisión | [md](EST-001_Estado_del_Proyecto_v0.1.md) · [html](EST-001_Estado_del_Proyecto_v0.1.html) |
| **DT-FW-001** — Firmware y algoritmos | 0.1 | Medición, porcentaje, configuración y red, con diagramas y ejemplos; rutas web; carga del programa | Para revisión | [md](DT-FW-001_Firmware_y_Algoritmos_v0.1.md) · [html](DT-FW-001_Firmware_y_Algoritmos_v0.1.html) |
| **DE-001** — Diagrama eléctrico | 0.1 | Esquema, conexiones, cálculos y seguridad | Preliminar, con 3 supuestos | [md](DE-001_Diagrama_Electrico_v0.1.md) · [html](DE-001_Diagrama_Electrico_v0.1.html) |
| **MEC-001** — Piezas impresas en 3D | 0.1 | Medidas, parámetros de impresión y versiones | Para revisión | [md](MEC-001_Piezas_3D_v0.1.md) · [html](MEC-001_Piezas_3D_v0.1.html) |

Conviene empezar por **EST-001**. Los dibujos están en `Images/`; los .html ya los llevan incluidos y se pueden enviar sueltos.

## Reglas de versionado

- Nombre: `CÓDIGO_Titulo_vX.Y`, siempre en `.md` y `.html` con el mismo contenido.
- Cada cambio crea una versión nueva. Las anteriores se conservan sin modificar.
- Y sube con cada revisión; X sube cuando el usuario aprueba una versión completa (la primera sería la v1.0).
