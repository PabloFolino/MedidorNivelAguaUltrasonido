# Medidor de nivel de agua — MEC-004 — Cápsula del sensor para la tapa inclinada del tanque chico — v0.1

## Control documental

| Campo | Valor |
|---|---|
| Documento | MEC-004 |
| Versión | v0.1 (primera versión; §3 corregido el mismo día con el efecto de la rosca). Modelos `ver1.1`, a partir de `CapsulaSensor_ver1` (MEC-003 v0.1) |
| Fecha | 31/12/2026 |
| Estado | **Preliminar: falta medir la inclinación de la tapa (§2)** |
| Origen | Pedido, medidas y fotos del usuario del 31/12/2026 |
| Qué no se verificó | **No se imprimió ni se probó.** La inclinación, el disco central, las nervaduras y el espesor de la tapa se estimaron de las fotos. El `.3dm` se comprobó con la biblioteca oficial de Rhino, no con el programa |

Es para el tanque de 71 cm de diámetro, **sin corneta**. La cápsula con corneta de los Affinity (MEC-003 v0.2) es otra pieza.

## 1. Diseño

![Corte por el centro de la tapa](Images/MEC-004_Alineacion_v0.1.png)

| Pedido | Cómo se resolvió |
|---|---|
| Tener en cuenta la inclinación de la tapa | La base copia por debajo la forma de la tapa. **El sensor queda vertical** y la campana, a nivel |
| Caño de 16,5 mm horizontal hasta la caja de la placa | Las dos bocas quedan enfrentadas y a la misma altura: 38 mm sobre el disco central |
| No tocar la rosca | Sensor a **15 cm del centro**. El tornillo más cercano a la rosca queda a unos 4 cm de ella |
| Lejos del centro | 15 cm está entre las mejores posiciones de las que entran con esta tapa, aunque la rosca deja un riesgo (§3) |

![Conjunto en la tapa](Images/MEC-004_Conjunto_v0.1.png)

**Hace falta un suplemento de 8 mm debajo de la caja de la placa.** Tan cerca del centro, la tapa baja poco y la cápsula queda más alta que la caja. La placa de 8 mm iguala las alturas y no hay que volver a imprimir la caja. Además, si esta tapa es la que tiene el agujero en el centro, lo cubre.

![Corte de la cápsula](Images/MEC-004_Corte_v0.1.png)

![Despiece](Images/MEC-004_Despiece_v0.1.png)

### Medidas (mm)

| Medida | Valor |
|---|---|
| Del centro de la tapa al centro del sensor | **150** |
| Agujero para el sensor | **38 de diámetro**, perforado perpendicular a la tapa |
| Tornillos de la cápsula | 4 M5, en agujeros de 5,5. Se marcan con la junta |
| Tornillos de la caja y el suplemento | 4 M5, los de la caja: 38 × 76,4 entre centros |
| Largo del caño | **86**, con 18 metidos en cada boca. Quedan 50 a la vista |
| Alto de la cápsula sobre el disco central | 49 |
| Cara del sensor, por debajo del disco central | 15,6 |

![Vista desde arriba: la cápsula va en el medio de dos nervaduras](Images/MEC-004_Planta_v0.1.png)

La otra boca de la caja queda libre, enfrentada, para el caño de la futura caja de la fuente y el ESP.

## 2. Medir antes de imprimir

**La inclinación sale de una sola medida.** Apoyar una regla sobre el disco central, que sobresalga hacia afuera, y medir la separación vertical entre la regla y la tapa **a 15 cm del centro**, en el medio de dos nervaduras. El modelo supone **10 mm** (14°).

