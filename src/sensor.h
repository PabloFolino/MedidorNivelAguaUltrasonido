// HC-SR04: rondas de 5 lecturas y mediana.
#pragma once
#include <Arduino.h>

#define TRIG_PIN 0   // GPIO0
#define ECHO_PIN 3   // GPIO3 (RX), con divisor resistivo: el HC-SR04 trabaja con 5 V

struct Medicion {
  bool hayRonda = false;     // ya terminó al menos una ronda
  float distanciaCm = NAN;   // NAN = sin lectura
  float porcentaje = NAN;
  uint8_t validas = 0;       // lecturas buenas de las 5
};

extern Medicion medicion;

void sensorIniciar();
void sensorActualizar(uint32_t ahora);
