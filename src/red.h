// Red propia (AP) siempre activa y, a la vez, conexión a la WiFi de la casa.
// Si hay dos redes configuradas, elige la de mejor señal y usa la otra de respaldo.
#pragma once
#include <Arduino.h>

enum EstadoRed { RED_SIN_CONFIGURAR, RED_BUSCANDO, RED_INTENTANDO, RED_ESPERANDO, RED_CONECTADA };

extern EstadoRed estadoRed;
extern uint16_t fallosRed;        // intentos fallidos seguidos
extern const char *motivoRed;     // por qué falló el último intento

void redIniciar();
void redActualizar(uint32_t ahora);
const char *redEstadoTexto();
String redNombre();               // red en uso, o la que se está probando
uint32_t redProximoIntentoS(uint32_t ahora);
