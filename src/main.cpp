/*=============================================================================
 * Medidor de nivel de agua por ultrasonido
 * Autor: Pablo Daniel Folino  <pfolino@gmail.com>
 * Versión: 2.6 (30/12/2026)
 *=============================================================================
 * ESP-01 de 1 MB con un sensor HC-SR04 o JSN-SR04T, que se elige en la
 * configuración y se conecta igual:
 *   TRIG a GPIO0
 *   ECHO a GPIO3 (RX), con divisor resistivo porque el sensor trabaja con 5 V
 *
 * Cada módulo está en su archivo:
 *   logica.h        cálculos puros (mediana, porcentaje, validaciones) y tipos de sensor
 *   configuracion   parámetros del equipo, en /configuracion.json
 *   sensor          medición: mediana de 5 lecturas
 *   red             red propia y conexión a una de las dos WiFi de la casa
 *   enlace          nivel y hora entre dos medidores
 *   reloj           hora por servidores, con respaldo en el reloj interno
 *   historial       registro periódico para las estadísticas
 *   web             páginas y respuestas
 *   archivos        acceso seguro a la memoria flash
 *
 * Carga: ver platformio.ini. Hay que desconectar ECHO de RX para programar.
 *===========================================================================*/
#include <Arduino.h>
#include <LittleFS.h>
#include "archivos.h"
#include "configuracion.h"
#include "enlace.h"
#include "historial.h"
#include "red.h"
#include "reloj.h"
#include "sensor.h"
#include "web.h"

void setup() {
  Serial.begin(115200);
  Serial.println(F("\nMedidor de nivel, version " VERSION_PROGRAMA));
  sensorIniciar();   // después de Serial: libera RX para ECHO

  // Sin formateo automático: ante una falla se avisa, no se borra el historial.
  LittleFS.setConfig(LittleFSConfig(false));
  archivosMontados = LittleFS.begin();
  if (archivosMontados) {
    configuracionLeer();
    historialIniciar();
    enlaceIniciar();
  } else {
    errorConfig = "Falla la memoria de archivos: se usan los valores por omisión";
  }
  if (errorConfig.length()) Serial.println(errorConfig);

  // La red propia y la página arrancan siempre, aunque fallen los archivos.
  relojIniciar(historialPropio.ultimaHora());
  redIniciar();
  webIniciar();
}

void loop() {
  uint32_t ahora = millis();
  redActualizar(ahora);
  relojActualizar(ahora, estadoRed == RED_CONECTADA && !config.enlace);
  sensorActualizar(ahora);
  enlaceActualizar(ahora);
  historialActualizar(ahora);
  webActualizar(ahora);
  delay(1);   // cede tiempo al WiFi y baja el consumo
}
