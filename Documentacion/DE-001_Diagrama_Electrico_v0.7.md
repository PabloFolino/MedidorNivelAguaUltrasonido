# Medidor de nivel de agua — DE-001 — Diagrama eléctrico — v0.7

## Control documental

| Campo | Valor |
|---|---|
| Documento | DE-001 |
| Versión | v0.7 (reemplaza a v0.6, que se conserva) |
| Fecha | 30/12/2026 |
| Para qué sirve | Armar otros equipos (§1 a §6) y describir el que ya existe (§8) |
| Estado | **Esquema para armar: completo.** Coincide con el programa 2.5 y con los nombres impresos en las placas. No se armó todavía un equipo nuevo con él. **Equipo existente:** divisor confirmado; falta comprobar que el cable de la unión llegue a RX (§8) |
| Origen | Código, respuestas del usuario, seis fotos del equipo armado y seis de los módulos sueltos (28/12/2026) |
| Cambios | Sensor JSN-SR04T como reemplazo del HC-SR04 (§2.1). El esquema no cambia: usa los mismos cuatro cables y el mismo divisor |

> **Corrección importante.** La v0.3 indicaba mal dónde está RX: decía que la fila del borde era GND, GPIO2, GPIO0 y RX, y que el pin recuadrado era GND. **La fila del borde es TX, EN, RST y 3V3, y el pin recuadrado es TX.** Lo que decía la v0.3 llevaba a confundir RX con 3V3. Vale la ubicación del §3.

## 1. Esquema para armar

![Esquema para armar un equipo](Images/DE-001_Esquema_Para_Armar_v0.4.svg)

Sirve igual para el tanque principal y para el secundario: solo cambia la configuración del programa.

## 2. Conexiones, cable por cable

| Cable | Desde | Hasta | Señal |
|---|---|---|---|
| 1 | Cargador, + | Regulador, VIN | 5 V |
| 2 | Cargador, + | HC-SR04, Vcc | 5 V |
| 3 | Cargador, − | GND común | 0 V |
| 4 | Regulador, GND | GND común | 0 V |
| 5 | Regulador, OUT | ESP-01, 3V3 | 3,3 V |
| 6 | Regulador, OUT | ESP-01, EN | 3,3 V: habilita el módulo |
| 7 | ESP-01, GND | GND común | 0 V |
| 8 | HC-SR04, Gnd | GND común | 0 V |
| 9 | ESP-01, IO0 | HC-SR04, Trig | Disparo de 3,3 V |
| 10 | HC-SR04, Echo | Una punta de R1 (2,7 kΩ) | Eco de 5 V |
| 11 | Unión de R1 y R2 | ESP-01, RX | Eco reducido a 3,18 V |
| 12 | La otra punta de R2 (4,7 kΩ) | GND común | 0 V |

C1 (recomendado): el + a 3V3 y el − a GND, lo más cerca posible del ESP-01.

**Sin conectar:** TX, IO2 y RST del ESP-01.

### 2.1 Con el sensor JSN-SR04T

Reemplaza al HC-SR04 **con las mismas conexiones**: donde el esquema dice HC-SR04 va la plaqueta del JSN-SR04T, y la cápsula se enchufa en ella con su cable.

| Cable | Borne del HC-SR04 | Borne del JSN-SR04T |
|---|---|---|
| 2 | Vcc | 5V |
| 9 | Trig | Trig (puede decir también RX) |
| 10 | Echo | Echo (puede decir también TX) |
| 8 | Gnd | GND |

**Guiarse por los nombres impresos en la plaqueta.** El «RX» y el «TX» que puede traer impresos son del modo serie, que no se usa: Echo va igual al divisor, y de ahí al RX del ESP-01.

- **Alimentarlo con 5 V y mantener el divisor en Echo** (§5).
- **Dejar libres los contactos de modo**, como viene de fábrica. Con una resistencia o un puente cambia a otro modo y el programa no lo puede leer.
- **Solo la cápsula es estanca.** La plaqueta y el ESP-01 van en una caja cerrada, lejos del vapor. El cable suele traer unos 2,5 m.
- La cápsula tiene que quedar a **más de 25 cm del agua con el tanque lleno**, derecha hacia abajo y lejos de paredes, caños y flotante: su haz es de unos 75° en total.
- En el programa hay que elegir **JSN-SR04T** en Configuración ([DT-FW-001 §4.5](DT-FW-001_Firmware_y_Algoritmos_v0.8.md)).

