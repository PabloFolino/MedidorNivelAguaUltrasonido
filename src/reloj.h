// Hora por servidores de Internet (o por el otro medidor), con el reloj interno como respaldo.
#pragma once
#include <Arduino.h>

void relojIniciar(uint32_t ultimaHoraConocida);   // 0 si no hay ninguna
void relojActualizar(uint32_t ahora, bool hayInternet);
void relojRecibir(uint32_t utc, uint32_t ahora);   // hora que manda el otro medidor
uint32_t relojHora();                 // segundos desde 1970 (UTC)
bool relojConfirmado();               // un servidor dio la hora desde que se encendió
bool relojVigente(uint32_t ahora);    // la dio hace menos de 3 horas
const char *relojServidor();          // quién dio la hora por última vez

// La primera vez que llega la hora real, devuelve true y cuántos segundos
// estaba atrasado (o adelantado) el reloj interno.
bool relojTomarCorreccion(int32_t &segundos);
