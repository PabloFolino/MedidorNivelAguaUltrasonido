# Medidor de nivel de agua — EST-001 — Estado del proyecto y próximos pasos — v0.12

## Control documental

| Campo | Valor |
|---|---|
| Documento | EST-001 |
| Versión | v0.12 (reemplaza a v0.11, que se conserva) |
| Fecha | 30/12/2026 |
| Estado | Informe para revisión del usuario |
| Origen | Respuestas del usuario del 27/12/2026; fotos del equipo armado y de los módulos sueltos, y pedidos del 28 al 30/12/2026 |
| Cambios | Versión 2.6 del programa: litros totales y litros efectivos por separado |
| Qué no se verificó | **La versión 2.6 del programa no se probó en un ESP-01 real, ni con un JSN-SR04T.** Compila para esa placa y se probó en la PC con el sensor y la red simulados |

## 1. Resumen

La **versión 2 del programa está escrita**, con todo lo que pidió el usuario, más la hora por Internet y las estadísticas de llenado y vaciado. El usuario ya la cargó en los dos equipos, y **el enlace entre ellos funciona**: el secundario muestra los dos tanques (29/12/2026). Falta una medición correcta en el principal (§3, S-02).

La **versión 2.1** agrega una segunda red WiFi: el equipo elige la de mejor señal y usa la otra si esa falla. Su red propia, `TanqueSecundario` en `192.168.6.1`, sigue siempre activa.

La **versión 2.2** enlaza los dos medidores: el principal se conecta a `TanqueSecundario`, y la página del secundario muestra los dos tanques. El programa es el mismo en los dos equipos; solo cambia la configuración ([DT-FW-001 §10](DT-FW-001_Firmware_y_Algoritmos_v0.9.md)).

La **versión 2.3** registra en el secundario el nivel de los dos tanques, para ver las estadísticas de ambos desde la casa.

La **versión 2.4** permite que otra página web lea el nivel y el historial. El nuevo [README](../README.md) explica el proyecto y trae ejemplos. **El proyecto queda para dos tanques**, por decisión del usuario; el README describe cómo se podría ampliar.

La **versión 2.5** permite elegir el tipo de sensor, HC-SR04 o **JSN-SR04T**, que es estanco. Solo cambian el pulso de disparo, la distancia mínima y el tiempo entre lecturas. También suma intervalos de registro de 75 y 90 minutos, y 90 es el valor inicial.

La **versión 2.6** separa los litros totales del tanque, que van en el encabezado, de los **litros efectivos**, los que entran entre el fondo y el nivel máximo, que van al lado del porcentaje.

El **esquema para armar otros equipos** está completo, con el divisor de tensión, los materiales y los pasos de armado. **Corrige un error de la v0.3**, que indicaba mal la ubicación del pin RX.

Las fotos del equipo armado muestran además un problema de **seguridad**: hay 220 V dentro de la caja del sensor, con señales de humedad (§3, S-01).

| Componente | Estado |
|---|---|
| Programa | Versión 2.6. El archivo compilado ocupa 417 KB de los 762 KB disponibles |
| Páginas web | Nivel, configuración y estadísticas (nueva) |
| Circuito | Esquema para armar, completo. En el equipo existente falta comprobar que el cable del divisor llegue a RX: [DE-001](DE-001_Diagrama_Electrico_v0.7.md) |
| Caja 3D | **Falta un soporte para el JSN-SR04T**: la caja actual es para el HC-SR04. Hacen falta las medidas de la cápsula y de la plaqueta: [MEC-001](MEC-001_Piezas_3D_v0.1.md) |
| Simulación | Medidor virtual en `CoppeliaSim/`, documento SIM-001. Reproduce la versión 2.6 del programa. El sensor dibujado en la escena sigue siendo el HC-SR04 |

## 2. Respuestas del usuario

| Id | Respuesta | Qué se hizo |
|---|---|---|
| C-01 | Envió fotos de un equipo armado | Son compatibles con GPIO3 (RX), que es lo que usa el código, pero no lo confirman. Falta comprobar que el cable llegue a RX: DE-001 §8 |
| C-02 | Se usa una fuente de 5 V a 3,3 V | Es un AMS1117-3.3. Los 5 V salen de una fuente de 220 V dentro de la caja, sin marca ni modelo en ninguna de sus caras |
| C-03 | «Una es de 2,7k y la otra es de 4,7K»; «la de echo es la de 2,7K» | **Resuelto:** 2,7 kΩ del lado de Echo, y el cable al ESP-01 sale de la unión. ECHO queda en 3,18 V, correcto para el ESP-01 |
| C-04 | Dos tanques: principal de 2000 l; secundario redondo, de 72 cm de diámetro y 1,24 m de alto | Un solo programa para los dos, y un archivo de configuración para cada uno |
| C-05 | No se usa el relé, es de otro proyecto | Retirado del código y de los documentos vigentes. Falta borrar `Information.txt` (§5) |

