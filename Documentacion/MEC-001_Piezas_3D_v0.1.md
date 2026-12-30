# Medidor de nivel de agua — MEC-001 — Piezas impresas en 3D — v0.1

## Control documental

| Campo | Valor |
|---|---|
| Documento | MEC-001 |
| Versión | v0.1 (primera versión) |
| Fecha | 26/12/2026 |
| Estado | Para revisión del usuario |
| Origen | Medidas calculadas a partir de los STL; parámetros leídos de los G-code de `Modelos3D/` |

## 1. Piezas de la versión 7

Es la última versión del diseño (agosto de 2025). La caja es redonda, con dos piezas.

### Base

![Base, vista desde arriba y desde abajo](Images/MEC-001_Base_ver7_v0.1.png)

Tiene dos aberturas circulares para los transductores del HC-SR04, dos orejas con agujero para fijarla, un tabique interior, un orificio lateral y cuatro puntos de fijación para la tapa. El uso del tabique y del orificio (separar placas y pasar el cable) es una interpretación de la forma.

### Tapa

![Tapa, vista desde arriba y desde abajo](Images/MEC-001_Tapa_ver7_v0.1.png)

Disco con cuatro agujeros que coinciden con la base.

## 2. Medidas y versiones con STL

| Pieza | Archivo | Medidas (mm) | Volumen del modelo |
|---|---|---|---|
| Base v7 | `HC-SR04_ver7_ala_Base.stl` | 86,9 × 120,0 × 27,0 | 57,5 cm³ |
| Tapa v7 | `HC-SR04_ver7_ala_Tapa.stl` | 86,9 × 86,9 × 5,5 | 23,7 cm³ |
| Base v6 | `HC-SR04_ver6_ala_BASE.stl` | 86,9 × 120,0 × 27,0 | 58,3 cm³ |
| Tapa v6 | `HC-SR04_ver6_ala_TAPA.stl` | 86,9 × 86,9 × 5,5 | 23,8 cm³ |
| Cubo de prueba | `Cubo2x2.stl` | 20 × 20 × 20 | 8,0 cm³ |

## 3. Parámetros de impresión (PrusaSlicer 2.7.4)

| Parámetro | Base v7 | Tapa v7 | Base v6 | Tapa v6 |
|---|---|---|---|---|
| Material | PLA | PLA | PLA | PLA |
| Boquilla | 0,4 mm | 0,4 mm | 0,4 mm | 0,4 mm |
| Altura de capa | 0,38 mm | 0,38 mm | 0,30 mm | 0,30 mm |
| Primera capa | 0,40 mm | 0,40 mm | 0,35 mm | 0,35 mm |
| Perímetros | 3 | 3 | 3 | 3 |
| Relleno | 20 %, estrellas | 20 %, estrellas | 20 %, estrellas | 20 %, estrellas |
| Temperatura | 200 °C | 200 °C | 210 °C | 210 °C |
| Cama | 65 °C | 65 °C | 65 °C | 65 °C |
| Soportes | Sí | No | Sí | No |
| Filamento | 13,9 m (33,4 cm³) | 5,2 m (12,5 cm³) | 17,1 m (41,0 cm³) | 5,9 m (14,3 cm³) |
| Tiempo estimado | 3 h 0 min | 1 h 20 min | 3 h 20 min | 1 h 21 min |

En total, la versión 7 lleva **unas 4 h 20 min y 19,1 m de filamento**.

En los G-code de la versión 7 la primera capa empieza a Z = 1,4 mm, aunque mide 0,4 mm: hay **1 mm de corrimiento en Z**. En los de la versión 6 empieza a 0,35 mm. Parece un ajuste del perfil «3D_Home_RED_Z_4» para esa impresora. En otra impresora hay que generar el G-code de nuevo desde el STL.

## 4. Archivos de `Modelos3D/`

| Archivos | Qué son |
|---|---|
| `HC-SR04.3dm` y `_ver2` a `_ver5`, `_ver55_ala` | Diseños anteriores, en Rhino |
| `_ver6_ala*` y `_ver7_ala*` | Versiones con orejas de fijación, enteras y separadas en base y tapa |
| `*.3dmbak` | Copias de respaldo automáticas de Rhino |
| `Cubo2x2.stl`, `Cubo2x2.gcode` y `Ultrsonido.3dm` | Cubo de prueba y otro modelo de Rhino. **Están en GitHub, pero no en la carpeta local** |

## 5. A tener en cuenta

- El PLA se ablanda cerca de los 60 °C. Si la caja recibe sol directo, conviene PETG o ASA.
- La base no tiene junta: no se puede considerar estanca.
