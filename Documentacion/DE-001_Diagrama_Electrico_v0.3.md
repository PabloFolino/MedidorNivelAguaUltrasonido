# Medidor de nivel de agua — DE-001 — Diagrama eléctrico — v0.3

## Control documental

| Campo | Valor |
|---|---|
| Documento | DE-001 |
| Versión | v0.3 (reemplaza a v0.2, que se conserva) |
| Fecha | 28/12/2026 |
| Estado | **Preliminar.** Los componentes se identificaron en fotos; falta medir el divisor y el pin de ECHO con el tester (§4) |
| Origen | Código, respuestas del usuario y seis fotos de un equipo armado (28/12/2026) |
| Cambios | Fuente y regulador identificados. Divisor de 2,7 kΩ y 4,7 kΩ en lugar de los valores supuestos. Nuevos riesgos de seguridad (§7) |

## 1. Diagrama

![Diagrama eléctrico](Images/DE-001_Diagrama_Electrico_v0.3.svg)

## 2. Qué se ve en las fotos

![Vista general del equipo abierto](Images/DE-001_Foto_Conjunto_v0.3.jpg)

| Componente | Qué se lee o se ve | Conclusión |
|---|---|---|
| Fuente de 220 V a 5 V | Placa azul abierta, transformador amarillo con «5V», un diodo RS1M y un capacitor de 16 V | Conmutada, de 5 V. **No se ve marca, modelo ni corriente** |
| Regulador de 3,3 V | «AMS1117 3.3» en el integrado y «HW-764» en la placa (el último carácter es dudoso) | Regulador lineal AMS1117-3.3 |
| Sensor | «SR04» en la placa | HC-SR04 |
| Módulo WiFi | Placa negra de 8 pines | ESP-01 |
| Resistencia del lado del cable verde | Rojo, violeta, rojo | 2,7 kΩ |
| Resistencia del otro extremo | Amarillo (dudoso), violeta, rojo | 4,7 kΩ |
| Cable azul | Sale de la unión de las dos resistencias y llega al conector del ESP-01 | Es la señal de ECHO ya dividida |

### Divisor de ECHO

![Divisor de tensión](Images/DE-001_Foto_Divisor_v0.3.jpg)

### Fuente de 220 V a 5 V

![Fuente de 5 V](Images/DE-001_Foto_Fuente_5V_v0.3.jpg)

Hay fuentes genéricas parecidas de 5 V y 700 mA que también usan un diodo RS1M. **Eso no alcanza para asegurar que sea ese modelo.**

### Regulador de 3,3 V

![Regulador AMS1117](Images/DE-001_Foto_Regulador_v0.3.jpg)

## 3. Conexiones

| Desde | Hasta | Señal | Certeza |
|---|---|---|---|
| Fuente +5 V | HC-SR04 VCC | 5 V | Comentario del código; cable no seguido en las fotos |
| Fuente +5 V | Entrada del AMS1117 | 5 V | Confirmado por el usuario |
| Salida del AMS1117 | ESP-01 VCC y CH_PD (EN) | 3,3 V | Regulador visto en las fotos; EN a 3,3 V es necesario para que funcione |
| ESP-01 GPIO0 | HC-SR04 TRIG | Disparo, 3,3 V | Confirmado por el código |
| HC-SR04 ECHO | R1 (2,7 kΩ) → ESP-01 GPIO3 (RX) | Eco, de 5 V a 3,18 V | Pin según el código (S4). Resistencias según las fotos (S3) |
| GPIO3 | R2 (4,7 kΩ) → GND | Divisor | Según las fotos y el cálculo (S3) |
| ESP-01 GPIO1 (TX) | Adaptador USB-serie | Diagnóstico | Opcional |
| Todas las masas | GND común | 0 V | Necesario |

## 4. Qué falta verificar

| Id | Qué falta | Estado |
|---|---|---|
| S1 | Modelo y corriente de la fuente de 5 V | Tipo identificado. Mirar si hay una inscripción en la cara de atrás de la placa |
| S2 | Regulador de 3,3 V | **Resuelto:** AMS1117-3.3 |
| S3 | Valores y posición de R1 y R2 | Leídos en las fotos; falta medirlos |
| S4 | ECHO en GPIO3 (RX) | El código usa GPIO3 y las fotos son compatibles, pero **no lo confirman** |

### Medición de S3 y S4

**Desconectar el equipo de los 220 V y esperar unos minutos.** El capacitor grande de la fuente puede quedar cargado: no tocar esa placa. Después, sacar el ESP-01 de su conector y poner el tester en **ohms**. En continuidad no va a sonar, porque hay una resistencia en el medio.

| Medir entre | Valor esperado |
|---|---|
| ECHO del sensor y el contacto de RX en el conector | Unos 2,7 kΩ |
| Contacto de RX en el conector y GND | Unos 4,7 kΩ |

Las otras piezas conectadas pueden bajar un poco la lectura. Si el valor de 2,7 kΩ aparece en otro contacto, ese es el pin que se usa y hay que cambiar `ECHO_PIN`.