### Capacidad del tanque secundario

```
Volumen total = π · (36 cm)² · 124 cm = 504 874 cm³ ≈ 505 litros
Por cada cm de altura: 4,07 litros
```

**Litros efectivos.** La configuración actual (sensor al fondo 140 cm, sensor al nivel máximo 40 cm) admite 100 cm de agua: son **407 litros**. Hasta la versión 2.5 había un solo dato, 505, y con 75 cm de agua el equipo informaba 379 litros en lugar de 305. Con la 2.6 se cargan los dos: 505 totales y 407 efectivos.

**A verificar:** las distancias de 140 y 40 cm son supuestas. Al medirlas en el tanque hay que volver a calcular los efectivos: 4,07 litros por cada cm entre una y otra.

**Tanque principal:** solo se sabe que es de 2000 litros, y ese número está cargado en los dos datos. Para calcular los efectivos hacen falta las dos distancias y la altura interior ([DT-FW-001 §5.1](DT-FW-001_Firmware_y_Algoritmos_v0.9.md)).

## 3. Hallazgos

### Nuevo: S-01, 220 V dentro de la caja del sensor

La fuente es una placa abierta, y hay terminales con aspecto de óxido. **Conviene no reinstalar ese equipo como está.** La solución recomendada es alimentar con un cargador cerrado de 5 V en un lugar seco y llevar solo los 5 V al sensor. El detalle está en [DE-001 §7](DE-001_Diagrama_Electrico_v0.7.md).

### Nuevo: S-02, el equipo principal se apaga al conectar Echo

El usuario informó el 29/12/2026 que el ESP-01 del principal funciona en el USB, pero en el equipo el WiFi se apaga al conectar Echo. Lo más probable es un cable en un pin equivocado, un corto o la falta de la resistencia. **Hay que encontrarlo antes de poner el JSN-SR04T**, porque usa los mismos cables y la falla seguiría. Las medidas están en [DE-001 §6](DE-001_Diagrama_Electrico_v0.7.md), paso 3.

### Hallazgos de la v0.1

| Id | Estado | Cómo quedó |
|---|---|---|
| A-01 | **Requiere al usuario** | El programa ya no tiene claves de la casa. La configuración real va en `data/configuracion.json`, que Git ignora. Las claves viejas siguen en el historial público de GitHub: ver §5 |
| A-02 | Resuelto | La configuración pide usuario y clave, y las claves guardadas nunca se envían (§4) |
| A-03 | Resuelto | Campo `estado` en el JSON; la página muestra «Sin lectura» |
| A-04 | Resuelto | Se comprueban todos los campos; si algo falta o está mal, responde error 400 con el motivo |
| M-01 | Resuelto | Mediana de 5 mediciones, con 3 válidas como mínimo |
| M-02 | Resuelto | La distancia al fondo debe superar a la del nivel máximo en 1 cm o más |
| M-03 | Resuelto | Configuración en JSON con ArduinoJson |
| M-04 | **Error aceptado** | El ESP8266 y el HC-SR04 no miden la temperatura ambiente. El error está en [DT-FW-001 §4.4](DT-FW-001_Firmware_y_Algoritmos_v0.9.md) |
| M-05 | Resuelto | Todos los tiempos usan `millis()` |
| M-06 | Resuelto | La red propia se crea siempre, y la página explica la falla |
| M-07 | Resuelto | Se quitó `targets = uploadfs` |
| B-01 | Resuelto | Nombre y litros salen solo del archivo de configuración |
| B-02 | Resuelto | Un único juego de valores por omisión, en `configuracion.h` |
| B-03 | Resuelto | «Secundario» en todos lados, incluida la dirección `tanque-secundario.local` |
| B-04 | Resuelto, ampliado | Hora por lista de servidores, con respaldo en el reloj interno, y registro para estadísticas |
| B-05 | Resuelto | Versiones fijas en `platformio.ini` |
| B-06 | Resuelto | `step="0.1"` |

**Reintentos de WiFi.** La versión 1 esperaba 9,2 s al encender y después hacía un intento cada 5 000 000 de vueltas del programa, sin límite ni tiempo definido. La versión 2.1 tiene una secuencia propia: 5, 10, 30, 60 y 300 s entre intentos. El detalle está en DT-FW-001 §7.

