# Medidor de nivel de agua — MEC-003 — Cápsula estanca con corneta para el sensor del JSN-SR04T — v0.2

## Control documental

| Campo | Valor |
|---|---|
| Documento | MEC-003 |
| Versión | v0.2, acumulativa: **reemplaza a la v0.1**. Los modelos pasan a `ver2` |
| Fecha | 31/12/2026 |
| Estado | Para revisión del usuario |
| Origen | Pedidos del usuario del 31/12/2026 y medidas publicadas del sensor |
| Qué no se verificó | **No se imprimió ni se probó con agua ni con el sensor.** El archivo `.3dm` se comprobó con la biblioteca oficial de Rhino, no con el programa |

### Historial

| Versión | Qué incluyó |
|---|---|
| v0.1 | Cápsula sin corneta, para un agujero de 35 mm en la tapa |
| **v0.2** | **Corneta de 10 cm unida a la base, en una sola pieza.** Se pone desde arriba, por un agujero de 105 mm. La base es más ancha para taparlo. La campana, la prensa y la junta de la campana tienen la misma forma |

## 1. Diseño

![Despiece](Images/MEC-003_Despiece_v0.2.png)

| Pedido | Cómo se resolvió |
|---|---|
| Lo mismo en el interior: un sensor estanco | Asiento cónico que centra el sensor, prensa que lo sujeta, junta y campana de una sola pieza |
| Corneta de 10 cm de largo | 100 mm desde la cara del sensor hasta la boca |
| 10 cm de cono exterior | Boca de **100 mm de diámetro exterior** y 94 interior |
| Que se ponga desde arriba | La corneta es lo más ancho que baja. Pasa por un agujero de **105 mm**, y un disco de 132 mm lo tapa |
| Caño de 16,5 mm | Boca lateral de 16,8 mm y 18 mm de profundidad, con tope interior |
| Gruesa, para la intemperie | Paredes de 5 mm, techo de 6, base de 6,5 a 12 y corneta de 3 |
| 2 o 3 tornillos para fijarla al tanque | 3 orejas con agujero de 5,5 mm, para tornillos M5, por fuera del agujero grande |

![Corte por el eje del caño](Images/MEC-003_Corte_v0.2.png)

La corneta y la base son una sola pieza, así que ahí no hay ninguna unión que sellar. La cara de arriba de la base tiene caída hacia afuera para que no se junte agua.

![Conjunto montado, visto desde adentro del tanque](Images/MEC-003_Conjunto_v0.2.png)

![Conjunto montado, visto desde afuera](Images/MEC-003_Arriba_v0.2.png)

### Medidas (mm)

| Medida | Valor |
|---|---|
| **Agujero en la tapa del tanque** | **105 de diámetro** (sirve de 103 a 107) |
| **Agujeros de fijación** | **3 de 5,5, a 120°, sobre un círculo de 148 de diámetro** |
| Alto sobre la tapa del tanque, con la junta | 56 |
| Lo que baja la corneta desde la cara de arriba de la tapa | 103 |
| Base, con las orejas | 149 × 145; el disco solo, 132 |
| Diámetro de la campana | 88 |
| Cara del sensor, desde la cara de arriba de la tapa | 2,6 hacia abajo |
| Alojamiento del sensor / ventana por donde emite | 25,6 / 21 de diámetro |
| Paso libre para el cable, en el tope del caño | 13 de diámetro |

![Base y prensa vistas desde arriba, sin la campana](Images/MEC-003_Planta_v0.2.png)

### Forma de la corneta

`Ø(z) = 25 · (94 / 25)^(z / 100)`, con `z` desde la cara del sensor. Es la curva del informe ACU-001, con dos diferencias:

- La boca interior es de 94 mm y no de 100, porque los 100 mm se tomaron por fuera.
- Un borde de 21 mm sostiene al sensor por delante. Desde ahí la corneta abre a 45° y encuentra la curva a 5,5 mm de la cara.

Se comparó con el programa de ACU-001 v0.4, a 8 cm del centro en un tanque de 97 cm, con la pared lisa:

| Corneta de 10 cm | Eco propio más fuerte entre 25 y 45 cm | Agua a 30 cm | Agua a 85,5 cm | Agua a 130 cm |
|---|---|---|---|---|
| Boca de 100, la del informe | −35,3 dB | 30,4 dB | 19,2 dB | 14,6 dB |
| Boca de 94, sin borde | −35,1 dB | 29,5 dB | 19,7 dB | 15,2 dB |
| **Boca de 94, con borde (esta)** | **−34,1 dB** | **30,1 dB** | **19,5 dB** | **14,8 dB** |

