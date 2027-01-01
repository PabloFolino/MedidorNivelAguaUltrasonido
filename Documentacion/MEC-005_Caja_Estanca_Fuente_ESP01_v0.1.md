# Medidor de nivel de agua — MEC-005 — Caja estanca para la fuente de 220 V y el ESP-01 — v0.1

## Control documental

| Campo | Valor |
|---|---|
| Documento | MEC-005 |
| Versión | v0.1 (primera versión). Modelo `CajaFuente_ver1`, para el tanque chico |
| Fecha | 01/01/2027 |
| Estado | **Preliminar: falta medir la fuente y la inclinación de la tapa (§2)** |
| Origen | Pedidos del usuario del 31/12/2026 y del 01/01/2027 |
| Qué no se verificó | **No se imprimió ni se probó.** No se pudo abrir la página de Mercado Libre: las medidas de la fuente son de otro vendedor, que la publica con el mismo título. El `.3dm` se comprobó con la biblioteca oficial de Rhino, no con el programa |

**Supuesto:** la caja va sobre la tapa del tanque, en línea con las otras dos.

## 1. Diseño

![Las tres cajas sobre la tapa, en corte](Images/MEC-005_Alineacion_v0.1.png)

| Pedido | Cómo se resolvió |
|---|---|
| Caño y 220 V en caras opuestas | El caño entra por un extremo y el cable de 220 V por el otro |
| Caño de 16,5 mm horizontal | Su centro queda a 28 mm del disco central de la tapa, igual que en `CajaJSN_ver2` |
| Fuente sin agujeros para tornillos | Cuatro esquinas la encierran a lo largo y a lo ancho, y un precinto plástico la sujeta hacia abajo |
| ESP-01 sin agujeros para tornillos | Cuatro esquinas y dos trabas flexibles, que entran a presión |
| Doblado y salida de los cables | Cada cable tiene su recorrido y su lugar para doblarse (§3) |
| Inclinación de la tapa | La lleva una **cuña** separada. Si cambia la medida, se reimprime solo la cuña |

**La fuente no lleva trabas como las del ESP-01** porque tiene componentes y soldaduras casi hasta el borde, y una traba los apretaría. El precinto apoya en el transformador y se ajusta a la altura real.

![Trabas y esquinas de las dos bandejas](Images/MEC-005_Trabas_v0.1.png)

![Conjunto](Images/MEC-005_Conjunto_v0.1.png)

![Despiece](Images/MEC-005_Despiece_v0.1.png)

### Medidas (mm)

| Medida | Valor |
|---|---|
| Base | 132 × 108 × 47 |
| Alto con la tapa | 51, más la cuña: de 5 a 32 |
| Interior | 101 × 66 × 44: 42 para el ESP-01, 3 de tabique y 56 para los 220 V |
| Boca del caño | 16,8 de diámetro y 18 de profundidad |
| Largo del caño | **66**, con 18 metidos en cada boca. Quedan 30 a la vista |
| Agujero del prensacables | 15,5, para un PG9 |
| Del centro de la tapa a la punta de la boca | 84 |
| Tornillos de la cuña | 4 M5, a 148 y 197 del centro. La rosca está a unos 237 |

## 2. Medir antes de imprimir

