// Enlace entre dos medidores, para el que queda lejos de la WiFi de la casa.
//
// El lejano (config.enlace = true) se conecta a la red propia del otro y le
// manda su medición por UDP. El otro la muestra en su página, la registra para
// las estadísticas y le contesta con
// la hora, porque el lejano no tiene Internet.
#pragma once
#include <Arduino.h>
#include <ArduinoJson.h>

void enlaceIniciar();                  // lee qué medidor estaba enlazado
void enlaceActualizar(uint32_t ahora);

// En el que recibe: última medición del otro medidor.
bool enlaceHayOtro();
bool enlaceOtroVigente(uint32_t ahora);
void enlaceOtroAJson(JsonObject o, uint32_t ahora);
bool enlaceOtroMedicion(uint32_t ahora, float &cm, float &porcentaje);   // false si no hay una reciente
const String &enlaceOtroNombre();
float enlaceOtroCapacidad();
void enlaceGuardarDatos();             // guarda nombre y capacidades si cambiaron

// En el lejano: el otro medidor le está contestando.
bool enlaceResponde(uint32_t ahora);
