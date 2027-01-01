# Medidor de nivel de agua — ACU-001 — JSN-SR04T con corneta en un tanque de 70 × 140 cm — v0.2

## Control documental

| Campo | Valor |
|---|---|
| Documento | ACU-001 |
| Versión | v0.2: agrega la corneta. El estudio sin corneta está en la v0.1, que sigue vigente |
| Fecha | 31/12/2026 |
| Estado | Para revisión del usuario |
| Origen | Dibujo e indicaciones del usuario del 31/12/2026: corneta curva de 20 cm, garganta del ancho del sensor y boca 3 o 4 veces mayor |
| Qué no se verificó | **Son resultados de una simulación, no de mediciones.** Los supuestos están en §7 |

## 1. Conclusiones

1. **La corneta es una buena idea: pone el 90 % al alcance del sensor**, si se resuelve el punto 5. Montada sobre la tapa, aleja el sensor 20 cm del agua. Al 90 % el agua queda a 34 cm, fuera de la zona ciega.
2. **Concentra el sonido hacia abajo.** En la simulación, el eco del agua llega entre 25 y 33 dB más fuerte que sin corneta, y pasa a ser el más intenso de todos.
3. **Conviene la boca de 4 veces la garganta, 10 cm.** Con 3 veces, la boca devuelve un eco propio más fuerte y aparece otro falso a 37 cm.
4. **Ponerla a unos 10 cm del centro.** En el centro queda un eco falso débil a 51 cm, apenas por encima del umbral estimado.
5. **El punto a probar es el eco de la boca, a unos 21 cm.** Cae justo en el borde de la zona ciega. Si el módulo lo detecta, la página mostrará «Sin lectura» siempre (§4).

## 2. La corneta simulada

![Medidas de la corneta y montaje](Images/ACU-001_Corneta_v0.2.png)

