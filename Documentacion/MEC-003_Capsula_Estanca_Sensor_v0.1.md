# Medidor de nivel de agua — MEC-003 — Cápsula estanca para el sensor del JSN-SR04T — v0.1

## Control documental

| Campo | Valor |
|---|---|
| Documento | MEC-003 |
| Versión | v0.1 (primera versión) |
| Fecha | 31/12/2026 |
| Estado | Para revisión del usuario |
| Origen | Pedido del usuario del 31/12/2026 y medidas publicadas del sensor |
| Qué no se verificó | **No se imprimió ni se probó con agua ni con el sensor.** El archivo `.3dm` se comprobó con la biblioteca oficial de Rhino, no con el programa |

## 1. Diseño

![Despiece](Images/MEC-003_Despiece_v0.1.png)

| Pedido | Cómo se resolvió |
|---|---|
| Alojar el sensor de unos 23 × 19 mm | Asiento cónico que lo centra solo. Sirve si el borde mide entre 23 y 25 mm, y si el alto es de 18 a 21 mm |
| Caño de 16,5 mm | Boca lateral de 16,8 mm (0,3 mm de juego) y 18 mm de profundidad, con tope interior |
| Estanca | Campana de una sola pieza: arriba no hay uniones ni tornillos pasantes. La única unión está abajo, con junta y un faldón que hace gotear el agua afuera |
| Gruesa, para la intemperie | Paredes de 5 mm, techo de 6 y base de 10. La caja de la placa tiene 3 mm |
| 2 o 3 tornillos para fijarla al tanque | 3 orejas con agujero de 5,5 mm, para tornillos M5 |
| Impresora 3D y Rhinoceros | STL para imprimir y `.3dm` con sólidos editables, formato Rhino 5 |

![Corte por el eje del caño](Images/MEC-003_Corte_v0.1.png)

El cuello de la base atraviesa la tapa del tanque. Así, el sensor queda prácticamente al ras de la cara interior y emite sin obstáculos hacia el agua.

![Conjunto montado sobre la tapa](Images/MEC-003_Conjunto_v0.1.png)

### Medidas (mm)

| Medida | Valor |
|---|---|
| Alto sobre la tapa del tanque, con la junta | 54 |
| Diámetro de la campana / ancho total con orejas | 88 / 105 |
| **Agujero en la tapa del tanque** | **35 de diámetro** |
| **Agujeros de fijación** | **3 de 5,5, a 120°, sobre un círculo de 102 de diámetro** |
| Cuello que entra en el tanque | 34 de diámetro × 10 de largo |
| Alojamiento del sensor / ventana por donde emite | 25,6 / 21 de diámetro |
| Cara del sensor, desde la cara de arriba de la tapa | 4,6 hacia abajo, con un borde de 25 |
| Interior de la campana | 48 de diámetro × 36 de alto |
| Paso libre para el cable, en el tope del caño | 13 de diámetro |

![Base y prensa vistas desde arriba, sin la campana](Images/MEC-003_Planta_v0.1.png)

## 2. Medidas a comprobar antes de imprimir

