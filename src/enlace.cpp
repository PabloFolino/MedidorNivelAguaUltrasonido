#include "enlace.h"
#include <ESP8266WiFi.h>
#include <LittleFS.h>
#include <WiFiUdp.h>
#include "archivos.h"
#include "configuracion.h"
#include "red.h"
#include "reloj.h"
#include "sensor.h"
#include "web.h"

static const uint16_t PUERTO = 4210;
static const uint32_t PERIODO_MS = 5000;     // entre envíos
static const uint32_t VIGENCIA_MS = 30000;   // sin mensajes por más tiempo: enlace caído
static const size_t LARGO_MAXIMO = 400;
static const char ARCHIVO[] = "/otro.json";   // nombre y capacidades, para cuando el otro no responde

static WiFiUDP udp;
static bool abierto = false;

// Medición recibida
static bool hayOtro = false;             // hay datos de otro medidor, aunque sean de antes de encender
static bool recibioAlguno = false;       // desde que se encendió
static uint32_t recibido = 0;
static String otroNombre, otroEstado;
static float otroDistancia = NAN, otroPorcentaje = NAN, otroCapacidad = 0, otroTotal = 0;
static uint8_t otroValidas = 0;
static bool datosPorGuardar = false;

// Lado lejano
static uint32_t ultimoEnvio = 0;
static uint32_t ultimaRespuesta = 0;
static bool huboRespuesta = false;

static void enviar(const IPAddress &ip, uint16_t puerto, const JsonDocument &doc) {
  char texto[LARGO_MAXIMO];
  size_t n = serializeJson(doc, texto, sizeof(texto));
  if (n == 0 || n >= sizeof(texto) - 1) return;   // no entró completo
  udp.beginPacket(ip, puerto);
  udp.write((const uint8_t *)texto, n);
  udp.endPacket();
}

static bool enRango(float v, float minimo, float maximo) { return v >= minimo && v <= maximo; }   // falso con NAN

static bool guardarOtro(const JsonDocument &doc, uint32_t ahora) {
  const char *nombre = doc["nombre"] | "";
  const char *estado = doc["estado"] | "";
  float capacidad = doc["capacidad_litros"] | NAN;
  float total = doc["capacidad_total_litros"] | capacidad;   // la 2.5 no lo manda
  bool ok = strcmp(estado, "ok") == 0;
  if (!ok && strcmp(estado, "sin_lectura") != 0 && strcmp(estado, "iniciando") != 0) return false;
  if (nombre[0] == 0 || strlen(nombre) > 40 || !enRango(capacidad, 0, 1000000) || !enRango(total, 0, 1000000)) return false;

  float distancia = NAN, porcentaje = NAN;
  if (ok) {
    distancia = doc["distancia_cm"] | NAN;
    porcentaje = doc["porcentaje_exacto"] | (doc["porcentaje"] | NAN);
    if (!enRango(distancia, 0, 400) || !enRango(porcentaje, 0, 100)) return false;
  }
  if (otroNombre != nombre || otroCapacidad != capacidad || otroTotal != total) datosPorGuardar = true;
  otroNombre = nombre;
  otroEstado = estado;
  otroCapacidad = capacidad;
  otroTotal = total;
  otroDistancia = distancia;
  otroPorcentaje = porcentaje;
  otroValidas = doc["lecturas_validas"] | 0;
  recibido = ahora;
  hayOtro = recibioAlguno = true;
  return true;
}

// Solo se aceptan mensajes de equipos conectados a la red propia, que tiene clave.
static bool vieneDeLaRedPropia(const IPAddress &ip) {
  IPAddress propia = WiFi.softAPIP();
  return ip[0] == propia[0] && ip[1] == propia[1] && ip[2] == propia[2];
}

