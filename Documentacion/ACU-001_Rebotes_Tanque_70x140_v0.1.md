# Medidor de nivel de agua — ACU-001 — Rebotes del JSN-SR04T en un tanque de 70 × 140 cm — v0.1

## Control documental

| Campo | Valor |
|---|---|
| Documento | ACU-001 |
| Versión | v0.1 (primera versión) |
| Fecha | 31/12/2026 |
| Estado | Para revisión del usuario |
| Origen | Pedido del usuario del 31/12/2026. Medidas del tanque: 70 cm de diámetro y 140 cm de alto |
| Qué no se verificó | **Son resultados de una simulación, no de mediciones.** No se probó con un sensor ni con un tanque reales. Los supuestos están en §7 |

## 1. Conclusiones

1. **Con el sensor al ras de la tapa no se puede medir hasta el 90 %.** Al 90 % el agua queda a 14 cm, y el JSN-SR04T no ve a menos de 20 a 25 cm. El máximo medible es **82 %** (115 cm de agua).
2. **Por encima de ese nivel, el error parece una lectura buena.** Con el tanque al 90 %, el sensor recibe la repetición del eco a 28 cm y la página mostraría 80 %.
3. **El centro de la tapa es el peor lugar.** La pared redonda concentra los rebotes justo ahí. Llegan hasta 27 dB más fuertes que el eco del agua, y algunos llegan antes que él.
4. **Conviene correr el sensor a unos 22 cm del centro**, es decir, a 13 cm de la pared. En la simulación completa, hecha a 20 cm, el primer eco ya es siempre el del agua entre el 6 % y el 82 %; a 22 cm hay más margen.
5. **No conviene subir el sensor con un caño liso.** Los rebotes dentro del caño tapan la medición (§5).
6. Para llegar al 90 % de verdad, lo más directo es **otro sensor estanco con zona ciega corta**, como el A02YYUW, de 3 cm (§6).

## 2. Qué señales vuelven al sensor

![Los cuatro recorridos principales](Images/ACU-001_Recorridos_v0.1.png)

| Señal | Distancia que marcaría | ¿Molesta? |
|---|---|---|
| **Eco principal** | `d`, la distancia real al agua | Es la que se busca |
| **Pared y agua** | `√(d² + s²)`, con `s` = distancia a la pared | Poco: siempre llega después del principal |
| **De costado**, sin tocar el agua | 35 y 70 cm, fijos, con el sensor centrado | **Mucho: llega antes que el agua** si el nivel es bajo |
| **Repetición** agua, tapa y agua | `2·d`, `3·d`… | **Mucho si `d` cae en la zona ciega**: pasa a ser el primer eco visible |

El módulo no entrega la señal completa. Mide el tiempo hasta el **primer eco que supera su umbral**. Por eso importa más el orden de llegada que la intensidad: un rebote muy fuerte que llega tarde no cambia la lectura, y uno débil que llega antes sí.

## 3. Ecos según el nivel, con el sensor en el centro

Los 0 dB son el eco del agua con el tanque al 10 %. Cada 20 dB equivalen a 10 veces más señal. La línea punteada es el eco más débil que el módulo podría detectar, estimado a partir de su alcance publicado de 6 m.

![Señales con el sensor en el centro, para seis niveles](Images/ACU-001_Ecos_Centro_v0.1.png)

| Nivel | Agua a (cm) | Eco principal (dB) | Pared y agua (dB) | Llega a (cm) | Repetición (dB) | Llega a (cm) | Lectura simulada (cm) |
|---|---|---|---|---|---|---|---|
| 10 % | 126 | 0,0 | 26,9 | 130,8 | −8,8 | 252 | **34,9** ✗ |
| 30 % | 98 | 2,8 | 29,1 | 104,1 | −5,4 | 196 | **34,9** ✗ |
| 50 % | 70 | 6,3 | 30,7 | 78,3 | −1,2 | 140 | **34,9** ✗ |
| 70 % | 42 | 11,4 | 28,6 | 54,7 | 4,4 | 84 | **34,9** ✗ |
| 80 % | 28 | 15,2 | 23,0 | 44,8 | 8,6 | 56 | 28,0 ✓ |
| 90 % | 14 | 21,6 | 12,6 | 37,7 | 15,2 | 28 | **28,0** ✗ |

![Intensidad de cada señal según el nivel](Images/ACU-001_Intensidad_v0.1.png)

- El eco principal **se fortalece** al llenarse el tanque, porque recorre menos distancia: gana unos 22 dB entre el 10 % y el 90 %.
- El rebote en la pared supera al principal porque la pared redonda actúa como un espejo curvo y lo enfoca en el centro.
- Los rebotes de costado son más débiles (−6 dB a 35 cm y −9 dB a 70 cm), pero están unos 15 a 18 dB por encima del umbral. Si el módulo real los detecta, la lectura queda **clavada en 35 cm**, que la página muestra como 75 %.