**Cómo ubicar RX:**

![ESP-01 y su conector](Images/DE-001_Foto_ESP01_v0.3.jpg)

La fila de pines del borde es GND, GPIO2, GPIO0 y RX. GND es la esquina recuadrada en blanco, y RX está en la otra punta de esa fila. En las fotos, el cable azul entra por el lado de RX, que es lo que se espera. Esta ubicación se dedujo del orden de pines publicado y del recuadro de la placa: conviene comprobar primero que el pin recuadrado tenga continuidad con GND.

## 5. Por qué ECHO va a GPIO3 y no a GPIO2

El comentario de la versión 1 del programa decía GPIO2, pero `ECHO_PIN` valía 3, y el firmware compilado también usa el pin 3. La versión 2 mantiene GPIO3.

Hay una buena razón para ese cambio. GPIO2 debe estar en alto o sin conexión al encender, y ECHO está en bajo cuando el sensor no mide. Conectado a GPIO2, **podría impedir el arranque**.

La contra es que GPIO3 también es RX, el pin por el que se carga el programa. Por eso conviene desconectar ECHO al programar.

## 6. Cálculos

**Divisor de ECHO:**

```
V(GPIO3) = 5 V · R2 / (R1 + R2) = 5 · 4,7 / (2,7 + 4,7) = 3,18 V
Corriente = 5 V / 7,4 kΩ = 0,68 mA
```

El ESP8266 reconoce un nivel alto desde 0,75 · 3,3 V = 2,48 V y admite hasta 3,6 V, así que **3,18 V es correcto**. Con las resistencias al revés llegarían 1,82 V, que no alcanzan. Es otro indicio de que la de 2,7 kΩ es la que va a ECHO.

**Consumo:**

| Componente | Corriente | Fuente del dato |
|---|---|---|
| HC-SR04 | 15 mA típico, 20 mA máximo | Manual del HC-SR04 |
| ESP8266 | 80 mA promedio; fuente recomendada de 500 mA | Guía de diseño de Espressif |
| AMS1117 | 5 mA típico, 10 mA máximo, propios | Hoja de datos del AMS1117 |

**Regulador:**

- Entrega hasta 800 mA: alcanza para el ESP-01.
- Necesita hasta 1,3 V más en la entrada que en la salida. Por lo tanto, los «5 V» no deben bajar de unos **4,6 V**.
- Con 80 mA disipa (5 − 3,3) · 0,08 = 0,14 W.
- La hoja de datos pide un capacitor de 22 µF en la salida. En las fotos no se ve si está. C1 en el diagrama (por ejemplo, 100 µF junto al ESP-01) sigue siendo una **sugerencia**.

## 7. Seguridad

**Los 220 V llegan hasta la caja del sensor**, que se instala sobre el tanque. La fuente es una placa abierta, y en las fotos se ven:

- terminales de la fuente y del sensor con depósitos marrones, con aspecto de óxido;
- agujeros de los tornillos de montaje oxidados;
- manchas y restos de sellador en la caja, la tapa y el tubo.

Todo indica que entró humedad. Recomendaciones, de mayor a menor importancia:

1. **No volver a instalar este equipo como está.** Primero, revisar o reemplazar la fuente.
2. **Sacar los 220 V de la caja.** Usar un cargador cerrado de 5 V en un lugar seco y llevar solo los 5 V hasta el sensor. Con un cable largo, medir que lleguen al menos 4,6 V al regulador.
3. Si la fuente queda en la caja, protegerla en un compartimiento estanco, separada de la parte de baja tensión, y agregar un fusible.
4. En cualquier caso, alimentar desde un circuito con disyuntor diferencial.

El HC-SR04 común tampoco es estanco: la condensación del tanque puede dañarlo.

## 8. Fuentes

- [Hoja de datos del ESP8266EX](https://documentation.espressif.com/0a-esp8266ex_datasheet_en.html), Espressif: niveles lógicos y tensión máxima.
- [Guía de diseño de hardware del ESP8266](https://documentation.espressif.com/esp8266_hardware_design_guidelines_en.pdf), Espressif.
- [Selección del modo de arranque del ESP8266](https://docs.espressif.com/projects/esptool/en/latest/esp8266/advanced-topics/boot-mode-selection.html), Espressif.
- [Hoja de datos del AMS1117](https://files.waveshare.com/upload/b/b8/AMS1117-datasheet.pdf).
- [Orden de pines del ESP-01](https://pinoutdb.org/en/component/esp8266-esp01), PinoutDB.
- [Fuente genérica de 5 V y 700 mA](https://components101.com/modules/5v-700ma-isolated-switch-power-supply-module), Components101: solo como comparación.
- [Manual del HC-SR04](https://web.eece.maine.edu/%7Ezhu/book/lab/HC-SR04%20User%20Manual.pdf).
- Fotos originales: carpeta `Fotos/` del proyecto.
