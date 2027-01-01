// Páginas y respuestas del servidor web.
#pragma once
#include <Arduino.h>
#include <ArduinoJson.h>

#define VERSION_PROGRAMA "2.6"

// Una medición con el formato de /nivel. Sin lectura, los tres valores van en null.
void medicionAJson(JsonObject o, const char *estado, float distancia, float porcentaje, uint8_t validas,
                   const String &nombre, float capacidad, float total);
void webMedicionAJson(JsonObject o);   // la de este equipo

void webIniciar();
void webActualizar(uint32_t ahora);   // guarda la configuración nueva y reinicia