Este es el caso ideal: tanque perfectamente redondo y sensor centrado al milímetro. Con 1 cm de corrimiento, el rebote de 35 cm baja a −22 dB, casi en el umbral, pero el de 70 cm sigue en −9 dB.

## 4. Ecos con el sensor corrido del centro

![Señales con el sensor a 20 cm del centro](Images/ACU-001_Ecos_Corrido_v0.1.png)

Ahora hay silencio entre la zona ciega y el agua, así que el primer eco es el correcto. El rebote en la pared cercana llega casi junto con el principal, y la diferencia simulada es de hasta unos 2 cm.

![Todos los niveles juntos: más oscuro es más intenso](Images/ACU-001_Mapa_v0.1.png)

En el mapa se ven las dos franjas verticales de 35 y 70 cm del sensor centrado. No se mueven con el nivel, y desaparecen al correr el sensor.

![Rebote de costado según la posición del sensor](Images/ACU-001_Posicion_v0.1.png)

El mejor lugar está entre **22 y 23 cm del centro**, con unos 8 dB de margen por debajo del umbral. A 12, 18 y 19 cm el rebote vuelve a superarlo por poco.

![Nivel que mostraría la página según el nivel real](Images/ACU-001_Lectura_v0.1.png)

A la derecha de cada gráfica está el problema del tanque casi lleno, que **no depende de la posición**:

| Nivel real | Agua a (cm) | Qué pasa |
|---|---|---|
| Hasta 82 % | 25 o más | Mide bien, con el sensor corrido |
| 82 a 86 % | 25 a 20 | El programa descarta la lectura y muestra «Sin lectura» |
| Más de 86 % | Menos de 20 | Toma un rebote o una repetición y muestra entre 72 y 81 %, o por momentos «Sin lectura»: **parece que el nivel baja** |

La mediana de 5 lecturas no lo corrige, porque las 5 repiten el mismo error.

## 5. ¿Sirve subir el sensor con un caño?

Para medir el 90 % habría que subir la cara del sensor 11 cm sobre la tapa como mínimo, o **21 cm para dejar los 35 cm recomendados**. Lo primero que uno haría es usar un caño de PVC, así que se simuló, centrado en la tapa y sin agua a la vista:

![Rebotes propios de un caño de 110 mm](Images/ACU-001_Cano_v0.1.png)

El caño genera sus propios rebotes, de hasta 14 dB a partir de los 25 cm. Es más que el eco del agua en casi todo el tanque, y el módulo leería siempre una distancia falsa. Con 160, 200 y 300 mm pasa lo mismo, con 5 a 10 dB. Un caño corto solo podría servir forrado por dentro con material absorbente que aguante la humedad, y eso no se simuló.

## 6. Cómo medir en este tanque

| Opción | Hasta qué nivel | Qué hace falta | Opinión |
|---|---|---|---|
| **A.** JSN-SR04T al ras, a 22 cm del centro | 82 % | Mover el sensor y agregar el control de tanque lleno | **Recomendada si alcanza con saber «más de 82 %»** |
| **B.** A02YYUW al ras, a 22 cm del centro | 90 % y más | Comprar el sensor y adaptar el programa: envía la distancia por puerto serie a 9600 baudios | **Recomendada si hay que medir el 90 %** |
| **C.** A, más un flotante al 90 % | 82 %, y aviso al 90 % | Un flotante y una entrada libre en el ESP-01 | Buena para cortar una bomba |
| **D.** JSN-SR04T sobre un caño forrado | 90 % | Pruebas con el material absorbente | Solo como ensayo |

### Montaje