| Medida | Valor usado | Origen |
|---|---|---|
| **Fuente: largo × ancho con las patitas × alto** | **24,8 × 18,8 × 14** | [Vendedor con el mismo título](https://candy-ho.com/producto/fuente-switching-ac-220v-salida-dc-3-3v-1000ma-1a-ac-dc/) |
| Fuente: ancho sin las patitas | 15 | Estimado de la foto de ese vendedor |
| **Caída de la tapa a 15 cm del centro** | **10** | Estimada de las fotos, igual que en MEC-004 |
| **Cable de 220 V** | Redondo, de 4 a 8 | Supuesto. Un cable chato no sella en el prensacables |
| Bornera de 3 polos | 30 × 20 × 15 | Supuesta |
| ESP-01 | 24,8 × 14,3, placa de 1 | Medidas habituales del módulo |

Si la fuente mide distinto, cambia solo `Bandeja_Fuente`. Si cambia la caída de la tapa, cambia solo la cuña. Las medidas están en las primeras líneas de `caja_fuente_ver1.py`.

**Conviene imprimir primero las dos bandejas:** son chicas y sirven para probar cómo entran la fuente y el ESP-01.

## 3. Cables

![Vista desde arriba, sin la tapa](Images/MEC-005_Planta_v0.1.png)

| Cable | Recorrido |
|---|---|
| 220 V | Entra derecho por el prensacables. Quedan unos 13 mm sin vaina para abrir los dos conductores hasta la bornera |
| Vivo | Polo 1, fusible del otro lado hasta el polo 2, y de ahí a AC1 |
| Neutro | Polo 3, y del otro lado a AC2 |
| 3,3 V y GND | Salen por la otra punta de la fuente y cruzan el tabique **por arriba**, por la única abertura |
| Cables del sensor | Entran por el caño, se sujetan con un precinto y suben con una curva amplia hasta los pines |

El ESP-01 va **con los pines hacia arriba**. Así se ven los nombres de los pines y se lo puede desenchufar para programarlo.

Entre los cables de 220 V y los de 3,3 V quedan 6 mm en el punto más cercano, al lado de la fuente, y más de 27 hasta el ESP-01.

## 4. Seguridad con 220 V

- **Cortar la térmica antes de abrir la caja**, y comprobar que no haya tensión.
- Alimentarla desde un circuito con **disyuntor diferencial**.
- Poner un **fusible de 500 mA, lento, de 250 V**, cubierto con espagueti aislante.
- Cubrir con termocontraíble las soldaduras de AC1 y AC2.
- **No tocar los 3,3 V ni el sensor con la fuente conectada.** No hay datos del fabricante sobre la aislación. Tratarla como no aislada hasta confirmarlo.
- Afuera, dejar que el cable baje antes de subir al prensacables, para que el agua gotee y no entre.
- El tabique separa los 220 V de los 3,3 V. No pasar otros cables por ahí.
- Probar la caja cerrada y sellada **bajo el agua y sin nada eléctrico adentro** antes de usarla.

## 5. Probar el sensor con 3,3 V antes de imprimir

El JSN-SR04T figura como apto de 3,0 a 5,5 V, pero [Proto Supplies](https://protosupplies.com/product/jsn-sr04t-v3-0-waterproof-ultrasonic-range-finder/) lo probó con 3,3 V, informa que funciona de manera irregular y recomienda 5 V.

| Resultado de la prueba | Qué hacer |
|---|---|
| Mide bien con 3,3 V | Conectar Echo **directo** a RX, sin las resistencias de 2,7 y 4,7 kΩ. Con ellas la señal quedaría demasiado baja |
| Falla o no lee | Usar una fuente de 220 V a **5 V**, el regulador AMS1117 para el ESP-01 y las dos resistencias, como en DE-001 |

Para el segundo caso, la bandeja del ESP-01 tiene lugar y ranuras libres para el regulador y las resistencias. Puede hacer falta rehacer `Bandeja_Fuente` con las medidas de la fuente de 5 V.

Para la prueba, usar una fuente de 3,3 V de laboratorio o el regulador que ya existe, **no la de 220 V suelta sobre la mesa**.

## 6. Archivos de `Modelos3D/`

| Archivo | Uso |
|---|---|
| `CajaFuente_ver1.3dm` | Rhinoceros: conjunto en milímetros, con una capa por pieza. Las capas `Ref_` son solo de referencia |
| `CajaFuente_ver1.step` | Copia de respaldo |
| `CajaFuente_ver1_Bandeja_Fuente.stl`, `_Bandeja_ESP01.stl` | **Imprimir primero** |
| `CajaFuente_ver1_Base.stl`, `_Tapa.stl`, `_Junta.stl` | Caja |
| `CajaFuente_ver1_Cuna.stl` | Cuña. **Imprimir después de medir la tapa** |
| `caja_fuente_ver1.py` | Medidas y construcción |

## 7. Impresión

| Parámetro | Piezas rígidas | Junta |
|---|---|---|
| Material | **ASA o PETG, no PLA:** se ablanda al sol. De ser posible, un filamento con retardante de llama (V-0) para las bandejas y la base | TPU 95A o más blando |
| Altura de capa | 0,2 mm | 0,2 mm |
| Perímetros | 4 o más | 2 o más |
| Relleno | 30 % o más; bandejas al 100 % | 100 % |

Los STL ya vienen en posición, sin soportes interiores. Los agujeros del caño y del prensacables tienen el techo en arco.

## 8. Materiales

| Cantidad | Elemento |
|---|---|
| 8 | Tornillos M3 × 12 inoxidables para la tapa |
| 4 | Tornillos M3 × 6 para las bandejas |
| 4 | Tornillos M4 × 12 inoxidables con arandela, de la caja a la cuña |
| 4 | Tornillos M5 × 25 inoxidables con tuerca autofrenante, arandela y arandela de goma, de la cuña a la tapa del tanque |
| 1 | Prensacables PG9 con tuerca |
| 1 | Bornera de 3 polos |
| 1 | Fusible de 500 mA lento, 250 V, con patas |
| 4 o más | Precintos de 2,5 a 3,6 mm |
| 66 mm | Caño de 16,5 mm |
| — | Silicona neutra, espagueti y termocontraíble |

## 9. Armado

1. Con la tapa del tanque sobre la mesa, presentar las tres cajas y los dos caños. **Perforar recién después.**
2. Fijar la cuña con los 4 M5 y silicona alrededor de cada tornillo. Las cabezas quedan tapadas por la caja. No tapar la ranura de desagote.
3. Atornillar la caja a la cuña con los 4 M4.
4. Soldar los cables a la fuente y probarla antes de montarla.
5. Encajar la fuente en su bandeja y ajustar el precinto **sin forzar el transformador**. Sujetar la bornera con el otro.
6. Presionar el ESP-01 en su bandeja, con los pines hacia arriba y la antena hacia la pared.
7. Atornillar las bandejas, pasar el cable por el prensacables y conectar.
8. Sellar el caño por fuera y también **por dentro, alrededor de los cables**, para que no pase humedad entre cajas.
9. Poner la junta y la tapa, y ajustar los tornillos en cruz.

## 10. Comprobaciones hechas sobre el modelo

| Comprobación | Resultado |
|---|---|
| Sólidos del `.3dm` | 21 de 21 válidos y cerrados |
| STL | 6 de 6 cerrados |
| Choques entre piezas | Ninguno, salvo la junta, que se comprime a propósito, y las trabas del ESP-01, que aprietan 0,1 mm |
| Cavidad con las dos entradas tapadas y la tapa puesta | Cerrada, sin otra salida |
| Agujeros de las bandejas | No atraviesan el piso |
| Cabezas de los M5 | Por debajo de la cara de la cuña, sin tocar la caja |
