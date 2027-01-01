// Cálculos puros: no usan el hardware, así se pueden probar en la PC
// (test/test_logica).
#pragma once
#include <math.h>
#include <stdint.h>
#include <string.h>

// ---------------------------------------------------------------- Medición
static const float US_POR_CM = 58.0f;           // ida y vuelta del sonido a unos 22 °C
static const float DISTANCIA_MIN_CM = 2.0f;     // el menor alcance de todos los sensores
static const float DISTANCIA_MAX_CM = 400.0f;
static const uint8_t LECTURAS_POR_RONDA = 5;
static const uint8_t LECTURAS_MINIMAS = 3;      // con menos, la ronda es «sin lectura»

// Lo único que cambia de un sensor a otro. Para agregar uno que use los mismos
// pines TRIG y ECHO, alcanza con sumar un renglón y su opción en data/config.html.
struct TipoSensor {
  const char *nombre;        // el que se guarda en la configuración
  uint8_t trigUs;            // duración del pulso de disparo
  float minimoCm;            // más cerca no mide bien
  uint8_t entreLecturasMs;   // deja apagar el eco anterior
};
static const TipoSensor SENSORES[] = {
  {"HC-SR04", 10, DISTANCIA_MIN_CM, 60},
  {"JSN-SR04T", 20, 25.0f, 100},
};

// Devuelve nullptr si el nombre no está en la lista.
inline const TipoSensor *buscarSensor(const char *nombre) {
  for (const TipoSensor &s : SENSORES)
    if (strcmp(s.nombre, nombre) == 0) return &s;
  return nullptr;
}

// Convierte la duración del pulso ECHO en cm. Devuelve NAN si no sirve.
inline float pulsoACm(unsigned long us, float minimoCm) {
  if (us == 0) return NAN;
  float cm = us / US_POR_CM;
  return (cm < minimoCm || cm > DISTANCIA_MAX_CM) ? NAN : cm;
}

// Mediana de los valores válidos. Devuelve NAN si hay menos de `minimo`.
inline float medianaValida(const float *v, uint8_t n, uint8_t minimo, uint8_t *validas) {
  float orden[LECTURAS_POR_RONDA];
  uint8_t c = 0;
  for (uint8_t i = 0; i < n && i < LECTURAS_POR_RONDA; i++) {
    if (isnan(v[i])) continue;
    uint8_t j = c++;
    while (j > 0 && orden[j - 1] > v[i]) { orden[j] = orden[j - 1]; j--; }
    orden[j] = v[i];
  }
  if (validas) *validas = c;
  if (c < minimo || c == 0) return NAN;
  return (c % 2) ? orden[c / 2] : (orden[c / 2 - 1] + orden[c / 2]) / 2.0f;
}

// La altura (sensor-fondo) debe superar al offset (sensor-nivel máximo).
inline bool medidasValidas(float altura, float offset, float minimoCm = DISTANCIA_MIN_CM) {
  return offset >= minimoCm && altura <= DISTANCIA_MAX_CM && altura >= offset + 1.0f;
}

// Porcentaje de llenado, de 0 a 100. NAN si no hay lectura o las medidas no sirven.
inline float porcentajeLleno(float altura, float offset, float distancia) {
  if (isnan(distancia) || !medidasValidas(altura, offset)) return NAN;
  float p = (altura - distancia) / (altura - offset) * 100.0f;
  return p < 0.0f ? 0.0f : (p > 100.0f ? 100.0f : p);
}

// ---------------------------------------------------------------- WiFi
static const uint32_t ESPERA_MAXIMA_MS = 300000;

// Espera antes del próximo intento, según cuántos fallaron seguidos.
inline uint32_t esperaReintentoMs(uint16_t fallos) {
  static const uint32_t espera[] = {5000, 10000, 30000, 60000, ESPERA_MAXIMA_MS};
  if (fallos == 0) return 0;
  return fallos > 5 ? ESPERA_MAXIMA_MS : espera[fallos - 1];
}

// ---------------------------------------------------------------- Historial
// Un registro ocupa 8 bytes:
//   t      segundos desde 1970 (UTC)
//   mm     distancia en milímetros; 0xFFFF = sin lectura
//   nivel  bits 0-13: centésimas de porcentaje (0 a 10000); 0x3FFF = sin lectura
//          bit 14: la hora viene de un servidor; bit 15: primer registro tras encender
struct Registro {
  uint32_t t;
  uint16_t mm;
  uint16_t nivel;
};
static_assert(sizeof(Registro) == 8, "Registro debe ocupar 8 bytes");

static const uint16_t NIVEL_SIN_LECTURA = 0x3FFF;
static const uint16_t NIVEL_HORA_CONFIRMADA = 0x4000;
static const uint16_t NIVEL_ARRANQUE = 0x8000;

inline Registro armarRegistro(uint32_t t, float cm, float pct, bool confirmada, bool arranque) {
  Registro r;
  r.t = t;
  r.mm = isnan(cm) ? 0xFFFF : (uint16_t)lroundf(cm * 10.0f);
  r.nivel = isnan(pct) ? NIVEL_SIN_LECTURA : (uint16_t)lroundf(pct * 100.0f);
  if (confirmada) r.nivel |= NIVEL_HORA_CONFIRMADA;
  if (arranque) r.nivel |= NIVEL_ARRANQUE;
  return r;
}

// ---------------------------------------------------------------- Textos
inline bool ipValida(const char *s) {
  int partes = 0;
  while (true) {
    int v = 0, d = 0;
    while (*s >= '0' && *s <= '9' && d < 4) { v = v * 10 + (*s++ - '0'); d++; }
    if (d == 0 || d > 3 || v > 255) return false;
    partes++;
    if (partes == 1 && (v == 0 || v == 127 || v >= 224)) return false;
    if (partes == 4) return *s == 0 && v != 0 && v != 255;
    if (*s++ != '.') return false;
  }
}

// Letras, números y guiones; con `puntos`, también admite puntos (servidores de hora).
inline bool nombreDeRedValido(const char *s, size_t maximo, bool puntos) {
  size_t n = strlen(s);
  if (n == 0 || n > maximo || s[0] == '-' || s[0] == '.' || s[n - 1] == '-' || s[n - 1] == '.') return false;
  for (; *s; s++) {
    bool ok = (*s >= 'a' && *s <= 'z') || (*s >= 'A' && *s <= 'Z') || (*s >= '0' && *s <= '9') ||
              *s == '-' || (puntos && *s == '.');
    if (!ok) return false;
  }
  return true;
}