| Medida | Valor | Origen |
|---|---|---|
| Largo, de la cápsula a la boca | 200 mm | Usuario |
| Diámetro interior en la garganta | 25 mm | El borde de la cápsula mide 25 mm, según [Proto Supplies](https://protosupplies.com/product/jsn-sr04t-v3-0-waterproof-ultrasonic-range-finder/). **Medir la propia** |
| Diámetro interior en la boca | 100 mm: 4 veces | Usuario: 3 o 4 veces |
| Curva | Exponencial: `Ø(z) = 25 · 4^(z/200)`, en mm | Usuario: «medio exponencial» |
| Montaje | Sobre la tapa, con la boca al ras por dentro | **Supuesto**, falta que el usuario lo confirme |

Si la corneta colgara **dentro** del tanque, no serviría para el 90 %: el agua quedaría a 14 cm del sensor y taparía la boca.

## 3. Ecos según el nivel

Igual que en la v0.1, los 0 dB son el eco del agua sin corneta con el tanque al 10 %. La línea punteada es el eco más débil que el módulo podría detectar, estimado. Los resultados de esta sección son con la corneta en el centro de la tapa.

![Señales con la corneta en el centro, para seis niveles](Images/ACU-001_Ecos_Corneta_v0.2.png)

| Nivel | Agua a (cm) | Eco principal con corneta (dB) | Sin corneta (dB) | Mejora (dB) |
|---|---|---|---|---|
| 10 % | 146 | 33,2 | 0,0 | 33 |
| 30 % | 118 | 35,6 | 2,8 | 33 |
| 50 % | 90 | 38,7 | 6,3 | 32 |
| 70 % | 62 | 42,4 | 11,4 | 31 |
| 80 % | 48 | 44,5 | 15,2 | 29 |
| 90 % | 34 | 46,5 | 21,6, en zona ciega | 25 |

![Intensidad del eco principal según el nivel](Images/ACU-001_Ganancia_v0.2.png)

- El rebote en la pared, que sin corneta superaba al agua por hasta 27 dB, ahora no la supera.
- Las repeticiones siguen siendo fuertes, pero llegan siempre **después** del agua. Hasta el 90 % no confunden la lectura.
- Quedan dos ecos fijos, que no dependen del nivel: el de la boca, a unos 21 cm, y uno débil a 51 cm.

![Mapa de señales sin corneta y con corneta: más oscuro es más intenso](Images/ACU-001_Mapa_v0.2.png)

## 4. El eco de la boca

Al salir de la corneta, una parte del sonido vuelve hacia el sensor. Esta es la señal sin agua a la vista:

![Eco propio de la corneta](Images/ACU-001_Boca_v0.2.png)

El módulo informa el **primer** eco que detecta. Entonces depende de dónde termina de verdad su zona ciega, y las fuentes no coinciden: 20 cm según la hoja de datos, 23 según Proto Supplies y [20 a 30 según DroneBot Workshop](https://dronebotworkshop.com/waterproof-ultrasonic/).

| Si el módulo empieza a escuchar a | Con la corneta de 20 cm |
|---|---|
| 25 cm o más | Lo más probable es que ignore la boca y mida el agua |
| 20 a 23 cm | Puede detectar la boca. Marcaría unos 21 cm, el programa lo descarta por ser menos de 25 y la página muestra «Sin lectura» |

No daría un nivel falso, pero tampoco mediría. **El programa no puede evitarlo**, porque el módulo no informa los ecos siguientes. Las salidas posibles son:

- **Acortar la corneta a 15 cm.** El eco de la boca pasa a unos 17 cm, más adentro de la zona ciega, aunque es más fuerte y su cola llega hasta los 25 cm. Al 90 % el agua queda a 29 cm, con menos margen.
- **Redondear el borde de la boca** hacia afuera, para que el sonido salga de a poco. No se simuló.

## 5. Lectura y posición en la tapa

![Nivel que mostraría la página](Images/ACU-001_Lectura_v0.2.png)

| Posición | Resultado simulado, corneta de 20 cm e ignorando la boca |
|---|---|
| Centro | Riesgo de quedar clavada en 51 cm con menos de 75 % de agua. El eco falso supera el umbral estimado por solo 6 dB |
| **A 10 cm del centro** | **Correcta entre el 6 % y el 87 %**, con 1 cm de diferencia. Entre el 88 y el 90 %, el eco del agua es 66 dB más fuerte que cualquier otro cercano, pero la cola del eco de la boca, a 27 cm, supera el umbral por unos 4 dB y podría confundir al módulo |

Por encima del 91 % la lectura puede fallar. Con la corneta de 15 cm, la simulación da errores de 5 a 8 cm entre el 83 y el 87 %, por restos del eco de la boca.

**Comparación de bocas**, sin agua, a 10 cm del centro y con 20 cm de largo:

| Boca | Eco de la boca | Otros ecos falsos, después de 25 cm |
|---|---|---|
| 75 mm: 3 veces | 8 dB a 22 cm | −22 dB a 37 cm. Con el tanque casi lleno, hasta −10 dB a 30 cm |
| 87,5 mm: 3,5 veces | −4 dB a 20 cm | −21 dB a 26 cm |
| **100 mm: 4 veces** | **−4 dB a 21 cm** | **Ninguno sobre el umbral**; −20 dB a 27 cm con el tanque casi lleno |

## 6. Cómo armarla y probarla

**Armado**

- Interior liso, sin escalones. En impresión 3D, con la boca apoyada en la cama y lijado por dentro.
- Cápsula centrada y sellada en la garganta, sin bordes delante de la cara.
- Boca al ras de la tapa por dentro, a unos 10 cm del centro y lejos de la entrada de agua.
- **Bien vertical, con 1 o 2° de error como máximo.** El haz se cierra a unos 7° en total (estimado por el tamaño de la boca), y si está torcido el eco no vuelve a la corneta.
- Revisar cada tanto que no haya gotas ni telas de araña adentro.

**Pruebas en la mesa, antes de perforar la tapa**

| Prueba | Resultado esperado | Si no pasa |
|---|---|---|
| Corneta apuntando a un lugar libre a más de 2 m | No marca nada fijo entre 20 y 30 cm | Detecta la boca: probar 15 cm de largo o redondear el borde |
| Pared lisa a 35, 60, 100 y 150 cm de la cápsula, bien de frente | La distancia real, con 2 cm de diferencia | Revisar alineación y sellado |
| Inclinar la corneta 2 y 5° | Se pierde el eco | Define cuánto cuidado pide el montaje |

**Datos para la página de configuración**

| Dato | Corneta de 20 cm | Corneta de 15 cm |
|---|---|---|
| `altura` | 160 cm | 155 cm |
| `offset`, con el 100 % de la página en 126 cm de agua | 34 cm | 29 cm |
| `litros_total` | 539 | 539 |
| `litros` | 485 | 485 |

Conviene medir `altura` en el tanque: es la distancia de la cápsula al fondo.

## 7. Cómo se calculó y qué tan confiable es

Es el mismo cálculo de la v0.1, con la corneta dividida en 400 anillos de 0,5 mm. Con un caño recto dio lo mismo que el método anterior, con hasta 0,4 dB de diferencia. Con anillos de la mitad de alto, los ecos propios de la corneta cambian menos de 1 dB.

**Lo más firme:** los 34 cm al 90 %, la posición de los ecos y que la corneta favorece al agua frente a los rebotes en la pared.

**Lo menos firme:**

- **La mejora de 25 a 33 dB.** Supone una cápsula ideal, paredes lisas y agua quieta. En la práctica puede ser bastante menor.
- **El umbral del módulo y el final de su zona ciega.** El fabricante no los publica con precisión, y de eso depende §4.
- **La corneta corrida del centro.** El cálculo desprecia una parte menor del sonido que vuelve torcida a la boca.

Los demás supuestos (22 °C, haz de 75°, paredes sin pérdidas) están en la v0.1, §7.

## 8. Archivos nuevos de `Simulacion/`

| Archivo | Uso |
|---|---|
| `corneta.py` | El cálculo. Largo, garganta, boca y curva están en las primeras líneas |
| `calcular_corneta.py`, `graficar_corneta.py` | Barridos y gráficas |
| `ejecutar_corneta.py` | Corre todo. Necesita haber corrido antes `ejecutar.py` |

## Fuentes

- [JSN-SR04T 2.0, hoja de datos](https://www.mikrocontroller.net/attachment/541933/JSN-SR04T-2.0.pdf)
- [JSN-SR04T V3.0, Proto Supplies](https://protosupplies.com/product/jsn-sr04t-v3-0-waterproof-ultrasonic-range-finder/)
- [JSN-SR04T, DroneBot Workshop](https://dronebotworkshop.com/waterproof-ultrasonic/)
