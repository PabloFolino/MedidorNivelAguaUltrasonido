# Medidor de nivel de agua — ACU-001 — Rebotes del JSN-SR04T en un tanque de 70 × 140 cm, sin corneta y con corneta — v0.3

## Control documental

| Campo | Valor |
|---|---|
| Documento | ACU-001 |
| Versión | v0.3, acumulativa: **reemplaza a la v0.1 y a la v0.2**, y no hace falta leerlas |
| Fecha | 31/12/2026 |
| Estado | Para revisión del usuario |
| Origen | Pedidos, dibujo y medidas del usuario del 31/12/2026 |
| Qué no se verificó | **Son resultados de una simulación, no de mediciones.** No se probó con un sensor, una corneta ni un tanque reales. Los supuestos están en §9 |

### Historial

| Versión | Qué incluyó |
|---|---|
| v0.1 | Rebotes sin corneta, posición en la tapa y caño recto. Tomaba como 100 % el tanque lleno hasta la tapa |
| v0.2 | Corneta de 20 cm con boca de 3 a 4 veces la garganta |
| **v0.3** | El 100 % pasa a ser el agua a 28 cm de la tapa. Cornetas de 10 a 35 cm con cuatro bocas, en el centro, a 10 cm y al costado |

### Qué se corrige de las versiones anteriores

| Decía | Ahora |
|---|---|
| Al ras de la tapa se mide solo hasta el 82 % | **Se mide hasta el 100 %**: el agua nunca llega a menos de 28 cm |
| Para medir arriba hacía falta otro sensor, como el A02YYUW | **Ya no hace falta** |
| Conviene la corneta de 20 cm con boca de 10 cm | **Conviene una de 10 cm de largo**: su eco propio queda bien escondido en la zona ciega |

## 1. Conclusiones

1. **Sin corneta se puede medir el tanque completo**, si el sensor no está en el centro. Con el tanque lleno el agua queda a 28 cm, y el programa acepta desde 25. El margen es de solo 3 cm.
2. **Las cornetas de 25, 30 y 35 cm no convienen, con ninguna boca.** La boca devuelve un eco propio que ya cae fuera de la zona ciega. Según la simulación, el módulo lo toma como si fuera el agua y la página mostraría **100 % siempre**, aun con el tanque vacío.
3. **La corneta útil es la corta: 10 cm de largo**, con boca de 10 cm (4 veces la garganta). Lleva el margen de 3 a 13 cm, y su eco propio queda tapado por la zona ciega.
4. **Agrandar la boca ayuda, pero no salva a una corneta larga.** Con 15 cm de boca el eco falso baja, y aun así supera el umbral estimado por 10 a 22 dB en las de 25 a 35 cm.
5. **El centro es el peor lugar**, con o sin corneta. Entre las posiciones probadas, a 10 cm del centro y al costado dan casi lo mismo con la corneta corta.

**Recomendación:** probar primero sin corneta, a 22 cm del centro, porque no cuesta nada. Si con el tanque lleno se pierde la lectura, agregar la corneta de 10 cm.

## 2. Medidas del tanque

![Opciones de montaje con el tanque lleno](Images/ACU-001_Opciones_v0.3.png)

| Medida | Valor | Origen |
|---|---|---|
| Diámetro | 70 cm | Usuario |
| Alto, del fondo a la tapa | 140 cm | Usuario. Se toma como medida interior |
| De la tapa al agua, con el tanque lleno | 28 cm, aproximado | Usuario |
| Altura del agua al 100 % | 112 cm | 140 − 28 |
| Litros por cm | 3,85 | π · (35 cm)² |
| Litros al 100 % | 431 | 3,85 · 112 |
| Litros hasta la tapa | 539 | 3,85 · 140 |

En todo el informe, los porcentajes son sobre los 112 cm de agua.

**Supuesto a confirmar:** la corneta va por encima de la tapa, con la boca al ras por dentro. Así, su largo se suma a la distancia al agua.

## 3. Qué señales vuelven al sensor