**Dentro de un caño.** Probar primero sin él. Si hace falta para evitar rebotes, tiene que llegar casi hasta el fondo, ser liso, ancho y de una sola pieza, con agujeros abajo para que entre el agua y uno arriba para el aire. Un tramo corto alrededor de la cápsula no sirve: puede medir la punta del caño. **No se probó con este sensor.**

## 3. Dónde está cada pin

![Ubicación de los pines](Images/DE-001_Pines_v0.4.svg)

| ESP-01, de atrás | HC-SR04, de frente |
|---|---|
| ![Pines del ESP-01](Images/DE-001_Foto_ESP01_Pines_v0.4.jpg) | ![Pines del HC-SR04](Images/DE-001_Foto_HC-SR04_v0.4.jpg) |

| Regulador, cara de los capacitores | Regulador, cara del integrado |
|---|---|
| ![Bornes del regulador](Images/DE-001_Foto_Regulador_Pines_v0.4.jpg) | ![Integrado AMS1117](Images/DE-001_Foto_Regulador_Integrado_v0.4.jpg) |

En el ESP-01, los nombres impresos están en el mismo orden que los pines: la fila RX, IO0, IO2 y GND es la de adentro, y la fila 3V3, RST, EN y TX es la del borde. Coincide con dos modelos publicados del módulo (§9).

**Si se compran módulos de otra marca, guiarse por los nombres impresos en ellos**, porque el orden de los bornes puede cambiar, sobre todo en el regulador.

## 4. Lista de materiales

| Ref. | Componente | Cantidad | Detalle |
|---|---|---|---|
| — | Cargador cerrado de 5 V CC | 1 | 1 A o más. Reemplaza a la placa de 220 V abierta (§7) |
| U1 | Regulador AMS1117-3.3 en placa | 1 | El usado dice HW-764; bornes VIN, OUT y GND |
| U2 | ESP-01 | 1 | De 1 MB de memoria |
| U3 | JSN-SR04T (estanco) o HC-SR04 | 1 | Alimentado con 5 V (§2.1) |
| R1 | Resistencia de **2,7 kΩ** | 1 | 1/4 W, 5 %. Rojo, violeta, rojo, dorado |
| R2 | Resistencia de **4,7 kΩ** | 1 | 1/4 W, 5 %. Amarillo, violeta, rojo, dorado |
| C1 | Capacitor de 100 µF, 10 V o más | 1 | Recomendado: ayuda en los picos de consumo del WiFi |
| — | Zócalo hembra de 2 × 4 contactos, paso 2,54 mm | 1 | Permite sacar el ESP-01 para programarlo |

## 5. El divisor de tensión

El sensor entrega el eco en 5 V, y el ESP8266 admite 3,6 V como máximo. Las dos resistencias bajan esa tensión:

```
Echo (5 V) ──[ R1 2,7 kΩ ]──┬──[ R2 4,7 kΩ ]── GND
                            │
                            └── RX del ESP-01

V(RX) = 5 V · R2 / (R1 + R2) = 5 · 4,7 / (2,7 + 4,7) = 3,18 V
Corriente = 5 V / 7,4 kΩ = 0,68 mA
```

| Caso | Tensión en RX | ¿Sirve? |
|---|---|---|
| Valores nominales, 5 V | 3,18 V | Sí |
| Peor caso alto: 5,25 V y resistencias con 5 % de error | 3,45 V | Sí, menor que 3,6 V |
| Peor caso bajo: 4,75 V y resistencias con 5 % de error | 2,91 V | Sí, mayor que 2,48 V |
| R1 y R2 invertidas | 1,82 V | **No:** no alcanza para detectar el eco |
| Sin divisor | 5 V | **No:** puede dañar el ESP-01 |

El ESP8266 reconoce un nivel alto desde 0,75 · 3,3 V = 2,48 V.

