# Medidor de nivel de agua — MEC-002 — Caja estanca para la placa JSN-SR04T — v0.2

## Control documental

| Campo | Valor |
|---|---|
| Documento | MEC-002 |
| Versión | v0.2 (la v0.1 se conserva). Modelo `CajaJSN_ver2`, para el tanque chico |
| Fecha | 01/01/2027 |
| Estado | Para revisión del usuario |
| Origen | Pedidos, fotos y `CajaJSN_ver1.3dm` del usuario del 01/01/2027 |
| Cambios | Base nueva: entra la ficha del sensor debajo de la placa y queda incluido el suplemento de 8 mm. **La tapa y la junta no cambian** |
| Qué no se verificó | **No se imprimió ni se probó.** El largo de la ficha, la curva del cable y el alto de la bobina se midieron sobre las fotos (§2). El `.3dm` se comprobó con la biblioteca oficial de Rhino, no con el programa |

**Error de la v0.1:** los separadores de 15 mm no contemplaban la ficha moldeada del cable, que necesita unos 39 mm con el cable doblado.

## 1. Diseño

![Corte: la ficha y el cable entran debajo de la placa](Images/MEC-002_Corte_v0.2.png)

| Pedido | Cómo se resolvió |
|---|---|
| Que entre el conector de abajo | Separadores de **41 mm** (eran de 15): 27 de ficha, 12 de cable doblado y 2 libres |
| No doblar el cable más que en la foto | Todo el recorrido hasta el caño tiene curvas de 10,5 mm de radio, la de la foto |
| Incluir el suplemento de 8 mm | La base tiene el mismo contorno, 110 × 94 mm. **El suplemento suelto ya no se usa** |
| Mantener el caño horizontal | Centro del caño a **28 mm** de la superficie de apoyo: los 20 de la versión 1 más los 8 |
| Dejar la tapa igual | Mismos 6 tornillos, misma ranura y mismo encastre. Sirven la tapa y la junta ya impresas |

**La caja queda más alta:** 66 mm cerrada, contra 49 de la versión 1 con el suplemento. Subir solo los separadores no alcanzaba, porque la bobina chocaba con la tapa.

![Conjunto](Images/MEC-002_Conjunto_v0.2.png)

![Despiece](Images/MEC-002_Despiece_v0.2.png)

![Vista desde arriba, sin tapa. A la izquierda entra el cable del sensor; a la derecha sale el cable al ESP](Images/MEC-002_Planta_v0.2.png)

### Medidas (mm)

| Medida | Versión 1 | Versión 2 |
|---|---|---|
| Base | 108 × 90 × 37 | **110 × 94 × 62** |
| Alto con la tapa | 41 | **66** |
| Interior | 66 × 50 × 34 | 66 × 50 × **59** |
| Separadores de la placa | 15 | **41**, unidos a la pared con un nervio |
| Centro del caño, desde el apoyo | 20 | **28** |
| Tornillos de fijación, entre centros | 38 × 76,4, agujeros de 5 | 38 × 76,4, agujeros de **5,5** |
| Paso para los cables | 13 | **14** |
| Bocas: diámetro, profundidad y posición a lo largo | 16,8 × 18 | Igual: sirve el caño de 86 mm de MEC-004 |

La placa se corrió 8,5 mm hacia la salida, para dar lugar a la curva del cable.

## 2. Medidas a comprobar antes de imprimir

| Medida | Valor usado | Margen |
|---|---|---|
| **De la placa al punto más bajo del cable doblado** | **39** | 2 mm |
| **Alto de la bobina metálica, desde la placa** | **13** | 3,4 mm hasta la tapa |
| Entre centros de los agujeros de la placa | 36,0 × 24,3 | Unos 0,5 mm. Las fotos nuevas dan lo mismo |
| Ficha de 4 pines, de 14 mm | Supuesta | 6 mm hasta la pared, para doblar los cables |

Si alguna cambia, se corrige en las primeras líneas de `caja_jsn_ver2.py` y la altura se recalcula sola.

## 3. Archivos

En `Modelos3D/Caja de la electrónica del sensor JSN-SR04T/`:

| Archivo | Uso |
|---|---|
| `CajaJSN_ver2.3dm` | Rhinoceros: conjunto en milímetros, con una capa por pieza. Las capas `Ref_` son solo de referencia |
| `CajaJSN_ver2.step` | Copia de respaldo |
| `CajaJSN_ver2_Base.stl` | **Lo único que hay que imprimir** |
| `CajaJSN_ver1_Tapa.stl`, `CajaJSN_ver1_Junta.stl` | Los de la versión 1, sin cambios |
| `caja_jsn_ver2.py` | Medidas y construcción |

## 4. Impresión

PETG o ASA, capa de 0,2 mm, 4 perímetros o más y relleno de 30 % o más. Se imprime apoyada en la base, sin soportes interiores. Las bocas tienen el techo en arco de 16,8 mm.

## 5. Materiales

| Cantidad | Elemento |
|---|---|
| 6 | Tornillos M3 × 12 inoxidables para la tapa: los mismos |
| 2 a 4 | Tornillos autorroscantes de 2 × 6 mm para la placa |
| 4 | Tornillos **M5 × 25** inoxidables para fijar la caja, con tuerca autofrenante, arandela y arandela de goma. Eran de 30 con el suplemento suelto |
| — | Silicona neutra |

## 6. Armado

1. Fijar la base a la tapa del tanque con un cordón de silicona alrededor del agujero central y de los tornillos.
2. Pasar el cable del sensor por el caño y la boca, con la placa afuera. La ficha mide unos 12 mm en diagonal: **comprobar antes que pase por el caño**.
3. Enchufar la ficha debajo de la placa y bajar todo junto, acomodando el cable en el fondo y hacia la boca de entrada.
4. Atornillar la placa, con los componentes hacia arriba y los 4 pines hacia la salida. Alcanzan los 2 agujeros del lado del logo.
5. Conectar Vcc, Trig, Echo y Gnd.
6. Sellar los caños por fuera y **también por dentro, alrededor de cada cable**.
7. Poner la junta y la tapa, y ajustar los tornillos en cruz.

A esta caja entran solo 5 V; **no poner 220 V adentro**.

## 7. Comprobaciones hechas sobre el modelo

| Comprobación | Resultado |
|---|---|
| Tapa y junta comparadas con las de la versión 1 | Idénticas |
| Choques entre piezas, ficha y cable incluidos | Ninguno, salvo la junta, que se comprime a propósito |
| Lugar libre | 2 mm debajo del cable y 3 mm entre la bobina y el borde interior de la tapa |
| Tornillos de fijación | Con lugar para la cabeza y el destornillador |
| Sólidos del `.3dm`, releído del archivo | 9 de 9 válidos y cerrados |
| STL de la base | Cerrado |
| Cavidad con las bocas tapadas y la tapa puesta | Cerrada, sin otra salida |
| Volumen de la base | 130 cm³ (maciza) |