El módulo detectaría desde unos −24 dB (estimado en ACU-001), así que el eco propio sigue escondido, con 10 dB de margen. **En esta cuenta, las diferencias son de poco más de 1 dB.** Las distancias son desde la cara del sensor. La cuenta usa la boca al ras de la tapa y no incluye costuras: la corneta colgada hacia adentro y las costuras se tratan en ACU-001.

**Con el tanque lleno queda poco margen.** Como la corneta va hacia adentro, el sensor está a la altura de la tapa. Con el agua a 30 cm de ella, quedan unos 29,7 cm hasta el sensor y el programa descarta todo lo que da menos de 25: sobran menos de 5 cm. La boca queda a unos 20 cm del agua.

## 2. Medidas a comprobar antes de imprimir

La [hoja de datos](https://www.mikrocontroller.net/attachment/541933/JSN-SR04T-2.0.pdf) da solo el tamaño de la placa: **no trae las medidas del sensor**. Se usaron las que publica [Proto Supplies](https://protosupplies.com/product/jsn-sr04t-v3-0-waterproof-ultrasonic-range-finder/), que coinciden con las aproximadas del usuario.

| Medida | Valor usado | De dónde sale |
|---|---|---|
| Borde del sensor (diámetro mayor) | 25 | Proto Supplies |
| Cuerpo del sensor | 21,5 de diámetro × 19 de alto | Proto Supplies |
| Agujero que recomienda | 23 | Proto Supplies. Es el diámetro que indicó el usuario |
| Diámetro exterior del caño | 16,5 | Usuario |
| Espesor de la tapa del tanque | 5 | **Supuesto.** Con otro espesor solo cambia el largo de los tornillos |

**Imprimir primero `CapsulaSensor_ver2_Probador.stl`**, una pieza de 9 mm de alto que reproduce el asiento del sensor y la boca del caño. Hay que revisar tres cosas:

1. El sensor entra, apoya en el cono y no pasa de largo.
2. El borde tapa solo el plástico. **El disco del centro, que es el que emite, tiene que verse entero** por la ventana de 21 mm.
3. El caño entra con poco juego.

Si algo no calza, se corrige en las primeras líneas de `capsula_sensor_ver2.py` o directamente en Rhino.

También hay que mirar la tapa del tanque: hace falta una zona **plana de unos 15 cm**, y tiene que quedar rígida después de hacerle un agujero de 105 mm. Si es abovedada o tiene nervios, la junta de 2 mm no alcanza y hay que darle a la base la forma de la tapa.

## 3. PLA a la intemperie

El espesor da rigidez y ayuda contra las filtraciones, pero **no evita que el PLA se ablande con el calor**. Empieza a perder rigidez entre 55 y 60 °C, y una pieza al sol del verano puede acercarse a esa temperatura, sobre todo si es oscura. Entonces los tornillos se aflojan y la junta deja de apretar.

| Opción | Qué hacer |
|---|---|
| **Recomendada: PETG o ASA** | Los mismos archivos, sin cambios. **La base ahora es más ancha y sostiene la corneta, así que conviene todavía más.** El PETG resiste unos 20 °C más y el ASA, unos 40, además del sol |
| Si se usa PLA | Filamento blanco, pintura acrílica blanca para exterior con filtro UV y, si se puede, algo que le haga sombra. Revisar los tornillos después de los primeros días de calor |

## 4. Archivos de `Modelos3D/`

| Archivo | Uso |
|---|---|
| `CapsulaSensor_ver2.3dm` | Rhinoceros: conjunto armado, en milímetros, con una capa por pieza. Las capas `Ref_` (sensor y caño) son solo de referencia |
| `CapsulaSensor_ver2.step` | Copia de respaldo en formato STEP |
| `CapsulaSensor_ver2_Probador.stl` | Prueba de medidas. **Se imprime primero** |
| `..._Campana.stl`, `..._Base.stl`, `..._Prensa.stl` | Las tres piezas rígidas, ya en posición de impresión |
| `..._Junta.stl`, `..._Junta_Tanque.stl` | Las dos juntas flexibles |
| `capsula_sensor_ver2.py` | Medidas y construcción del modelo. La corneta está en las primeras líneas |

Las bases y las juntas del tanque de `ver1` y `ver2` son distintas y no se mezclan. El Probador sirve para las dos.

## 5. Impresión

| Parámetro | Campana, base y prensa | Juntas |
|---|---|---|
| Material | PLA, o mejor PETG o ASA (§3) | TPU 95A o más blando |
| Altura de capa | 0,2 mm | 0,2 mm |
| Perímetros | **5 o más**: de ellos depende que no pase agua | 2 o más |
| Capas macizas arriba y abajo | 6 | — |
| Relleno | 40 % o más | 100 % |
| Soportes | Solo en la base: debajo del borde y las orejas, de 4 a 5,5 mm de alto. **La corneta no los necesita** | No |

La campana y la base se imprimen **dadas vuelta**, y los STL ya vienen así. No hay que rotarlas. La base necesita una cama de más de 150 × 150 mm y mide 117 mm de alto, con la boca de la corneta hacia arriba.

En lugar de las juntas impresas se puede usar cordón de silicona de 3 mm (18 cm) en la campana, y una plancha de goma de 2 o 3 mm contra el tanque.

## 6. Materiales

| Cantidad | Elemento |
|---|---|
| 3 | Tornillos M5 × 25 inoxidables, con tuerca autofrenante, arandela grande y arandela de goma |
| 6 | Tornillos M3 × 12 inoxidables, con arandela de hasta 7 mm, para la campana. Roscan en el plástico |
| 3 | Tornillos M3 × 12 inoxidables, para la prensa |
| — | Sellador de silicona neutra, apta para agua potable en lo que da al interior del tanque |

## 7. Armado

1. Usar `Junta_Tanque` como plantilla para marcar en la tapa los 3 agujeros y el centro. El agujero grande es de 105 mm. El lugar sale del informe ACU-001. Sacar la tapa para agujerearla, así no cae viruta al agua.
2. Poner un cordón fino de silicona en el cono de la base y apoyar el sensor desde arriba, **con la cara que emite hacia abajo**. Limpiar con cuidado, desde la corneta, lo que asome por la ventana: el interior tiene que quedar liso.
3. Pasar el cable por la ranura de la prensa y atornillarla, apretando parejo y solo hasta que el sensor quede firme. Tiene que quedar una luz de unos 2 mm entre la prensa y la base. Dejar secar 24 horas.
4. Pasar el cable por la boca de la campana y por el caño, empezando por el conector.
5. Poner la junta en la ranura, bajar la campana y ajustar los 6 tornillos en cruz, sin forzar.
6. Pegar el caño con silicona hasta el tope, completar el chaflán y **sellar el interior del caño alrededor del cable**, en las dos puntas.
7. **Probar antes de instalar:** toda la cápsula bajo el agua 30 minutos, con un papel seco adentro. Conviene hacerlo sin el sensor, con la ventana de 21 mm tapada con cinta y silicona.
8. Apoyar la junta en la tapa, bajar la corneta por el agujero de 105 mm y fijar todo con los 3 tornillos M5, con las arandelas de goma del lado de adentro. La corneta tiene que quedar vertical, con 1 o 2° de error como máximo.

El caño tiene que salir horizontal o con caída hacia afuera, para que el agua no corra hacia la cápsula.

## 8. Comprobaciones hechas sobre el modelo

| Comprobación | Resultado |
|---|---|
| Sólidos del `.3dm`, releído del archivo | 7 de 7 válidos y cerrados |
| STL | 6 de 6 cerrados |
| Lo que baja por el agujero | 100 mm de diámetro como máximo: sobran 2,5 mm por lado en uno de 105 |
| Choques entre piezas | Ninguno, salvo la junta de la campana, que se comprime 0,7 mm (24 %) a propósito |
| Cavidad, con el sensor, la junta y el caño sellados | Cerrada, sin otra salida |
| Volumen de material | Base con corneta 184 cm³, campana 97, prensa 5, juntas 12 (macizos) |

## Fuentes

- [JSN-SR04T 2.0, hoja de datos](https://www.mikrocontroller.net/attachment/541933/JSN-SR04T-2.0.pdf)
- [JSN-SR04T V3.0, Proto Supplies](https://protosupplies.com/product/jsn-sr04t-v3-0-waterproof-ultrasonic-range-finder/)