**TRIG no lleva divisor:** la señal sale del ESP-01 con 3,3 V hacia el sensor.

## 6. Armado y primera prueba

1. **Medir las dos resistencias sueltas** con el tester: unos 2,7 kΩ y 4,7 kΩ.
2. Armar el circuito sin alimentación y **sin poner el ESP-01**.
3. Todavía sin alimentación, medir en ohms sobre el zócalo:
   - entre Echo del sensor y RX: unos 2,7 kΩ;
   - entre RX y GND: unos 4,7 kΩ;
   - entre 3V3 y GND: que no haya cortocircuito.
4. Conectar los 5 V y medir en el zócalo, entre 3V3 y GND: de 3,2 a 3,4 V. **Si no da eso, no colocar el ESP-01.**
5. Desconectar los 5 V. Programar el ESP-01 fuera del equipo (abajo).
6. Colocar el ESP-01 haciendo coincidir 3V3 y GND con los contactos medidos en el paso 4. Puesto al revés, se puede dañar.
7. Conectar los 5 V. A los pocos segundos aparece la red propia del equipo.
8. Poner un objeto a 40, 65 y 90 cm, y comparar con la página.

Las piezas conectadas pueden bajar un poco las mediciones en ohms del paso 3.

### Conexión para programar

Con el ESP-01 fuera del equipo y un adaptador USB-serie **de 3,3 V**:

| ESP-01 | Conectar a |
|---|---|
| 3V3 y EN | 3,3 V. Muchos adaptadores no entregan corriente suficiente: conviene un regulador como U1 |
| GND | GND del adaptador y de la fuente de 3,3 V |
| TX | RX del adaptador |
| RX | TX del adaptador, con señal de 3,3 V |
| IO0 | GND, solo para cargar. Después se quita |

Las órdenes de carga están en [DT-FW-001 §11.2](DT-FW-001_Firmware_y_Algoritmos_v0.8.md).

### Por qué se usan estos pines

- **IO0 para Trig y RX para Echo:** así lo define el programa en `src/sensor.h`.
- **Echo no va a IO2:** ese pin debe estar en alto o suelto al encender, y Echo está en bajo cuando el sensor no mide. **Podría impedir el arranque.**
- **RX se comparte con la carga del programa.** Por eso hay que sacar el ESP-01, o desconectar Echo, para programar.
- **IO0 en bajo al encender** pone al ESP-01 en modo de carga. Si un equipo nuevo no arranca, comprobar que Trig no esté uniendo IO0 a GND.

## 7. Alimentación y seguridad

**Consumo:**

| Componente | Corriente | Fuente del dato |
|---|---|---|
| HC-SR04 | 15 mA típico, 20 mA máximo | Manual del HC-SR04 |
| ESP8266 | 80 mA promedio; fuente recomendada de 500 mA | Guía de diseño de Espressif |
| AMS1117 | 5 mA típico, 10 mA máximo, propios | Hoja de datos del AMS1117 |

El regulador entrega hasta 800 mA y necesita hasta 1,3 V más en la entrada que en la salida. Por eso los 5 V no deben bajar de **4,6 V** en VIN. Con un cable largo, medirlo con el equipo funcionando.

**Para los equipos nuevos, no poner 220 V en la caja del sensor.** Usar un cargador cerrado en un lugar seco y llevar solo los 5 V.

**El equipo existente tiene la fuente de 220 V abierta dentro de la caja**, y en las fotos se ven terminales y tornillos con óxido y restos de sellador. El ESP-01 suelto también tiene depósitos en los pines. Recomendaciones:

1. **No volver a instalarlo como está.**
2. Cambiar la fuente por el cargador externo.
3. Si aun así la fuente queda en la caja, ponerla en un compartimiento estanco, separada de la baja tensión y con fusible.
4. En cualquier caso, alimentar desde un circuito con disyuntor diferencial.

El HC-SR04 común no es estanco: la condensación del tanque puede dañarlo. Por eso se reemplaza por el JSN-SR04T.

## 8. El equipo que ya existe

![Vista general del equipo abierto](Images/DE-001_Foto_Conjunto_v0.3.jpg)