static void recibir(uint32_t ahora) {
  int largo = udp.parsePacket();
  if (largo <= 0) return;
  char texto[LARGO_MAXIMO];
  int n = largo < (int)sizeof(texto) ? udp.read(texto, sizeof(texto)) : 0;
  JsonDocument doc;
  if (n <= 0 || deserializeJson(doc, (const char *)texto, (size_t)n)) return;

  if (config.enlace) {
    if (!(udp.remoteIP() == WiFi.gatewayIP()) || !doc["utc"].is<uint32_t>()) return;
    huboRespuesta = true;
    ultimaRespuesta = ahora;
    // Solo sirve si al otro medidor se la dio un servidor de Internet.
    if (doc["confirmada"] | false) relojRecibir(doc["utc"].as<uint32_t>(), ahora);
  } else if (vieneDeLaRedPropia(udp.remoteIP()) && guardarOtro(doc, ahora)) {
    JsonDocument respuesta;
    respuesta["utc"] = relojHora();
    respuesta["confirmada"] = relojConfirmado();
    enviar(udp.remoteIP(), udp.remotePort(), respuesta);
  }
}

void enlaceIniciar() {
  if (config.enlace) return;
  File f = LittleFS.open(ARCHIVO, "r");
  if (!f) return;
  JsonDocument doc;
  DeserializationError e = deserializeJson(doc, f);
  f.close();
  const char *nombre = doc["nombre"] | "";
  float capacidad = doc["capacidad_litros"] | NAN;
  float total = doc["capacidad_total_litros"] | capacidad;
  if (e || nombre[0] == 0 || !enRango(capacidad, 0, 1000000) || !enRango(total, 0, 1000000)) return;
  otroNombre = nombre;
  otroCapacidad = capacidad;
  otroTotal = total;
  otroEstado = "iniciando";
  hayOtro = true;
}

void enlaceGuardarDatos() {
  if (!datosPorGuardar) return;
  datosPorGuardar = false;
  archivosEjecutar([]() {
    JsonDocument doc;
    doc["nombre"] = otroNombre;
    doc["capacidad_litros"] = otroCapacidad;
    doc["capacidad_total_litros"] = otroTotal;
    File f = LittleFS.open(ARCHIVO, "w");
    if (f) serializeJson(doc, f);
    f.close();
  });
}

void enlaceActualizar(uint32_t ahora) {
  if (!abierto) abierto = udp.begin(PUERTO);
  if (!abierto) return;
  recibir(ahora);

  if (config.enlace && estadoRed == RED_CONECTADA && ahora - ultimoEnvio >= PERIODO_MS) {
    ultimoEnvio = ahora;
    JsonDocument doc;
    webMedicionAJson(doc.to<JsonObject>());
    // /nivel redondea a enteros; para las estadísticas hacen falta los decimales.
    if (!isnan(medicion.porcentaje)) doc["porcentaje_exacto"] = roundf(medicion.porcentaje * 100.0f) / 100.0f;
    enviar(WiFi.gatewayIP(), PUERTO, doc);
  }
}

bool enlaceHayOtro() { return hayOtro; }
bool enlaceOtroVigente(uint32_t ahora) { return recibioAlguno && ahora - recibido < VIGENCIA_MS; }
bool enlaceResponde(uint32_t ahora) { return huboRespuesta && ahora - ultimaRespuesta < VIGENCIA_MS; }

void enlaceOtroAJson(JsonObject o, uint32_t ahora) {
  o["vigente"] = enlaceOtroVigente(ahora);
  if (recibioAlguno) o["hace_s"] = (ahora - recibido) / 1000;
  else o["hace_s"] = nullptr;            // ningún mensaje desde que se encendió
  medicionAJson(o, otroEstado.c_str(), otroDistancia, otroPorcentaje, otroValidas, otroNombre, otroCapacidad, otroTotal);
}

bool enlaceOtroMedicion(uint32_t ahora, float &cm, float &porcentaje) {
  if (!enlaceOtroVigente(ahora) || otroEstado == "iniciando") return false;
  cm = otroDistancia;
  porcentaje = otroPorcentaje;
  return true;
}

const String &enlaceOtroNombre() { return otroNombre; }
float enlaceOtroCapacidad() { return otroCapacidad; }