La [hoja de datos](https://www.mikrocontroller.net/attachment/541933/JSN-SR04T-2.0.pdf) da solo el tamaño de la placa: **no trae las medidas del sensor**. Se usaron las que publica [Proto Supplies](https://protosupplies.com/product/jsn-sr04t-v3-0-waterproof-ultrasonic-range-finder/), que coinciden con las aproximadas del usuario.

| Medida | Valor usado | De dónde sale |
|---|---|---|
| Borde del sensor (diámetro mayor) | 25 | Proto Supplies |
| Cuerpo del sensor | 21,5 de diámetro × 19 de alto | Proto Supplies |
| Agujero que recomienda | 23 | Proto Supplies. Es el diámetro que indicó el usuario |
| Diámetro exterior del caño | 16,5 | Usuario |
| Espesor de la tapa del tanque | 5 | **Supuesto.** Hasta 8 mm, el cuello llega a la cara interior |

**Imprimir primero `CapsulaSensor_ver1_Probador.stl`**, una pieza de 9 mm de alto que reproduce el asiento del sensor y la boca del caño. Hay que revisar tres cosas:

1. El sensor entra, apoya en el cono y no pasa de largo.
2. El borde tapa solo el plástico. **El disco del centro, que es el que emite, tiene que verse entero** por la ventana de 21 mm.
3. El caño entra con poco juego.

Si algo no calza, se corrige en las primeras líneas de `capsula_sensor_ver1.py` o directamente en Rhino.

También hay que mirar la tapa del tanque: hace falta una zona **plana de unos 11 cm**. Si es abovedada o tiene nervios, la junta de 2 mm no alcanza y hay que darle a la base la forma de la tapa.

## 3. PLA a la intemperie

El espesor da rigidez y ayuda contra las filtraciones, pero **no evita que el PLA se ablande con el calor**. Empieza a perder rigidez entre 55 y 60 °C, y una pieza al sol del verano puede acercarse a esa temperatura, sobre todo si es oscura. Entonces los tornillos se aflojan y la junta deja de apretar.

| Opción | Qué hacer |
|---|---|
| **Recomendada: PETG o ASA** | Los mismos archivos, sin cambios. El PETG resiste unos 20 °C más y el ASA, unos 40, además del sol |
| Si se usa PLA | Filamento blanco, pintura acrílica blanca para exterior con filtro UV y, si se puede, algo que le haga sombra. Revisar los tornillos después de los primeros días de calor |

## 4. Archivos de `Modelos3D/`

| Archivo | Uso |
|---|---|
| `CapsulaSensor_ver1.3dm` | Rhinoceros: conjunto armado, en milímetros, con una capa por pieza. Las capas `Ref_` (sensor y caño) son solo de referencia |
| `CapsulaSensor_ver1.step` | Copia de respaldo en formato STEP |
| `CapsulaSensor_ver1_Probador.stl` | Prueba de medidas. **Se imprime primero** |
| `..._Campana.stl`, `..._Base.stl`, `..._Prensa.stl` | Las tres piezas rígidas, ya en posición de impresión |
| `..._Junta.stl`, `..._Junta_Tanque.stl` | Las dos juntas flexibles |
| `capsula_sensor_ver1.py` | Medidas y construcción del modelo |

## 5. Impresión

| Parámetro | Campana, base y prensa | Juntas |
|---|---|---|
| Material | PLA, o mejor PETG o ASA (§3) | TPU 95A o más blando |
| Altura de capa | 0,2 mm | 0,2 mm |
| Perímetros | **5 o más**: de ellos depende que no pase agua | 2 o más |
| Capas macizas arriba y abajo | 6 | — |
| Relleno | 40 % o más | 100 % |
| Soportes | Solo en la base, debajo de las 3 orejas (4 mm de alto) | No |

La campana y la base se imprimen **dadas vuelta**, y los STL ya vienen así. No hay que rotarlas.

En lugar de las juntas impresas se puede usar cordón de silicona de 3 mm (18 cm) en la campana, y una plancha de goma de 2 o 3 mm contra el tanque.

## 6. Materiales

| Cantidad | Elemento |
|---|---|
| 3 | Tornillos M5 × 25 inoxidables, con tuerca autofrenante, arandela grande y arandela de goma |
| 6 | Tornillos M3 × 12 inoxidables, con arandela de hasta 7 mm, para la campana. Roscan en el plástico |
| 3 | Tornillos M3 × 12 inoxidables, para la prensa |
| — | Sellador de silicona neutra, apta para agua potable en lo que da al interior del tanque |

## 7. Armado

1. Usar `Junta_Tanque` como plantilla para marcar el centro y los 3 agujeros en la tapa. El lugar sale del informe ACU-001. Sacar la tapa para agujerearla, así no cae viruta al agua.
2. Poner un cordón fino de silicona en el cono de la base y apoyar el sensor desde arriba, **con la cara que emite hacia abajo**. Limpiar lo que asome por la ventana.
3. Pasar el cable por la ranura de la prensa y atornillarla, apretando parejo y solo hasta que el sensor quede firme. Tiene que quedar una luz de unos 2 mm entre la prensa y la base. Dejar secar 24 horas.
4. Pasar el cable por la boca de la campana y por el caño, empezando por el conector.
5. Poner la junta en la ranura, bajar la campana y ajustar los 6 tornillos en cruz, sin forzar.
6. Pegar el caño con silicona hasta el tope, completar el chaflán y **sellar el interior del caño alrededor del cable**, en las dos puntas.
7. **Probar antes de instalar:** toda la cápsula bajo el agua 30 minutos, con un papel seco adentro. Conviene hacerlo sin el sensor, con la ventana tapada con cinta y silicona.
8. Montarla en la tapa con la junta y los 3 tornillos M5, con las arandelas de goma del lado de adentro.

El caño tiene que salir horizontal o con caída hacia afuera, para que el agua no corra hacia la cápsula.

## 8. La corneta del Affinity

La cápsula sirve con corneta y sin ella. El cuello de 34 mm y los 3 tornillos M5 quedan disponibles por debajo de la tapa: una corneta de 10 cm colgada hacia adentro se puede centrar en el cuello y sujetar con esos mismos tornillos. **La corneta no está diseñada en esta versión.**

El borde que sostiene al sensor sobresale 3,4 mm por delante de su cara. Es una diferencia chica frente a lo que se simuló en ACU-001, con la cara al ras, pero **su efecto no se calculó**.

## 9. Comprobaciones hechas sobre el modelo

| Comprobación | Resultado |
|---|---|
| Sólidos del `.3dm`, releído del archivo | 7 de 7 válidos y cerrados |
| STL | 6 de 6 cerrados |
| Choques entre piezas | Ninguno, salvo la junta de la campana, que se comprime 0,7 mm (24 %) a propósito |
| Cavidad, con el sensor, la junta y el caño sellados | Cerrada, sin otra salida |
| Volumen de material | Campana 97 cm³, base 56, prensa 5, juntas 12 (macizos) |

## Fuentes

- [JSN-SR04T 2.0, hoja de datos](https://www.mikrocontroller.net/attachment/541933/JSN-SR04T-2.0.pdf)
- [JSN-SR04T V3.0, Proto Supplies](https://protosupplies.com/product/jsn-sr04t-v3-0-waterproof-ultrasonic-range-finder/)
