# Medidor de nivel de agua — ACU-001 — Dónde poner el JSN-SR04T: tanque de 71 × 140 cm y tanques Affinity de 1000 litros con 3 y con 2 costuras — v0.6

## Control documental

| Campo | Valor |
|---|---|
| Documento | ACU-001 |
| Versión | v0.6, acumulativa: **reemplaza a todas las anteriores**, y no hace falta leerlas |
| Fecha | 31/12/2026 |
| Estado | Para revisión del usuario |
| Origen | Pedidos, dibujo, medidas y fotos de la tapa enviados por el usuario el 31/12/2026 |
| Qué no se verificó | **Son resultados de una simulación, no de mediciones.** No se probó con un sensor, una corneta ni un tanque reales. De los Affinity, el relieve de las costuras y la altura de las tres del primero son supuestos (§8.1). El resto de los supuestos está en §10 |

### Historial

| Versión | Qué incluyó |
|---|---|
| v0.1 | Rebotes sin corneta, posición en la tapa y caño recto. Tomaba como 100 % el tanque lleno hasta la tapa |
| v0.2 | Corneta de 20 cm con boca de 3 a 4 veces la garganta |
| v0.3 | El 100 % pasa a ser el agua a 28 cm de la tapa. Cornetas de 10 a 35 cm con cuatro bocas, en el centro, a 10 cm y al costado |
| v0.4 | Conclusión para cada tanque y estudio del Affinity de 1000 litros con tres costuras, con la corneta por encima de la tapa |
| v0.5 | En los Affinity la corneta va hacia adentro del tanque. Se agrega el Affinity de dos costuras (§8) |
| **v0.6** | **Tanque chico: el diámetro pasa a 71 cm y el sensor a 15 cm del centro, porque a 22 cm choca con la rosca de la tapa. Se agrega el efecto del aro de la rosca (§4.4).** Los Affinity no cambian |

### Qué se corrigió de las versiones anteriores

| Decía | Ahora |
|---|---|
| Al ras de la tapa se mide solo hasta el 82 % | **Se mide hasta el 100 %**: el agua nunca llega a menos de 28 cm |
| Para medir arriba hacía falta otro sensor, como el A02YYUW | **Ya no hace falta** |
| Conviene la corneta de 20 cm con boca de 10 cm | **Conviene una de 10 cm de largo**: su eco propio queda bien escondido en la zona ciega |
| En el Affinity, corneta por encima de la tapa y a 8 cm del centro (v0.4) | **Corneta hacia adentro y a 5 cm del centro**: las costuras se ven menos |
| En el tanque chico, a 22 cm del centro (v0.3 a v0.5) | **A 15 cm del centro**: a 22 choca con la rosca de la tapa |

## 1. Conclusión: dónde poner el sensor

| | Tanque de 71 × 140 cm | Affinity de 3 costuras | Affinity de 2 costuras |
|---|---|---|---|
| **¿Corneta?** | **Probar primero sin corneta.** Si la lectura se clava, agregarla | **Con corneta** de 10 cm, hacia adentro | **Con corneta** de 10 cm, hacia adentro |
| **¿Dónde?** | **A 15 cm del centro** de la tapa, entre dos manijas | **A 5 cm del centro** (sirve de 3 a 8) | **A 5 cm del centro** (sirve de 3 a 6) |
| **¿Cómo?** | A plomo, aunque la tapa sea inclinada, y con la cara lo más arriba posible | Cápsula en la tapa, boca 10 cm más abajo, vertical | Igual |
| **Qué mide** | De 75 a 100 % seguro. Más abajo, en duda: puede medir bien o quedar fija cerca de 72 %. Con la corneta, de 0 a 100 % | De 30 a 100 %. Más abajo, probablemente fija en 26 % | De 40 a 100 % seguro. Más abajo, en duda: puede medir bien o quedar fija en 36 %. Necesita la boca de 100 mm **por dentro** |
| **Segunda opción** | Corneta de 10 cm **por encima** de la tapa, también a 15 cm. **Es la más segura** según el cálculo | Sin corneta, a 32 cm del centro, **solo si las costuras no se notan por dentro** | Igual |
| **Lo que no hay que hacer** | Ponerlo en el centro, o usar cornetas de 20 cm o más | Lo mismo | Lo mismo |

### 1.1 Tanque de 71 × 140 cm: a 15 cm del centro, y la corneta como respaldo

La pared del tanque es lisa, pero la tapa tiene por dentro **un aro con la rosca**, de 47,5 cm de diámetro. Cambia dos cosas:

- **El lugar.** A 22 cm del centro el sensor choca con el aro. El máximo es 18,5 cm, según el diseño de la cápsula, y entre las posiciones que entran, **15 cm** está entre las mejores.
- **Los rebotes.** El aro devuelve parte del sonido. Sin corneta, a 15 cm, ese rebote supera el umbral estimado por pocos dB. Si el módulo lo detecta, la página queda fija cerca de 72 % cuando el nivel baja de ahí.

**La corneta de 10 cm por encima de la tapa lo resuelve** en el cálculo, porque no manda sonido hacia los costados. Conviene probar antes sin ella, porque no cuesta nada.

