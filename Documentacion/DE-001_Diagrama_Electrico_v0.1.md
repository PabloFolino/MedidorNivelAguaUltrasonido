# Medidor de nivel de agua — DE-001 — Diagrama eléctrico — v0.1

## Control documental

| Campo | Valor |
|---|---|
| Documento | DE-001 |
| Versión | v0.1 (primera versión) |
| Fecha | 26/12/2026 |
| Estado | **Preliminar: contiene 3 supuestos (S1, S2 y S3) que hay que verificar en el equipo** |
| Origen | Código (`main.cpp`), firmware compilado y descripción del usuario. No hay esquema previo ni fotos |

## 1. Diagrama

![Diagrama eléctrico](Images/DE-001_Diagrama_Electrico_v0.1.svg)

## 2. Conexiones

| Desde | Hasta | Señal | Certeza |
|---|---|---|---|
| Fuente +5 V | HC-SR04 VCC | 5 V | El comentario del código dice que el sensor se alimenta con 5 V |
| Fuente +5 V | Entrada del regulador | 5 V | Supuesto S2 |
| Regulador 3,3 V | ESP-01 VCC y CH_PD (EN) | 3,3 V | VCC y EN en 3,3 V son necesarios; el regulador es el supuesto S2 |
| ESP-01 GPIO0 | HC-SR04 TRIG | Disparo, 3,3 V | Confirmado por el código |
| HC-SR04 ECHO | R1 → ESP-01 GPIO3 (RX) | Eco, de 5 V a 3,33 V | Pin confirmado por el código; valores, supuesto S3 |
| GPIO3 | R2 → GND | Divisor | El comentario menciona el divisor; valores, supuesto S3 |
| ESP-01 GPIO1 (TX) | Adaptador USB-serie | Diagnóstico | Opcional |
| Todas las masas | GND común | 0 V | Necesario |

## 3. Supuestos a verificar

| Id | Supuesto | Cómo verificarlo |
|---|---|---|
| S1 | Fuente de 220 VCA a 5 VCC | Leer la etiqueta: tensión y corriente de salida |
| S2 | Un regulador baja de 5 V a 3,3 V | Buscar un regulador de 3 patas o una placa adaptadora para ESP-01. Medir la tensión en VCC: debe dar unos 3,3 V |
| S3 | R1 = 1 kΩ y R2 = 2 kΩ | Leer los colores o medir con el tester, sin alimentación |

**El ESP-01 no debe recibir 5 V.** El rango de trabajo del ESP8266 es de 2,5 a 3,6 V.

## 4. Por qué ECHO va a GPIO3 y no a GPIO2

El comentario de `main.cpp` dice GPIO2, pero `ECHO_PIN` vale 3, y el firmware compilado también llama a `pulseIn` con el pin 3.

Hay una buena razón para ese cambio. GPIO2 debe estar en alto o sin conexión al encender, y ECHO está en bajo cuando el sensor no mide. Conectado a GPIO2, **podría impedir el arranque**. Es una deducción; falta que el usuario confirme el cableado.

La contra es que GPIO3 también es RX, el pin por el que se carga el programa. Por eso conviene desconectar ECHO al programar.

## 5. Cálculos

**Divisor de ECHO**, con los valores supuestos:

```
V(GPIO3) = 5 V · R2 / (R1 + R2) = 5 · 2 / 3 = 3,33 V
Corriente = 5 V / 3 kΩ = 1,7 mA
```

**Consumo:**

| Componente | Corriente | Fuente del dato |
|---|---|---|
| HC-SR04 | 15 mA típico, 20 mA máximo | Manual del HC-SR04 |
| ESP8266 | 80 mA promedio; fuente recomendada de 500 mA | Guía de diseño de Espressif |

Una fuente de **5 V y 1 A** cubre ambos con margen. Un regulador lineal de 5 a 3,3 V con 80 mA disipa (5 − 3,3) · 0,08 = 0,14 W.

El capacitor C1 junto al ESP-01 (por ejemplo 100 a 470 µF) es una **sugerencia** para los picos de WiFi. No se sabe si el equipo lo tiene.

## 6. Pines del ESP-01

| Pin | Uso en el equipo | Condición al encender |
|---|---|---|
| GPIO0 | TRIG | En alto para arrancar; en bajo entra en modo programación |
| GPIO1 (TX) | Mensajes de diagnóstico | — |
| GPIO2 | Libre | En alto o sin conexión |
| GPIO3 (RX) | ECHO | — |
| CH_PD (EN) | A 3,3 V | En alto; no debe quedar sin conectar |

## 7. Seguridad

- La fuente está conectada a **220 V**: conviene ubicarla fuera del tanque, en un lugar seco, y llevar al sensor solo los 5 V.
- Usar una fuente cerrada y aislada, sobre un circuito con disyuntor diferencial.
- El HC-SR04 común no es estanco. La condensación dentro del tanque puede dañarlo.

## 8. Relé de estado sólido

`Information.txt` describe un módulo de 2 relés OMRON G3MB-202P (240 VCA, 2 A). **No figura en el diagrama** porque el código no lo usa. Si se quisiera manejar una bomba, hay que revisar que el motor no supere los 2 A.

## 9. Fuentes

- [Guía de diseño de hardware del ESP8266](https://documentation.espressif.com/esp8266_hardware_design_guidelines_en.pdf), Espressif.
- [Selección del modo de arranque del ESP8266](https://docs.espressif.com/projects/esptool/en/latest/esp8266/advanced-topics/boot-mode-selection.html), Espressif.
- [Manual del HC-SR04](https://web.eece.maine.edu/%7Ezhu/book/lab/HC-SR04%20User%20Manual.pdf).