Tiene los mismos componentes que el esquema del §1. La diferencia es la fuente: una placa de 220 V a 5 V dentro de la caja, en lugar del cargador.

| Fuente, de arriba | Fuente, de abajo |
|---|---|
| ![Fuente, cara de componentes](Images/DE-001_Foto_Fuente_Arriba_v0.4.jpg) | ![Fuente, cara de soldaduras](Images/DE-001_Foto_Fuente_Abajo_v0.4.jpg) |

| Parte | Qué se ve en las fotos | Certeza |
|---|---|---|
| Fuente | «5V» en el transformador, 470 µF y 16 V en el capacitor de salida, bornes «AC IN» y «OUT» + y − | **Sin marca, modelo ni corriente en ninguna de las dos caras** |
| Regulador | «AMS1117 3.3» y «HW-764»; bornes VIN, OUT y GND. Trae cuatro capacitores y un LED | Confirmado. No se lee el valor de los capacitores |
| Sensor | «HC-SR04»; bornes Vcc, Trig, Echo y Gnd | Confirmado |
| Módulo WiFi | Nombres de los ocho pines | Confirmado |
| R1, del lado del cable verde | Rojo, violeta, rojo | 2,7 kΩ, del lado de Echo. Confirmado por el usuario |
| R2 | Amarillo, violeta, rojo | 4,7 kΩ. Valor confirmado por el usuario; que va a GND, según el esquema |
| Cable azul | Sale de la unión de R1 y R2 y entra por la punta donde están RX y 3V3 | Que sale de la unión: confirmado por el usuario. Que llega a RX: compatible con la foto, falta comprobar |

![Divisor del equipo existente](Images/DE-001_Foto_Divisor_v0.3.jpg)

### Qué falta comprobar

Solo que el cable de la unión llegue a RX (S4). Los valores y la posición de las resistencias ya están confirmados (S3). Alcanza con una de estas dos formas:

| Forma | Cómo | Resultado esperado |
|---|---|---|
| Con el equipo funcionando | Mover un objeto delante del sensor y mirar la página | La distancia cambia. El programa lee el eco solo en GPIO3 (RX), así que eso confirma el pin |
| Con el tester, en ohms | Equipo desenchufado, sin tocar la fuente y con el ESP-01 afuera: medir entre Echo y el contacto RX del zócalo | Unos 2,7 kΩ |

Para la primera forma, alimentar con 5 V de un cargador cerrado y **no con la fuente de 220 V de la caja** (§7). RX es el pin de adentro, en la misma punta que 3V3 (§3).

## 9. Fuentes

- [Hoja de datos del ESP8266EX](https://documentation.espressif.com/0a-esp8266ex_datasheet_en.html), Espressif: niveles lógicos y tensión máxima.
- [Guía de diseño de hardware del ESP8266](https://documentation.espressif.com/esp8266_hardware_design_guidelines_en.pdf), Espressif.
- [Selección del modo de arranque del ESP8266](https://docs.espressif.com/projects/esptool/en/latest/esp8266/advanced-topics/boot-mode-selection.html), Espressif.
- [Hoja de datos del AMS1117](https://files.waveshare.com/upload/b/b8/AMS1117-datasheet.pdf).
- [Manual del HC-SR04](https://web.eece.maine.edu/%7Ezhu/book/lab/HC-SR04%20User%20Manual.pdf).
- JSN-SR04T V3.0: [Proto Supplies](https://protosupplies.com/product/jsn-sr04t-v3-0-waterproof-ultrasonic-range-finder/) y [hoja de datos](https://www.laskakit.cz/user/related_files/jsn-sr04t-3_0-2.pdf).
- Medición dentro de un caño: [APG Sensors](https://apgsensors.com/the-art-of-the-stilling-well-blog/) y [MaxBotix](https://www.maxbotix.com/Tutorials/124.htm).
- Posición de los pines del ESP-01: [biblioteca oficial de KiCad](https://gitlab.com/kicad/libraries/kicad-footprints/-/blob/master/RF_Module.pretty/ESP-01.kicad_mod) y [kicad-ESP8266](https://github.com/jdunmire/kicad-ESP8266).
- Fotos originales: carpeta `Fotos/` del proyecto.