![Los cuatro recorridos principales](Images/ACU-001_Recorridos_v0.3.png)

| Señal | Distancia que marcaría | ¿Molesta? |
|---|---|---|
| **Eco del agua** | `d`, la distancia real | Es la que se busca |
| **Pared y agua** | `√(d² + s²)`, con `s` = distancia a la pared | Poco: siempre llega después del agua |
| **De costado**, sin tocar el agua | 35 y 70 cm, fijos, con el sensor centrado | **Mucho: puede llegar antes que el agua** |
| **Repetición** agua, tapa y agua | `2·d`, `3·d`… | No, mientras `d` esté fuera de la zona ciega |
| **Boca de la corneta** | El largo de la corneta más unos 1 a 4 cm, en las de 15 cm o más | **Mucho, si cae fuera de la zona ciega** |

El módulo no entrega la señal completa: informa el **primer eco que supera su umbral**. Por eso importa más el orden de llegada que la intensidad. El agua puede dar un eco 30 dB más fuerte y perder igual contra uno débil que llegó antes.

**Zona ciega.** Una sola cápsula emite y recibe, y al principio no puede escuchar. Las fuentes no coinciden en dónde termina: 20 cm según la [hoja de datos](https://www.mikrocontroller.net/attachment/541933/JSN-SR04T-2.0.pdf), 23 según [Proto Supplies](https://protosupplies.com/product/jsn-sr04t-v3-0-waterproof-ultrasonic-range-finder/) y de 20 a 30 según [DroneBot Workshop](https://dronebotworkshop.com/waterproof-ultrasonic/). El programa descarta todo lo que da menos de 25 cm.

## 4. Sin corneta

Los 0 dB son el eco del agua a 126 cm del sensor, sin corneta. Cada 20 dB equivalen a 10 veces más señal. La línea punteada es el eco más débil que el módulo podría detectar (−24 dB), estimado a partir de su alcance publicado de 6 m.

### 4.1 Sensor en el centro

![Señales sin corneta, con el sensor en el centro](Images/ACU-001_Ecos_Centro_v0.3.png)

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

![Señales sin corneta, con el sensor a 20 cm del centro](Images/ACU-001_Ecos_Corrido_v0.3.png)

Hay silencio entre la zona ciega y el agua, así que el primer eco es el correcto en todos los niveles.

![Todos los niveles juntos: más oscuro es más intenso](Images/ACU-001_Mapa_v0.3.png)

En el mapa del centro se ven las franjas verticales de 35 y 70 cm, que no se mueven con el nivel. En las otras dos posiciones desaparecen.

![Mayor rebote de costado según la posición del sensor](Images/ACU-001_Posicion_v0.3.png)

El mejor lugar está entre **22 y 23 cm del centro**, con unos 8 dB de margen. Junto a la pared, a 28 cm, también queda por debajo del umbral, con casi 5 dB. A 12, 18 y 19 cm lo supera por poco.

### 4.3 El límite sin corneta

| Agua a (cm) | Nivel | Qué pasa |
|---|---|---|
| 28 o más | Hasta 100 % | Mide bien, con el sensor corrido |
| 28 a 25 | 100 a 103 % | Mide, en el límite. Muestra 100 % |
| 25 a 20 | 103 a 107 % | «Sin lectura» |
| Menos de 20 | Más de 107 % | Toma una repetición y muestra un nivel más bajo que el real |

Esos 3 cm son poco margen si los 28 son aproximados, si el flotante corta más arriba o si la zona ciega de ese módulo llega a 30 cm.

## 5. Cornetas: largo, boca y posición

Se probaron 24 cornetas en tres posiciones. La garganta es de 25 mm, el ancho del borde de la cápsula según Proto Supplies, y la curva es exponencial:

`Ø(z) = garganta · (boca / garganta)^(z / largo)`

![Algunas de las cornetas simuladas](Images/ACU-001_Perfiles_v0.3.png)

### 5.1 Qué pasa al alargarla

Todas con boca de 10 cm, a 10 cm del centro y con el tanque al 50 %:

![Señales según el largo de la corneta](Images/ACU-001_Ecos_Largo_v0.3.png)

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

Cada número es el eco falso más fuerte después de los 25 cm, sin agua a la vista. **Sirven las que quedan por debajo de −24 dB, marcadas con ✓.**

![Mayor eco falso según largo, boca y posición](Images/ACU-001_Comparacion_v0.3.png)

**Largo.** Es lo que decide. De 20 cm en adelante no sirve ninguna combinación.

**Boca.** Una boca más grande suele bajar el eco falso, aunque no de forma pareja. Con 15 cm de largo hace la diferencia: la de 7,5 cm no sirve, la de 10 queda en el límite, y las de 12,5 y 15 funcionan fuera del centro.

**Posición.**

| Posición | Resultado |
|---|---|
| Centro | Solo pasa una de las 24. Con la de 10 cm queda un rebote de costado a 40 cm, apenas sobre el umbral |
| A 10 cm del centro | **Las de 10 cm pasan con cualquier boca** |
| Al costado, con la boca a 1 cm de la pared | Casi igual que a 10 cm. Más expuesta a nervaduras, juntas o caños de la pared, que no se simularon |

### 5.3 La corneta recomendada

| Medida | Valor |
|---|---|
| Largo, de la cápsula a la boca | 100 mm |
| Garganta, diámetro interior | 25 mm. **Medir la cápsula propia** |
| Boca, diámetro interior | 100 mm (4 veces) |
| Diámetro a 25, 50 y 75 mm de la cápsula | 35, 50 y 71 mm |
| Posición | A 10 cm del centro |

![Señales con la corneta de 10 cm](Images/ACU-001_Ecos_Corneta10_v0.3.png)

No aparece ningún eco falso sobre el umbral entre los 20 cm y el agua. Por eso funciona aunque la zona ciega termine a los 20 cm.

![Intensidad del eco del agua](Images/ACU-001_Intensidad_v0.3.png)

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

## 6. Qué mostraría la página

![Nivel que mostraría la página según el nivel real](Images/ACU-001_Lectura_v0.3.png)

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

![Rebotes propios de un caño de 110 mm y 21 cm de largo](Images/ACU-001_Cano_v0.3.png)

No conviene. Un caño liso de 110 mm y 21 cm de largo genera rebotes propios de hasta 14 dB después de los 25 cm, sin dejar lugar para ver el agua. Con 160, 200 y 300 mm pasa lo mismo, con 5 a 10 dB.

## 8. Cómo montarlo y probarlo

### Montaje

- Cápsula apuntando derecho hacia abajo, lejos de la entrada de agua.
- Sin corneta: a 22 cm del centro, con la cara al ras de la tapa y sin bordes delante.
- Con corneta: boca al ras de la tapa por dentro, interior liso y sin escalones, cápsula centrada y sellada en la garganta.
- Vertical, con 1 o 2° de error como máximo si lleva corneta.
- Si la tapa es abovedada, evitar el centro es todavía más importante: también lo recomienda [APG](https://apgsensors.com/ultrasonic-sensor-mounting-tips/).
- Revisar cada tanto que no haya gotas ni telas de araña.

**Si la corneta colgara hacia adentro**, el sensor quedaría a 28 cm del agua y no se ganaría margen. Además, con el tanque lleno, la boca de la de 25 cm quedaría a 3 cm del agua, y las de 30 y 35 quedarían sumergidas.

### Datos para la página de configuración

| Dato | Sin corneta | Corneta de 10 cm | Corneta de 15 cm |
|---|---|---|---|
| `altura` | 140 cm | 150 cm | 155 cm |
| `offset` | 28 cm | 38 cm | 43 cm |
| `litros_total` | 539 | 539 | 539 |
| `litros` | 431 | 431 | 431 |

Conviene medir en el tanque: `altura` es la distancia de la cápsula al fondo, y `offset`, al agua con el tanque lleno.

### Pruebas, en este orden

| Prueba | Si la simulación acierta | Si no |
|---|---|---|
| 1. Sin corneta, a 22 cm del centro, con el tanque lleno | Marca unos 28 cm, estable | Pasar a la corneta de 10 cm |
| 2. La misma posición, con el tanque a medio llenar | La distancia real, con 2 cm de diferencia | Mover el sensor 2 o 3 cm y repetir |
| 3. Corneta en la mesa, apuntando a un lugar libre a más de 2 m | No marca nada fijo entre 20 y 45 cm | Detecta la boca: revisar escalones y sellado |
| 4. Corneta frente a una pared lisa a 38, 60, 100 y 150 cm de la cápsula | La distancia real, con 4 cm de diferencia pareja | Revisar la alineación |
| 5. Con osciloscopio, la señal amplificada en la placa del sensor | Los ecos de las figuras de este informe | Ajustar el umbral y el haz, y rehacer las gráficas |

La 5 es la única forma de medir la intensidad: el ESP-01 solo recibe el tiempo del primer eco.

### Cambios propuestos en el programa

Todavía no se hicieron.

1. **Lectura clavada:** avisar si la distancia no cambia durante muchas horas.
2. **Saltos imposibles:** descartar los cambios más rápidos que lo que puede entrar o salir por los caños.
3. **Tanque lleno:** si el nivel venía subiendo cerca del 100 % y la lectura desaparece o salta hacia atrás, mostrar «Lleno» hasta que vuelva a bajar de a poco.

## 9. Cómo se calculó y qué tan confiable es

Se resolvió la propagación del sonido a 40 kHz dentro de un cilindro cerrado, sumando sus modos de vibración. Los rebotes salen del cálculo, no se agregan a mano. La corneta se dividió en anillos de 0,5 mm.

**Comprobaciones:** el tanque calculado con dos métodos coincide dentro de 0,2 dB, y un caño recto, dentro de 0,4 dB. En la corneta recomendada, usar anillos de la mitad de alto cambia los resultados menos de 1 dB.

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

- **Si el módulo real detecta cada eco falso.** Depende de su umbral y de cuánto sonido emite hacia los lados, que el fabricante no publica. Con haces de 45° y 60°, el eco de la boca de la corneta de 30 cm sigue superando el umbral, por 6 a 15 dB, y el de la de 10 cm sigue por debajo. Sin corneta y a 20 cm del centro, el rebote de costado queda entre 4 dB por debajo y 2 dB por encima.
- **La ganancia de la corneta.** Con esos haces, el eco del agua con la de 10 cm baja hasta 32 dB. Al costado y con un haz de 45° llega a −12 dB, todavía sobre el umbral.
- **La corneta fuera del centro.** El cálculo desprecia una parte menor del sonido, el que vuelve torcido a la boca.

## 10. Archivos de `Simulacion/v0.3/`

Trae todo lo necesario para rehacer el informe. No depende de las versiones anteriores.

| Archivo | Uso |
|---|---|
| `modelo_ecos.py` | El tanque y el sensor. Las medidas están en las primeras líneas |
| `corneta.py` | La corneta: garganta, curva y cálculo |
| `grilla.py` | Las 24 cornetas en tres posiciones. El nivel lleno, los largos y las bocas están en las primeras líneas |
| `calcular.py`, `costado.py`, `fino.py` | Barridos de nivel y de posición |
| `graficar.py`, `graficar_v03.py` | Dibujan las gráficas |
| `ejecutar.py` | Corre todo, en unos 10 minutos. Necesita Python 3 con `numpy`, `scipy` y `matplotlib` |

## Fuentes

- [JSN-SR04T 2.0, hoja de datos](https://www.mikrocontroller.net/attachment/541933/JSN-SR04T-2.0.pdf)
- [JSN-SR04T V3.0, Proto Supplies](https://protosupplies.com/product/jsn-sr04t-v3-0-waterproof-ultrasonic-range-finder/)
- [JSN-SR04T, DroneBot Workshop](https://dronebotworkshop.com/waterproof-ultrasonic/)
- [Consejos de montaje, APG](https://apgsensors.com/ultrasonic-sensor-mounting-tips/)
