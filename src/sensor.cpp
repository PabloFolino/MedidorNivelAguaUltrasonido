#include "sensor.h"
#include "configuracion.h"
#include "logica.h"

static const unsigned long LIMITE_PULSO_US = 30000;
static const uint32_t ENTRE_RONDAS_MS = 2000;

Medicion medicion;

static float lecturas[LECTURAS_POR_RONDA];
static uint8_t indice = 0;
static uint32_t inicioRonda = 0;
static uint32_t ultimaLectura = 0;

static float leerDistanciaCm(const TipoSensor &tipo) {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(tipo.trigUs);
  digitalWrite(TRIG_PIN, LOW);
  return pulsoACm(pulseIn(ECHO_PIN, HIGH, LIMITE_PULSO_US), tipo.minimoCm);
}

void sensorIniciar() {
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  digitalWrite(TRIG_PIN, LOW);
  inicioRonda = millis() - ENTRE_RONDAS_MS;
}

// Hace como máximo una lectura por llamada (30 ms en el peor caso).
void sensorActualizar(uint32_t ahora) {
  // Se busca una sola vez: al cambiar la configuración, el equipo se reinicia.
  static const TipoSensor &tipo = *buscarSensor(config.sensor.c_str());
  if (indice == 0) {
    if (ahora - inicioRonda < ENTRE_RONDAS_MS) return;
    inicioRonda = ahora;
  } else if (ahora - ultimaLectura < tipo.entreLecturasMs) {
    return;
  }
  ultimaLectura = ahora;
  lecturas[indice++] = leerDistanciaCm(tipo);
  if (indice < LECTURAS_POR_RONDA) return;

  indice = 0;
  medicion.distanciaCm = medianaValida(lecturas, LECTURAS_POR_RONDA, LECTURAS_MINIMAS, &medicion.validas);
  medicion.porcentaje = porcentajeLleno(config.altura, config.offset, medicion.distanciaCm);
  medicion.hayRonda = true;
}