| Medida | Valor usado | Origen |
|---|---|---|
| **Separación a 15 cm del centro** | **10** | **Estimada de las fotos: puede variar unos 3 mm** |
| Radio del disco central plano | 110 | Estimado de las fotos |
| Espesor de la tapa | 5 | Supuesto. Solo cambia el largo de los tornillos |
| Diámetro de la tapa / rosca | 530 / 475 | Usuario |
| Sensor | 25 de borde, 21,5 × 19 de cuerpo | [Proto Supplies](https://protosupplies.com/product/jsn-sr04t-v3-0-waterproof-ultrasonic-range-finder/) |

Con la medida real cambian **la base, la prensa y un poco la junta de la tapa**. La campana, su junta, el suplemento y el probador ya se pueden imprimir.

## 3. Por qué a 15 cm del centro

El informe ACU-001 recomienda 22 cm, pero ahí el agujero tocaría la rosca. Con las tuercas y la base, lo máximo que entra es 18,5 cm. Se calculó el rebote más fuerte de la pared con el programa del informe, para un tanque de 71 cm con tapa plana y **sin el aro de la rosca**:

| Distancia al centro | Rebote de la pared | ¿Lo detectaría el módulo? (umbral estimado: −24 dB) |
|---|---|---|
| 22 cm | −31 dB | No, pero toca la rosca |
| 18,5 cm | −22,6 dB | **Probablemente sí** |
| 17 cm | −25,2 dB | En el límite |
| 16 cm | −25,7 dB | En el límite |
| **15 cm** | **−27,9 dB** | **No, si no estuviera la rosca** |
| 13 cm | −23,5 dB | **Probablemente sí** |

**La rosca empeora el resultado.** Forma un aro que baja alrededor del sensor. Con el aro incluido, a 15 cm el mayor eco falso queda **entre −16 y −21 dB**, según cuánto baje, o sea por encima del umbral estimado. Ninguna otra posición entre 8 y 18 cm es claramente mejor, y por eso se mantienen los 15.

- **Qué puede pasar:** que la lectura quede fija a unos 59 cm del sensor, cerca de 72 %, cuando el nivel baja de ahí.
- **Cómo comprobarlo:** probar el sensor en su lugar con el tanque por debajo de 70 %. Si marca la distancia real, no hay problema.
- **Si se clava:** la corneta de 10 cm **por encima** de la tapa, con 100 mm interiores y la boca al ras por dentro, deja el eco falso por debajo de −28 dB hasta los 90 cm, y más lejos no pasa del umbral. Necesita otra cápsula y un agujero más grande, todavía sin diseñar.

La inclinación de la tapa no está en ninguna de estas cuentas. Si el haz real del sensor es más angosto que el publicado, los rebotes de la pared también suben.

**Con el tanque lleno también queda poco margen.** Si los 28 cm al agua se midieron desde el disco central, desde la cara del sensor quedan unos 26,4, y el programa descarta todo lo que da menos de 25. Conviene volver a medir esa distancia desde la cara del sensor y cargarla en la configuración.

## 4. Archivos de `Modelos3D/`

| Archivo | Uso |
|---|---|
| `CapsulaSensor_ver1.1.3dm` | Rhinoceros: conjunto en milímetros, con una capa por pieza. Las capas `Ref_` son solo de referencia |
| `CapsulaSensor_ver1.1.step` | Copia de respaldo |
| `CapsulaSensor_ver1.1_Base.stl`, `_Prensa.stl` | **Imprimir después de medir** |
| `CapsulaSensor_ver1.1_Junta_Tanque.stl` | Junta contra la tapa, en plano. Sirve de plantilla. **Después de medir** |
| `CapsulaSensor_ver1.1_Campana.stl`, `_Junta.stl` | Campana y su junta |
| `CapsulaSensor_ver1.1_Suplemento.stl` | Placa de 8 mm para la caja MEC-002 |
| `CapsulaSensor_ver1.1_Probador.stl` | Prueba del sensor y del caño. Es el mismo de la versión 1 |
| `capsula_sensor_ver1_1.py` | Medidas y construcción. `CAIDA` es la separación medida con la regla |

La base, la prensa y la campana de `ver1.1` no se mezclan con las de `ver1` ni `ver2`.

## 5. Impresión

| Parámetro | Piezas rígidas | Juntas |
|---|---|---|
| Material | PETG o ASA. El PLA se ablanda cerca de los 55 a 60 °C, y la tapa es negra y está al sol | TPU 95A o más blando |
| Altura de capa | 0,2 mm | 0,2 mm |
| Perímetros | 5 o más | 2 o más |
| Relleno | 40 % o más | 100 % |
| Soportes | Solo en la base, debajo de las 4 orejas | No |

Los STL ya vienen en posición: base, campana y prensa van dadas vuelta.

## 6. Materiales

| Cantidad | Elemento |
|---|---|
| 4 | Tornillos M5 × 25 inoxidables para la cápsula, con tuerca autofrenante, arandela y arandela de goma |
| 4 | Tornillos M5 × 30 inoxidables para la caja y el suplemento, con lo mismo |
| 9 | Tornillos M3 × 12 inoxidables: 6 para la campana y 3 para la prensa |
| 86 mm | Caño de 16,5 mm |
| — | Silicona neutra, apta para agua potable en lo que da al interior |

## 7. Montaje

1. Sacar la tapa del tanque y trabajar sobre la mesa.
2. Marcar una línea desde el centro de la tapa, por el medio de dos nervaduras. Alinear con ella las bocas de la caja.
3. Marcar el centro del sensor a 15 cm sobre esa línea, medidos en horizontal (15,1 siguiendo la tapa).
4. Apoyar la junta con su agujero grande en ese centro y **las dos orejas más juntas hacia el centro de la tapa**. Marcar los 4 tornillos.
5. Perforar 38 mm para el sensor y 5,5 para los tornillos.
6. Colocar el sensor y la prensa en la base, con un cordón fino de silicona en el cono. La prensa apoya en el sensor y deja 1,5 mm de luz con la base.
7. Fijar la cápsula con su junta. **Presentar la caja, el suplemento y el caño antes de perforar para la caja.**
8. Sellar con silicona el suplemento contra la tapa, los tornillos y las puntas del caño, y también el interior del caño alrededor del cable.
9. Con el tanque armado, comprobar con un nivel que la campana quede horizontal.

## 8. Comprobaciones hechas sobre el modelo

| Comprobación | Resultado |
|---|---|
| Sólidos del `.3dm`, releído del archivo | 8 de 8 válidos y cerrados |
| STL | 7 de 7 cerrados |
| Choques entre piezas | Ninguno, salvo la junta de la campana, que se comprime a propósito |
| Lugar para la cabeza y la llave de los 4 tornillos | Libre |
| Cavidad, con el sensor, la junta y el caño sellados | Cerrada, sin otra salida |