El otro punto débil es el tanque lleno. El agua queda a 28 cm de la tapa y el programa acepta desde 25. Como la tapa cae hacia el borde, a 15 cm del centro el sensor queda 1,6 cm más abajo que en el medio, según estima el diseño de la cápsula. **Si los 28 cm se midieron desde el centro, sobra solo 1,4 cm.** Con la corneta por encima sobran unos 11.

### 1.2 Affinity de 3 costuras: la tercera baja, pero no desaparece

Meter la corneta dentro del tanque ayuda, porque acerca la boca al agua y el haz llega menos abierto a las costuras. **No alcanza para eliminar la tercera:** a 5 cm del centro su eco baja de −10 a −16 dB, y tendría que bajar de −24 para que el módulo no lo detecte.

- La primera y la segunda costura quedan escondidas, con más margen que antes.
- Mientras el agua tapa la tercera costura, no molesta: se mide bien hasta cerca de 30 %.
- Por debajo, la página queda fija cerca de 26 %. Hay que leerlo como **«30 % o menos»**, unos 250 litros.
- Sin corneta quedaría fija cerca de 78 %.

### 1.3 Affinity de 2 costuras: puede medir todo, pero está en el límite

La primera costura queda escondida. La segunda, a 94 cm de la tapa, da −24 dB a 5 cm del centro: **justo en el umbral estimado**.

- Eso vale con la boca de 100 mm **por dentro**. Con los 94 mm de la cápsula MEC-003 v0.2 da −19 dB, y lo más probable es que la detecte.
- Si el módulo no la detecta, mide de 0 a 100 %.
- Si la detecta, queda fija cerca de 36 % cuando el nivel baja de ahí. La costura está más arriba que la tercera del otro tanque, y por eso el tramo perdido sería más grande.
- Si las costuras sobresalen 1 mm en lugar de 3, el eco baja a −28 dB y se mide todo.
- Sin corneta quedaría fija cerca de 71 %.

### 1.4 El costo de meter la corneta: queda poco margen con el tanque lleno

Con la corneta por encima de la tapa había 15 cm de margen. Hacia adentro, el sensor queda a 30 cm del agua y el programa acepta desde 25: **sobran 5 cm**. El eco es tan fuerte que el módulo puede detectarlo desde los 26 cm, y ahí sobraría **solo 1**. Si con el tanque lleno aparece «Sin lectura», la solución más simple está en el programa (§9, cambio 3).

### 1.5 Lo que vale para todos

1. **El centro es el peor lugar**, con o sin corneta.
2. **Las cornetas de 25, 30 y 35 cm no convienen, con ninguna boca.** La boca devuelve un eco propio que cae fuera de la zona ciega, y la página mostraría **100 % siempre**. La de 20 cm queda en el borde.
3. **Agrandar la boca no salva a una corneta larga.** Con 15 cm de boca el eco falso baja, y aun así supera el umbral por 10 a 22 dB en las de 25 a 35 cm.

## 2. Medidas de los tanques

### 2.1 Tanque de 71 × 140 cm

![Opciones de montaje con el tanque lleno](Images/ACU-001_Opciones_v0.6.png)

| Medida | Valor | Origen |
|---|---|---|
| Diámetro | 71 cm | Usuario. Las versiones anteriores usaban 70 |
| Alto, del fondo a la tapa | 140 cm | Usuario. Se toma como medida interior |
| De la tapa al agua, con el tanque lleno | 28 cm, aproximado | Usuario. **Se supone medido desde el centro de la tapa** |
| Altura del agua al 100 % | 112 cm | 140 − 28 |
| Litros por cm | 3,96 | π · (35,5 cm)² |
| Litros al 100 % | 443 | 3,96 · 112 |
| Litros hasta la tapa | 554 | 3,96 · 140 |
| Diámetro de la tapa | 53 cm | Usuario |
| Diámetro de la rosca interior | 47,5 cm | Usuario |
| Cuánto baja el aro de la rosca | De 3 a 8 cm | **Supuesto**, por las fotos |
| Inclinación de la tapa | 14° | **Estimada** por las fotos |

### 2.2 Affinity de 1000 litros, los dos modelos

