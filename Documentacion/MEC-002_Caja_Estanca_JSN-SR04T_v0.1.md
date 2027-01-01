# Medidor de nivel de agua — MEC-002 — Caja estanca para la placa JSN-SR04T — v0.1

## Control documental

| Campo | Valor |
|---|---|
| Documento | MEC-002 |
| Versión | v0.1 (primera versión) |
| Fecha | 30/12/2026 |
| Estado | Para revisión del usuario |
| Origen | Pedido y fotos del usuario del 30/12/2026; medidas publicadas de la placa |
| Qué no se verificó | **No se imprimió ni se probó con agua.** La posición de los agujeros de la placa se estimó de las fotos (§2). El archivo `.3dm` se comprobó con la biblioteca oficial de Rhino, no con el programa |

## 1. Diseño

![Despiece: base, placa, junta y tapa](Images/MEC-002_Despiece_v0.1.png)

| Pedido | Cómo se resolvió |
|---|---|
| Caja estanca | Junta en una ranura continua y tapa con 6 tornillos, todos por fuera de la junta y en agujeros ciegos |
| Atornillable de costado, 2 tornillos como mínimo | Una oreja en cada costado, con 2 agujeros de 5 mm cada una: 4 en total |
| Entrada y salida para caño de 16,5 mm | Dos bocas de 16,8 mm (0,3 mm de juego) y 18 mm de profundidad, con tope interior |
| Orificios en caras opuestas | Las dos bocas están enfrentadas, sobre el mismo eje |
| Compatible con Rhinoceros | Archivo `.3dm` con sólidos editables, en formato Rhino 5, el mismo de las piezas anteriores |

![Corte por el eje de los caños](Images/MEC-002_Corte_v0.1.png)

![Vista desde arriba, sin tapa. A la izquierda entra el cable del sensor; a la derecha sale el cable al ESP](Images/MEC-002_Planta_v0.1.png)

### Medidas de la caja (mm)

| Medida | Valor |
|---|---|
| Total de la base, con orejas y bocas | 108 × 90 × 37 |
| Alto con la tapa | 41 |
| Interior | 66 × 50 × 34 |
| Paredes y piso / tapa | 3 / 4 |
| Agujeros de fijación, entre centros | 38 × 76,4 |
| Centro de los caños, desde la superficie de apoyo | 20 |
| Paso libre para los cables, en el tope de cada boca | 13 de diámetro |
| Ranura de la junta | 3,6 de ancho × 2,2 de profundidad |

## 2. Medidas a comprobar antes de imprimir

| Medida | Valor usado | De dónde sale |
|---|---|---|
| Placa | 41 × 28,5 | Publicado: 41 × 28 × 20, con agujeros M3 ([Proto Supplies](https://protosupplies.com/product/jsn-sr04t-v3-0-waterproof-ultrasonic-range-finder/)). El ancho se ajustó con las fotos |
| **Entre centros de los agujeros de la placa** | **36,0 × 24,3** | **Estimado de las fotos** |
| Alto de los componentes | 12 | Estimado: quedan 5 mm libres hasta la tapa |
| Diámetro exterior del caño | 16,5 | Pedido del usuario |

Los tornillos de 2 mm en agujeros de 3 mm admiten unos 0,5 mm de diferencia. Si alguna medida cambia, se corrige en las primeras líneas de `caja_jsn_ver1.py` o directamente en Rhino.

## 3. Archivos de `Modelos3D/`

| Archivo | Uso |
|---|---|
| `CajaJSN_ver1.3dm` | Rhinoceros: conjunto armado, en milímetros, con una capa por pieza. Las capas `Ref_` (placa y caños) son solo de referencia y no se imprimen |
| `CajaJSN_ver1.step` | Copia de respaldo en formato STEP, que Rhino también abre |
| `CajaJSN_ver1_Base.stl`, `_Tapa.stl`, `_Junta.stl` | Para el laminador, ya apoyados en la posición de impresión |
| `caja_jsn_ver1.py` | Medidas y construcción del modelo |

## 4. Impresión

| Parámetro | Base y tapa | Junta |
|---|---|---|
| Material | **PETG o ASA.** El PLA se ablanda con el sol | TPU 95A o más blando |
| Altura de capa | 0,2 mm | 0,2 mm |
| Perímetros | 4 o más: de ellos depende que no pase agua | 2 o más |
| Relleno | 30 % o más | 100 % |
| Soportes | No hacen falta en el interior; los techos de las bocas son arcos de 16,8 mm | No |

En lugar de la junta impresa se puede usar **cordón de silicona de 3 mm**, unos 25 cm, con las puntas pegadas en un tramo recto.

## 5. Materiales

| Cantidad | Elemento |
|---|---|
| 6 | Tornillos M3 × 12 inoxidables, con arandela, para la tapa. Roscan en el plástico. Si se va a abrir seguido, agrandar los agujeros a 4 mm y poner insertos |
| 2 a 4 | Tornillos autorroscantes de 2 × 6 mm para la placa |
| 2 a 4 | Tornillos de hasta 5 mm para fijar la caja |
| — | Sellador de silicona neutra. La ácida, con olor a vinagre, puede corroer la placa |

## 6. Armado

1. Pasar los cables por los caños y las bocas antes de conectarlos. La cápsula del sensor (21,5 mm) no pasa por el caño: tiene que entrar **la punta del conector**.
2. Enchufar el cable del sensor en el conector blanco, en la cara de atrás de la placa.
3. Apoyar la placa con los componentes hacia arriba y **los 4 pines hacia la salida**. Atornillar al menos los 2 agujeros del lado del logo. Los otros 2 quedan junto a los capacitores y la bobina, y son opcionales.
4. Conectar los 4 cables: Vcc, Trig, Echo y Gnd.
5. Meter los caños hasta el tope con silicona, y completar el chaflán exterior con un cordón.
6. **Sellar con silicona el interior de cada caño, alrededor del cable.** Si no, el agua o la humedad entran por dentro del caño aunque la caja esté cerrada.
7. Poner la junta y la tapa, y ajustar los tornillos en cruz, sin forzar.
8. Antes de instalar, probar la caja cerrada **sin la placa** y con un papel seco adentro, 30 minutos bajo el agua.

Instalar la caja con los caños horizontales o con el cable formando una curva hacia abajo, para que el agua gotee antes de llegar. A esta caja entran solo 5 V; **no poner 220 V adentro**.

## 7. Comprobaciones hechas sobre el modelo

| Comprobación | Resultado |
|---|---|
| Sólidos del `.3dm`, releído del archivo | 6 de 6 válidos, cerrados y con las caras hacia afuera |
| STL | 3 de 3 cerrados |
| Choques entre piezas | Ninguno, salvo la junta, que se comprime 0,7 mm (24 %) a propósito |
| Cavidad con las bocas tapadas y la tapa puesta | Cerrada, sin otra salida |
| Volumen de material | Base 88 cm³, tapa 22 cm³, junta 2 cm³ (macizos) |