## 4. ¿Dónde está `/config.json`? (A-02)

No es un archivo de la carpeta: es una **dirección web** que atiende el programa, como `http://192.168.6.1/config.json`. En la versión 1, cualquiera conectado a la red podía abrirla y leer las claves. En la versión 2 pide usuario (`admin`) y clave (la de la red propia del equipo), y no incluye ninguna clave.

El archivo donde se guardan los datos se llama `configuracion.json`, para no confundirlos.

## 5. Lo que tiene que hacer el usuario

1. **Borrar los archivos que ya no se usan**, en la terminal de VS Code (PowerShell), desde la carpeta del proyecto:

```
del Information.txt, data\config.txt, include\NTPClient.h, include\NPTClient.h, include\TimeLib.h, include\Timezone.h
```

2. **Proteger las claves.** Los archivos subidos a GitHub incluyen claves en el historial. Conviene pasar el repositorio a privado y no volver a usar esas claves.
3. **Cargar la versión 2.6 en los dos equipos**, programa y páginas, cada uno con su configuración (DT-FW-001 §11).
4. **Comprobar que el cable del divisor llegue a RX:** en la prueba de banco, si la distancia cambia al mover un objeto, está confirmado. También se puede medir con el tester (DE-001 §8). RX es el pin de adentro, en la misma punta que 3V3.
5. **Resolver la alimentación** antes de volver a instalar el equipo (S-01).
6. **Medir en cada tanque** las distancias del sensor al fondo y al nivel máximo, y en el principal también la altura interior, para ajustar los litros efectivos. Con el JSN-SR04T, la segunda tiene que ser de 25 cm o más.
7. **Buscar la falla de Echo** en el principal (S-02) antes de conectar el sensor nuevo.
8. **Medir la cápsula y la plaqueta del JSN-SR04T** para rehacer el soporte 3D: diámetro del cuerpo y del borde, largo, y ancho, largo y alto de la plaqueta.

## 6. Próximos pasos

| Paso | Qué se hace | Quién | Depende de |
|---|---|---|---|
| 1 | Cargar la versión 2.6 en los dos equipos y hacer la prueba de banco (§7) | Usuario | Encontrar la falla S-02 |
| 1b | Soporte 3D para el JSN-SR04T | Claude | Medidas del usuario |
| 2 | Comprobar que el cable del divisor llegue a RX, y completar DE-001 §8 | Usuario y Claude | — |
| 3 | Decidir la alimentación: 5 V desde afuera (recomendado) o fuente protegida en la caja | Usuario | — |
| 4 | Instalar y dejar registrar un mes | Usuario | Pasos 1 y 3 |
| 5 | Manual de usuario y versión 1.0 de los documentos | Claude | Pasos 1, 2 y 3 |

## 7. Prueba de banco propuesta

Hacerla con 5 V de un cargador cerrado, **sin conectar la fuente de 220 V de la caja**.

| Prueba | Resultado esperado |
|---|---|
| Medir a 40, 65, 90, 115 y 140 cm con cinta métrica | Diferencia de hasta 2 cm |
| Con el JSN-SR04T, dejar el equipo encendido una hora frente a una pared a distancia fija | La lectura no salta más de 1 o 2 cm |
| Con el JSN-SR04T, acercar un objeto a menos de 25 cm | «Sin lectura» |
| Encender el equipo con el JSN-SR04T ya conectado | Arranca y aparece su red. Si no, Trig puede estar llevando IO0 a 0 V al encender |
| Desconectar ECHO | «Sin lectura» en unos 4 s |
| Encender con el router apagado | Se puede entrar por la red propia; la página muestra los reintentos |
| Encender el router | Se conecta solo, como máximo 6 minutos después |
| Con las dos redes encendidas, mirar la página de nivel | Muestra a cuál se conectó y con qué señal |
| Apagar la red en uso y dejar la otra | Pasa a la otra en menos de 1 minuto, si nadie está en la red propia |
| Con los dos equipos encendidos, mirar la página del secundario | Aparecen los dos tanques |
| Después de unas horas, abrir Estadísticas en el secundario y elegir cada tanque | Aparecen registros de los dos |
| Apagar el principal | «Sin conexión» en unos 30 s; al encenderlo, vuelve solo |
| Poner el principal en su lugar definitivo y mirar la señal al pie de su página | Mejor que −75 dBm |
| Mirar la hora en la página de nivel | «Hora de Internet», correcta |
| Guardar la configuración con una distancia mal puesta | La rechaza y dice por qué |
| Cortar la alimentación y volver a encender | Conserva la configuración y el historial |