| Medida | Valor | Origen |
|---|---|---|
| Diámetro | 97 cm | Publicado por [Hidrosan](https://hidrosan.com.ar) e [ICG Aguas](https://icgaguas.com.ar), para el modelo vertical. **A confirmar** |
| Alto | 141 cm | Ídem |
| De la tapa al agua, con el tanque lleno | 30 cm, aproximado | Usuario |
| Altura del agua al 100 % | 111 cm | 141 − 30 |
| Litros por cm | 7,39 | π · (48,5 cm)² |
| Litros al 100 % | 820 | 7,39 · 111 |
| Litros hasta la tapa | 1042 | 7,39 · 141. El fabricante declara 1000 |

En todo el informe, el 100 % es el nivel del agua con el tanque lleno: 112 cm en el de 71 × 140 y 111 en los Affinity.

**Dónde va la corneta.** En los Affinity va hacia adentro, según indicó el usuario: la cápsula queda en la tapa, y la boca, 10 cm más abajo. La distancia al agua se mide desde la cápsula, así que la corneta no la cambia. En el tanque de 71 × 140 cm, las cornetas de §5 se calcularon por encima de la tapa, y su largo se suma.

## 3. Qué señales vuelven al sensor

![Los cuatro recorridos principales](Images/ACU-001_Recorridos_v0.6.png)

| Señal | Distancia que marcaría | ¿Molesta? |
|---|---|---|
| **Eco del agua** | `d`, la distancia real | Es la que se busca |
| **Pared y agua** | `√(d² + s²)`, con `s` = distancia a la pared | Poco: siempre llega después del agua |
| **De costado**, sin tocar el agua | 35 y 70 cm, fijos, con el sensor centrado en el tanque de 70 cm | **Mucho: puede llegar antes que el agua** |
| **Repetición** agua, tapa y agua | `2·d`, `3·d`… | No, mientras `d` esté fuera de la zona ciega |
| **Costuras** de la pared | Fija: la distancia en diagonal hasta cada una (§8) | **Mucho, si quedan por encima del agua** |
| **Aro de la rosca** de la tapa | Entre unos 45 y 70 cm (§4.4) | **Puede molestar**, sin corneta |
| **Boca de la corneta** | El largo de la corneta más unos 1 a 4 cm, en las de 15 cm o más | **Mucho, si cae fuera de la zona ciega** |

El módulo no entrega la señal completa: informa el **primer eco que supera su umbral**. Por eso importa más el orden de llegada que la intensidad. El agua puede dar un eco 30 dB más fuerte y perder igual contra uno débil que llegó antes.

**Zona ciega.** Una sola cápsula emite y recibe, y al principio no puede escuchar. Las fuentes no coinciden en dónde termina: 20 cm según la [hoja de datos](https://www.mikrocontroller.net/attachment/541933/JSN-SR04T-2.0.pdf), 23 según [Proto Supplies](https://protosupplies.com/product/jsn-sr04t-v3-0-waterproof-ultrasonic-range-finder/) y de 20 a 30 según [DroneBot Workshop](https://dronebotworkshop.com/waterproof-ultrasonic/). El programa descarta todo lo que da menos de 25 cm.

## 4. Tanque de 71 × 140 cm, sin corneta

Las secciones 4.1 a 4.3, 5, 6 y 7 se calcularon con 70 cm de diámetro y **sin el aro de la rosca**. El centímetro de diferencia corre los rebotes de costado de 70 a 71 cm. El aro sí importa, y está en §4.4.

Los 0 dB son el eco del agua a 126 cm del sensor, sin corneta. Cada 20 dB equivalen a 10 veces más señal. La línea punteada es el eco más débil que el módulo podría detectar (−24 dB), estimado a partir de su alcance publicado de 6 m.

### 4.1 Sensor en el centro

![Señales sin corneta, con el sensor en el centro](Images/ACU-001_Ecos_Centro_v0.6.png)

| Nivel | Agua a (cm) | Eco del agua (dB) | Pared y agua (dB) | Llega a (cm) | Repetición (dB) | Llega a (cm) |
|---|---|---|---|---|---|---|
| 10 % | 128,8 | −0,3 | 26,6 | 133,5 | −9,1 | 258 |
| 30 % | 106,4 | 1,9 | 28,5 | 112,0 | −6,5 | 213 |
| 50 % | 84,0 | 4,4 | 30,1 | 91,0 | −3,4 | 168 |
| 70 % | 61,6 | 7,6 | 30,8 | 70,8 | 0,3 | 123 |
| 90 % | 39,2 | 12,1 | 27,8 | 52,6 | 5,2 | 78 |
| 100 % | 28,0 | 15,2 | 23,0 | 44,8 | 8,6 | 56 |

- La pared redonda actúa como un espejo curvo y concentra los rebotes en el centro. Por eso son más fuertes que el agua.
- Los rebotes de costado, a 35 y 70 cm, son más débiles (−6 y −9 dB), pero superan el umbral por 15 a 18 dB y llegan antes que el agua. Si el módulo los detecta, la página queda **clavada en 94 %**.
- Con 1 cm de corrimiento, el de 35 cm baja a −22 dB, casi en el umbral, pero el de 70 cm sigue en −9 dB.

### 4.2 Sensor corrido del centro

![Señales sin corneta, con el sensor a 20 cm del centro](Images/ACU-001_Ecos_Corrido_v0.6.png)

Hay silencio entre la zona ciega y el agua, así que el primer eco es el correcto en todos los niveles.

![Todos los niveles juntos: más oscuro es más intenso](Images/ACU-001_Mapa_v0.6.png)

En el mapa del centro se ven las franjas verticales de 35 y 70 cm, que no se mueven con el nivel. En las otras dos posiciones desaparecen.

![Mayor rebote de costado según la posición del sensor](Images/ACU-001_Posicion_v0.6.png)

Sin contar el aro, el mejor lugar estaría entre **22 y 23 cm del centro**, con unos 8 dB de margen. **Con esta tapa no se puede usar**, porque ahí está la rosca. Junto a la pared, a 28 cm, también queda por debajo del umbral, con casi 5 dB. A 12, 18 y 19 cm lo supera por poco.

### 4.3 El límite sin corneta

| Agua a (cm) | Nivel | Qué pasa |
|---|---|---|
| 28 o más | Hasta 100 % | Mide bien, con el sensor corrido |
| 28 a 25 | 100 a 103 % | Mide, en el límite. Muestra 100 % |
| 25 a 20 | 103 a 107 % | «Sin lectura» |
| Menos de 20 | Más de 107 % | Toma una repetición y muestra un nivel más bajo que el real |

Esos 3 cm son poco margen si los 28 son aproximados, si el flotante corta más arriba o si la zona ciega de ese módulo llega a 30 cm.

### 4.4 El aro de la rosca

![La tapa, el aro de la rosca y la posición del sensor](Images/ACU-001_Rosca_Tapa_v0.6.png)

El aro rodea al sensor y encierra parte del sonido que sale hacia los costados. Esta es la comparación, con el tanque de 71 cm:

![Mayor eco falso según la posición, con y sin el aro](Images/ACU-001_Rosca_Posicion_v0.6.png)

- **Con el aro, ninguna posición sin corneta queda por debajo del umbral.** Lo mejor está en 14 y 15 cm, y en 18, que ya está pegado al límite mecánico.
- **De 12 a 13 cm y de 16 a 17 es peor.** El centro sigue siendo el peor lugar.
- A 15 cm, el eco falso más fuerte queda entre −16 y −20 dB según las medidas del aro (de 3 a 8 cm de alto y de 22,5 a 23,5 cm de radio interior). El primero que cruza el umbral aparece a unos 59 cm, con −22 a −23 dB: **apenas por encima**.

![Señales a 15 cm del centro, con el aro](Images/ACU-001_Rosca_Ecos_v0.6.png)

Con la corneta de 10 cm por encima de la tapa, a los mismos 15 cm, no queda ningún eco falso sobre el umbral antes del agua. Se verificó con el agua a cinco distancias y sin agua:

| Agua, desde la tapa | Qué marcaría con la corneta, descontados sus 10 cm | Diferencia |
|---|---|---|
| 28 cm | 24,0 cm | 4 cm menos |
| 60 cm | 56,5 cm | 3,5 cm menos |
| 84 cm | 80,5 cm | 3,5 cm menos |
| 110 cm | 106,7 cm | 3,3 cm menos |
| 129 cm | 126,2 cm | 2,8 cm menos |
| Sin agua | Nada antes de 130 cm | |

La diferencia es casi pareja y se compensa ajustando `altura` y `offset`.

**Qué no se calculó:** la inclinación de la tapa. El cálculo usa la tapa plana y el sensor a plomo. Tampoco se contaron las manijas huecas.

## 5. Tanque de 71 × 140 cm: largo, boca y posición de la corneta

Se probaron 24 cornetas en tres posiciones. La garganta es de 25 mm, el ancho del borde de la cápsula según Proto Supplies, y la curva es exponencial:

`Ø(z) = garganta · (boca / garganta)^(z / largo)`

![Algunas de las cornetas simuladas](Images/ACU-001_Perfiles_v0.6.png)

### 5.1 Qué pasa al alargarla

Todas con boca de 10 cm, a 10 cm del centro y con el tanque al 50 %:

![Señales según el largo de la corneta](Images/ACU-001_Ecos_Largo_v0.6.png)

La boca devuelve una parte del sonido. **Cuanto más larga es la corneta, más lejos aparece ese eco**, y a partir de los 20 cm sale de la zona ciega:

| Largo | Eco de la boca a | Qué haría el equipo |
|---|---|---|
| **10 cm** | Unos 8 a 10 cm | **Nada: queda escondido. Mide el agua** |
| 15 cm | 17 cm | Casi escondido. Su cola llega justo al umbral a los 25 cm |
| 20 cm | 21 cm | En el borde: puede dar «Sin lectura» o 100 % |
| **25 cm** | 28 cm | **Muestra 100 % siempre** |
| **30 cm** | 34 cm | **Muestra 100 % siempre** |
| **35 cm** | 37 cm | **Muestra 100 % siempre** |

Muestra 100 % porque ese eco aparece más cerca que el agua del tanque lleno. **El programa no lo puede corregir**, porque el módulo no informa los ecos siguientes.

### 5.2 Todas las combinaciones

Sin contar el aro de la rosca. Con él, la corneta de 10 cm se verificó a 12 y a 15 cm del centro.

Cada número es el eco falso más fuerte después de los 25 cm, sin agua a la vista. **Sirven las que quedan por debajo de −24 dB, marcadas con ✓.**

![Mayor eco falso según largo, boca y posición](Images/ACU-001_Comparacion_v0.6.png)

**Largo.** Es lo que decide. De 20 cm en adelante no sirve ninguna combinación.

**Boca.** Una boca más grande suele bajar el eco falso, aunque no de forma pareja. Con 15 cm de largo hace la diferencia: la de 7,5 cm no sirve, la de 10 queda en el límite, y las de 12,5 y 15 funcionan fuera del centro.

**Posición.**

| Posición | Resultado |
|---|---|
| Centro | Solo pasa una de las 24. Con la de 10 cm queda un rebote de costado a 40 cm, apenas sobre el umbral |
| A 10 cm del centro | **Las de 10 cm pasan con cualquier boca** |
| Al costado, con la boca a 1 cm de la pared | Casi igual que a 10 cm. Más expuesta a nervaduras, juntas o caños de la pared, que no se simularon |

### 5.3 La corneta de 10 cm

Es la segunda opción para este tanque y la recomendada para los Affinity.

| Medida | Valor |
|---|---|
| Largo, de la cápsula a la boca | 100 mm |
| Garganta, diámetro interior | 25 mm. **Medir la cápsula propia** |
| Boca, diámetro **interior** | 100 mm (4 veces) |
| Diámetro a 25, 50 y 75 mm de la cápsula | 35, 50 y 71 mm |
| Posición | A 15 cm del centro en este tanque, a 5 cm en los Affinity |

![Señales con la corneta de 10 cm](Images/ACU-001_Ecos_Corneta10_v0.6.png)

No aparece ningún eco falso sobre el umbral entre los 20 cm y el agua. Por eso funciona aunque la zona ciega termine a los 20 cm.

![Intensidad del eco del agua](Images/ACU-001_Intensidad_v0.6.png)

| Nivel | Agua a (cm) | Sin corneta (dB) | Corneta de 10 cm (dB) | Corneta de 20 cm (dB) |
|---|---|---|---|---|
| 10 % | 128,8 | −0,3 | 17,0 | 33,0 |
| 30 % | 106,4 | 1,9 | 19,8 | 35,0 |
| 50 % | 84,0 | 4,4 | 16,9 | 37,0 |
| 70 % | 61,6 | 7,6 | 21,4 | 39,7 |
| 90 % | 39,2 | 12,1 | 24,9 | 42,8 |
| 100 % | 28,0 | 15,2 | 27,7 | 44,5 |

La distancia de la tabla es desde la tapa; con corneta se le suma su largo. La de 20 cm da más señal, pero no alcanza con eso: el eco de su boca llega antes que el agua. A la corta le sobra señal.

Si hiciera falta más distancia, la alternativa es **15 cm de largo con boca de 12,5 a 15 cm**. Da 18 cm de margen. Conviene la de 15 cm de boca, porque con la de 12,5 el eco propio todavía se nota entre los 20 y los 23 cm.

## 6. Tanque de 71 × 140 cm: qué mostraría la página

Estos casos no cuentan el aro de la rosca. Con el aro, sin corneta y a 15 cm del centro, la lectura puede quedar fija cerca de 72 %.

![Nivel que mostraría la página según el nivel real](Images/ACU-001_Lectura_v0.6.png)

| Caso | Diferencia máxima simulada |
|---|---|
| Sin corneta, en el centro | Clavada en 94 % |
| Sin corneta, a 20 cm del centro | 2 % |
| Sin corneta, junto a la pared | 2 % |
| Corneta de 10 cm, a 10 cm del centro | 3,5 %, unos 4 cm |
| Corneta de 30 cm | Clavada en 100 % |

Con la corneta corta la diferencia es casi siempre de 3 a 4 cm para el mismo lado, porque el eco es más fuerte y se detecta antes. Se compensa ajustando `altura` y `offset` con una medida real.

La mediana de 5 lecturas del programa no corrige una lectura clavada, porque las 5 repiten el mismo error.

## 7. ¿Y un caño recto?

![Rebotes propios de un caño de 110 mm y 21 cm de largo](Images/ACU-001_Cano_v0.6.png)

No conviene. Un caño liso de 110 mm y 21 cm de largo genera rebotes propios de hasta 14 dB después de los 25 cm, sin dejar lugar para ver el agua. Con 160, 200 y 300 mm pasa lo mismo, con 5 a 10 dB.

## 8. Los dos Affinity de 1000 litros

### 8.1 Qué se supuso de las costuras

![Los dos Affinity, con las costuras supuestas](Images/ACU-001_Affinity_Montaje_v0.6.png)

| Dato | Affinity de 3 costuras | Affinity de 2 costuras | Cómo comprobarlo |
|---|---|---|---|
| Altura, desde la tapa | 36, 71 y 106 cm. **Supuesto**: una cada 35 cm | 47 y 94 cm: equidistantes, según el usuario | Medir desde la tapa |
| Cuánto sobresalen hacia adentro | 3 mm, y también 1 mm. **Supuesto** | Igual | Pasar la mano o una regla por dentro |
| Alto de la costura | 10 mm. **Supuesto** | Igual | Medir |
| Forma | Anillo completo y parejo. **Supuesto** | Igual | Mirar por dentro |

Se cambian en las primeras líneas de `dentro.py`. La tapa se tomó plana.

### 8.2 Si la pared fuera lisa

Sin costuras, estos tanques son fáciles. En el centro hay un rebote de costado de −7 dB que molestaría, pero desde los 8 cm ya queda por debajo del umbral. El mejor lugar sin corneta sería entre 31 y 33 cm del centro, con unos 10 dB de margen.

### 8.3 Qué hacen las costuras

Cada número es el eco de una costura de 3 mm cuando el agua está más abajo que ella. **Con ✓, el módulo no la detectaría** (menos de −24 dB).

![Eco de cada costura según la opción y la posición del sensor](Images/ACU-001_Affinity_Costuras_v0.6.png)

- **Sin corneta** no hay ninguna posición con ✓, en ninguno de los dos.
- **Hacia adentro es mejor que por encima de la tapa**, en todas las posiciones útiles. La última costura baja unos 6 dB a 5 cm del centro.
- **La última costura es la que queda.** La tercera del primer tanque se ve siempre. La segunda del otro queda en el límite.
- **Cerca del centro es mejor, pero no en el centro mismo**, donde la pared redonda concentra los rebotes. A 2, 3, 4 y 6 cm también se probó: la tercera costura da de −19 a −15 dB, y la segunda del otro tanque, de −24 a −22.

| Eco de la última costura, con la corneta a 6 cm del centro | 3 costuras | 2 costuras |
|---|---|---|
| Sobresale 3 mm | −15 dB: se detecta | −23 dB: en el límite |
| Sobresale 1 mm | −23 dB: en el límite | −28 dB: no se detecta |

**Otras cornetas.** También hacia adentro, y ninguna mejoró a la de 10 cm de largo con 10 cm de boca. Con 15 cm de largo la última costura se ve más: −14 a −17 dB en el de 2 costuras y −6 a −10 en el de 3. Con 10 cm de largo, una boca de 7,5 cm la sube a −14 y −7 dB (a 5 cm del centro). Las bocas de 9 y de 11 cm dan parecido a la de 10, con 2 a 4 dB de diferencia: la de 9 un poco peor en el de 2 costuras.

**La corneta de la cápsula 3D.** La cápsula MEC-003 v0.2 trae la corneta incorporada, con 100 mm de diámetro **exterior** y 94 mm interiores en la boca, y un borde de 21 mm que sostiene al sensor. Se calculó con esa forma exacta, a 5 cm del centro:

| Última costura, de 3 mm | Boca interior de 100 mm | Cápsula MEC-003, 94 mm |
|---|---|---|
| Affinity de 3 costuras | −16 dB: se detecta | −13 dB: se detecta |
| Affinity de 2 costuras | −24 dB: en el límite | **−19 dB: probablemente se detecta** |

En el de 3 costuras no cambia nada. En el de 2, **conviene que la boca tenga 100 mm por dentro**, o sea 106 por fuera con una pared de 3 mm. El borde de 21 mm no genera ecos falsos después de los 25 cm.

### 8.4 Las señales con agua

![Señales en los dos tanques, al 50 y al 20 %](Images/ACU-001_Affinity_Ecos_v0.6.png)

Al 50 % el primer eco es el del agua en los dos tanques, unos 43 dB por encima del umbral. Al 20 % la última costura quedó destapada y su eco llega antes: con claridad en el de 3 costuras, y apenas sobre el umbral en el de 2.

### 8.5 Qué mostraría la página

![Nivel que mostraría la página en cada Affinity](Images/ACU-001_Affinity_Lectura_v0.6.png)

Los círculos son niveles calculados con el agua incluida. Todo con la corneta de 100 mm interiores, a 6 cm del centro; sin corneta, a 8 cm.

| Nivel real | 3 costuras, sin corneta | 3 costuras, con corneta | 2 costuras, sin corneta | 2 costuras, con corneta |
|---|---|---|---|---|
| 100 % | 100 % | 100 % | 100 % | 100 % |
| 50 % | **78 %** | 53 % | **71 %** | 53 % |
| 30 % | **78 %** | 29 % | **71 %** | **36 %**, si detecta la costura |
| 20 % | **78 %** | 25 % | **71 %** | **36 %**, si detecta la costura |
| 10 % | **78 %** | **26 %** | **71 %** | **36 %**, si detecta la costura |

La diferencia de 3 % al 50 % aparece porque un eco tan fuerte se detecta apenas empieza. Se compensa ajustando `altura` y `offset` con una medida real.

### 8.6 Si las costuras están a otra altura

- Las que estén en los **primeros 70 a 80 cm** desde la tapa no molestan con la corneta.
- Las que estén a **más de unos 90 cm** pueden verse, y solo molestan cuando el agua baja de ellas.
- **Cuanto más abajo esté la última, menos se pierde.**

### 8.7 Cómo recuperar el tramo de abajo

Si la prueba confirma que la última costura se ve, alisarla por dentro alcanzaría para medir más abajo, pero solo con un material apto para agua potable. Lo más simple es que la página muestre «30 % o menos» en ese tramo (§9, cambio 1).

## 9. Cómo montarlo y probarlo

### Montaje

- Cápsula apuntando derecho hacia abajo, lejos de la entrada de agua.
- Tanque de 71 × 140 cm, con o sin corneta: a 15 cm del centro, entre dos manijas. Sirve de 13,5 a 15,5. Sin corneta, con la cara lo más cerca posible de la tapa.
- Affinity, los dos: corneta hacia adentro, a 5 cm del centro. Medir desde el centro del tanque, no desde el borde de la boca de inspección.
- En ese tanque la tapa es inclinada: el sensor va **a plomo**, no perpendicular a la tapa. Si lleva corneta, va por encima, con la boca al ras por dentro.
- Toda corneta: interior liso y sin escalones, cápsula centrada y sellada en la garganta.
- Vertical, con 1 o 2° de error como máximo si lleva corneta.
- Si la tapa es abovedada, evitar el centro es todavía más importante: también lo recomienda [APG](https://apgsensors.com/ultrasonic-sensor-mounting-tips/).
- Revisar cada tanto que no haya gotas ni telas de araña.

**Si la corneta colgara hacia adentro** en el tanque de 71 × 140 cm, el sensor quedaría a 28 cm del agua y no se ganaría margen. Además, con el tanque lleno, la boca de la de 25 cm quedaría a 3 cm del agua, y las de 30 y 35 quedarían sumergidas. En los Affinity sí conviene hacia adentro, porque ahí el problema son las costuras.

### Datos para la página de configuración

| Dato | 71 × 140, **sin corneta** | 71 × 140, corneta de 10 cm por encima | Los dos Affinity, **corneta hacia adentro** |
|---|---|---|---|
| `altura` | 138 cm | 148 cm | 141 cm |
| `offset` | 26 cm | 36 cm | 30 cm |
| `litros_total` | 554 | 554 | 1042 |
| `litros` | 443 | 443 | 820 |

En el de 71 × 140 ya se descontaron los 1,6 cm que baja la tapa a 15 cm del centro.

Conviene medir en el tanque: `altura` es la distancia de la cápsula al fondo, y `offset`, al agua con el tanque lleno.

### Pruebas en el tanque de 71 × 140 cm, en este orden

| Prueba | Si la simulación acierta | Si no |
|---|---|---|
| 1. Sin corneta, a 15 cm del centro, con el tanque lleno | Marca entre 25 y 28 cm, estable | Pasar a la corneta de 10 cm |
| 2. La misma posición, con el tanque a medio llenar | La distancia real, con 2 cm de diferencia, o fija cerca de 59 cm: el resultado está en el límite | **Si queda fija, es el aro: pasar a la corneta** |
| 3. Corneta en la mesa, apuntando a un lugar libre a más de 2 m | No marca nada fijo entre 20 y 45 cm | Detecta la boca: revisar escalones y sellado |
| 4. Corneta frente a una pared lisa a 38, 60, 100 y 150 cm de la cápsula | La distancia real, con 4 cm de diferencia pareja | Revisar la alineación |
| 5. Con osciloscopio, la señal amplificada en la placa del sensor | Los ecos de las figuras de este informe | Ajustar el umbral y el haz, y rehacer las gráficas |

### Pruebas en los Affinity, en este orden

| Prueba | Si la simulación acierta | Si no |
|---|---|---|
| 1. Medir la altura de las costuras y cuánto sobresalen por dentro | Cerca de los valores de §8.1 | Rehacer el cálculo con las medidas reales |
| 2. Sensor sin corneta, a 5 cm del centro, con el tanque por debajo de la mitad | Marca siempre lo mismo, más cerca que el agua | **Si marca la distancia real, no hace falta la corneta** |
| 3. Con la corneta hacia adentro, en el mismo lugar y nivel | La distancia real, con 4 cm de diferencia | Mover la corneta 2 cm y repetir |
| 4. Con la corneta y el tanque lleno | Entre 26 y 30 cm, estable | «Sin lectura»: subir la cápsula unos centímetros o aplicar el cambio 3 |
| 5. Con la corneta, seguir una bajada hasta casi vacío | Se clava a unos 112 cm con 3 costuras, o a unos 101 cm con 2 | Si no se clava, mide hasta el fondo |

La prueba 5 del primer cuadro es la única forma de medir la intensidad: el ESP-01 solo recibe el tiempo del primer eco.

### Cambios propuestos en el programa

Todavía no se hicieron.

1. **Lectura clavada:** avisar si la distancia no cambia durante muchas horas. Vale para los tres tanques. En los Affinity, mostrar «30 % o menos» con 3 costuras, o «40 % o menos» con 2, cuando se queda en la última.
2. **Saltos imposibles:** descartar los cambios más rápidos que lo que puede entrar o salir por los caños.
3. **Tanque lleno:** si el nivel venía subiendo cerca del 100 % y la lectura desaparece o salta hacia atrás, mostrar «Lleno» hasta que vuelva a bajar de a poco.

## 10. Cómo se calculó y qué tan confiable es

Se resolvió la propagación del sonido a 40 kHz dentro de un cilindro cerrado, sumando sus modos de vibración. Los rebotes salen del cálculo, no se agregan a mano. La corneta se dividió en anillos de 0,5 mm. Las costuras se calcularon como anillos que achican el diámetro del tanque.

**Comprobaciones:** el tanque calculado con dos métodos coincide dentro de 0,2 dB, y un caño recto, dentro de 0,4 dB. En la corneta recomendada, usar anillos de la mitad de alto cambia los resultados menos de 1 dB. El cálculo con costuras, puesto con las costuras en cero, da lo mismo que el del tanque liso, dentro de 0,1 dB.

La figura de lectura de los Affinity se armó con la señal del tanque sin agua, tomando las costuras que quedan descubiertas en cada nivel. Con la corneta, cinco o seis niveles se verificaron con el cálculo completo.

Para la corneta hacia adentro se tomó la boca como si estuviera en una tapa a su misma altura, sin contar el hueco que queda alrededor. En el centro se hizo también el cálculo con el hueco: los ecos fuertes cambian menos de 1 dB, y los débiles, hasta 4 dB. Fuera del centro no se pudo comprobar.

| Dato | Valor | Origen |
|---|---|---|
| Frecuencia y pulso | 40 kHz, 8 ciclos | [Hoja de datos](https://www.mikrocontroller.net/attachment/541933/JSN-SR04T-2.0.pdf) |
| Ángulo total del haz | 75° | Hoja de datos. Se supuso que es a −6 dB |
| Umbral de detección | −24 dB | **Estimado**: el eco de una superficie plana a 6 m |
| Ancho de banda de la cápsula | 4 kHz | **Supuesto** |
| Pared, tapa, agua y corneta | Lisas y sin pérdidas | **Supuesto**: exagera los rebotes, sobre todo los más tardíos |
| Aire | 22 °C y 95 % de humedad | Supuesto. Da 1,1 dB de pérdida por metro |

**Lo más firme**, porque depende de las medidas: los 28 cm con el tanque lleno, la posición de cada eco, que el centro concentra los rebotes y que el eco de la boca se aleja al alargar la corneta.

**Lo menos firme:**

- **El aro de la rosca.** Su altura es supuesta, y la tapa se tomó plana. Con un haz de 45 o 60° el eco falso a 15 cm da de −16 a −19 dB, así que el riesgo sin corneta sigue. Con la corneta y 45° queda muy por debajo del umbral.
- **Las costuras de los Affinity.** Su relieve es supuesto, y una costura real no es un anillo perfecto. Tampoco se simuló una tapa abovedada, ni un aro de rosca en la tapa de los Affinity.
- **La segunda costura del Affinity de 2.** Está justo en el umbral estimado, así que la simulación no puede decir si el módulo la va a detectar. Solo lo resuelve la prueba 5.
- **Cuánto gana la corneta si el haz real es más angosto.** Con la corneta por encima de la tapa se probó un haz de 45°: sin corneta se vería solo la tercera costura, y las dos opciones quedarían parejas. Con 60° la corneta es mejor. Por eso conviene hacer la prueba 2.
- **Si el módulo real detecta cada eco falso.** Depende de su umbral y de cuánto sonido emite hacia los lados, que el fabricante no publica. En el tanque de 70 cm, con haces de 45° y 60°, el eco de la boca de la corneta de 30 cm sigue superando el umbral, por 6 a 15 dB, y el de la de 10 cm sigue por debajo. Sin corneta y a 20 cm del centro, el rebote de costado queda entre 4 dB por debajo y 2 dB por encima.
- **La ganancia de la corneta.** Con esos haces, el eco del agua con la de 10 cm baja hasta 32 dB. Al costado y con un haz de 45° llega a −12 dB, todavía sobre el umbral.
- **La corneta fuera del centro.** El cálculo desprecia una parte menor del sonido, el que vuelve torcido a la boca.

## 11. Archivos de `Simulacion/v0.6/`

Trae todo lo necesario para rehacer el informe. No depende de las versiones anteriores.

| Archivo | Uso |
|---|---|
| `modelo_ecos.py` | El tanque y el sensor. Las medidas están en las primeras líneas |
| `corneta.py` | La corneta: garganta, curva y cálculo |
| `grilla.py` | Las 24 cornetas en tres posiciones. El nivel lleno, los largos y las bocas están en las primeras líneas |
| `calcular.py`, `costado.py`, `fino.py` | Barridos de nivel y de posición |
| `graficar.py`, `graficar_v03.py` | Dibujan las gráficas |
| `costuras.py` | Medidas del Affinity, y las costuras con la corneta por encima de la tapa |
| `anillos.py` | Cálculo del tanque con costuras, con el sensor en cualquier posición |
| `extra.py`, `sens_af.py`, `af_liso.py` | Más posiciones y bocas, haces de 45° y 60°, y el Affinity sin costuras |
| `dentro.py` | **La corneta hacia adentro, en los dos Affinity.** Las costuras y los casos están en las primeras líneas |
| `hueco.py` | Comprueba el efecto del hueco alrededor de la corneta |
| `graficar_v05.py` | Dibuja las gráficas de los Affinity |
| `aro.py`, `aro_corneta.py` | **El aro de la rosca del tanque chico**, sin corneta y con ella |
| `graficar_v06.py` | Dibuja las gráficas del aro |
| `ejecutar.py` | Corre todo, en cerca de una hora y media. Necesita Python 3 con `numpy`, `scipy` y `matplotlib` |

## Fuentes

- [JSN-SR04T 2.0, hoja de datos](https://www.mikrocontroller.net/attachment/541933/JSN-SR04T-2.0.pdf)
- [JSN-SR04T V3.0, Proto Supplies](https://protosupplies.com/product/jsn-sr04t-v3-0-waterproof-ultrasonic-range-finder/)
- [JSN-SR04T, DroneBot Workshop](https://dronebotworkshop.com/waterproof-ultrasonic/)
- [Tanques Affinity, Hidrosan](https://hidrosan.com.ar)
- [Tanques Affinity, ICG Aguas](https://icgaguas.com.ar)
- [Consejos de montaje, APG](https://apgsensors.com/ultrasonic-sensor-mounting-tips/)