- Cápsula a 22 cm del centro, apuntando derecho hacia abajo y lejos de la entrada de agua.
- Cara de la cápsula al ras de la tapa o apenas por debajo, sin bordes delante.
- Si la tapa es abovedada, evitar el centro es todavía más importante: también lo recomienda [APG](https://apgsensors.com/ultrasonic-sensor-mounting-tips/).

### Datos para la página de configuración (opción A)

| Dato | Valor | Resultado |
|---|---|---|
| `altura` | 140 cm | Distancia de la cápsula al fondo. Medirla en el tanque |
| `offset` | 25 cm como mínimo, 35 cm con margen | El 100 % de la página equivale a 115 o 105 cm de agua |
| `litros_total` | 539 | π · (35 cm)² · 140 cm: 3,85 litros por cm |
| `litros` | 443 con 25 cm, 404 con 35 cm | Litros efectivos |

El 90 % del tanque son 126 cm de agua y 485 litros.

### Cambios propuestos en el programa

Todavía no se hicieron.

1. **Tanque lleno.** Si el nivel venía subiendo cerca del máximo y la lectura salta hacia atrás o desaparece, mostrar «Lleno, más de 82 %» hasta que vuelva a bajar de a poco.
2. **Saltos imposibles.** Descartar los cambios más rápidos que lo que puede entrar o salir por los caños.
3. **Lectura clavada.** Avisar si la distancia queda fija cerca de 35 o 70 cm durante muchas horas.

## 7. Cómo se calculó y qué tan confiable es

Se resolvió la propagación del sonido a 40 kHz dentro de un cilindro cerrado, sumando sus modos de vibración. Los rebotes salen del cálculo, no se agregan a mano. El caño se calculó con un segundo método, y los dos coincidieron dentro de 0,2 dB cuando se aplicaron al mismo tanque.

| Dato | Valor | Origen |
|---|---|---|
| Frecuencia y pulso | 40 kHz, 8 ciclos | [Hoja de datos](https://www.mikrocontroller.net/attachment/541933/JSN-SR04T-2.0.pdf) |
| Ángulo total del haz | 75° | [Hoja de datos](https://www.mikrocontroller.net/attachment/541933/JSN-SR04T-2.0.pdf). Se supuso que es a −6 dB |
| Zona ciega | 20 cm; el programa usa 25 | Hoja de datos. [Proto Supplies](https://protosupplies.com/product/jsn-sr04t-v3-0-waterproof-ultrasonic-range-finder/) indica 23 |
| Umbral de detección | −24 dB | **Estimado**: el eco de una superficie plana a 6 m |
| Ancho de banda de la cápsula | 4 kHz | **Supuesto** |
| Pared, tapa y agua | Lisas y sin pérdidas | **Supuesto**: exagera los rebotes, sobre todo los más tardíos |
| Aire | 22 °C y 95 % de humedad | Supuesto. Da 1,1 dB de pérdida por metro |

**Lo más firme:** el límite de 82 %, las repeticiones a `2·d`, los tiempos de llegada y que el centro concentra los rebotes. Dependen de la geometría.

**Lo menos firme:** si el módulo real detecta el rebote de costado. Depende de cuánto sonido emite la cápsula hacia los lados y de su umbral, que el fabricante no publica. Se repitió el cálculo con haces de 45° y 60°: en el centro siempre supera el umbral, por 18 dB o más, y a 20 cm del centro queda entre 4 dB por debajo y 2 dB por encima. Una tapa curva o una pared con nervaduras también lo cambian.

## 8. Pruebas para confirmarlo

Con 5 V de un cargador cerrado y anotando la distancia que muestra la página:

| Prueba | Si la simulación acierta |
|---|---|
| Tanque con menos de 70 cm de agua, sensor en el centro | Queda clavado cerca de 35 o de 70 cm |
| Mismo nivel, sensor a 22 cm del centro | Marca la distancia real, con 2 cm de diferencia como máximo |
| Sensor corrido, subir el agua hasta 14 cm de la cápsula | Al pasar de 20 cm, la lectura salta hacia atrás; a 14 cm marca cerca de 28 |
| Con osciloscopio, ver la señal amplificada en la placa del sensor | Se ven los mismos ecos de §3. Es la única forma de medir su intensidad: el ESP-01 solo recibe el tiempo del primero |

Con esos datos se ajustan el umbral y el haz, y se rehacen las gráficas.

## 9. Archivos de `Simulacion/`

| Archivo | Uso |
|---|---|
| `modelo_ecos.py` | El cálculo. Las medidas del tanque y del sensor están en las primeras líneas |
| `calcular.py` | Hace los barridos de nivel y de posición |
| `graficar.py` | Dibuja las gráficas |
| `ejecutar.py` | Corre todo. Necesita Python 3 con `numpy`, `scipy` y `matplotlib` |

Si cambian las medidas, los recorridos dibujados y los rótulos de 35 y 70 cm de `graficar.py` se ajustan a mano.

## Fuentes

- [JSN-SR04T 2.0, hoja de datos](https://www.mikrocontroller.net/attachment/541933/JSN-SR04T-2.0.pdf)
- [JSN-SR04T V3.0, Proto Supplies](https://protosupplies.com/product/jsn-sr04t-v3-0-waterproof-ultrasonic-range-finder/)
- [JSN-SR04T, DroneBot Workshop](https://dronebotworkshop.com/waterproof-ultrasonic/): lecturas falsas por debajo de 20 a 30 cm
- [A02YYUW, DFRobot](https://wiki.dfrobot.com/_A02YYUW_Waterproof_Ultrasonic_Sensor_SKU_SEN0311): zona ciega de 3 cm, alcance de 4,5 m
- [Consejos de montaje, APG](https://apgsensors.com/ultrasonic-sensor-mounting-tips/)
