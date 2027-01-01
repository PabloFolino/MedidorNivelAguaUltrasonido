#include "configuracion.h"
#include <ArduinoJson.h>
#include <LittleFS.h>
#include "logica.h"

static const char ARCHIVO[] = "/configuracion.json";
static const char TEMPORAL[] = "/configuracion.tmp";

Configuracion config;
String errorConfig;

void configuracionLeer() {
  File f = LittleFS.open(ARCHIVO, "r");
  if (!f) {
    errorConfig = "No existe el archivo de configuración: se usan los valores por omisión";
    return;
  }
  JsonDocument doc;
  DeserializationError e = deserializeJson(doc, f);
  f.close();
  if (e) {
    errorConfig = String("El archivo de configuración está dañado (") + e.c_str() + "): se usan los valores por omisión";
    return;
  }

  Configuracion c;   // lo que falte en el archivo queda con su valor por omisión
  c.nombre = doc["nombre"] | c.nombre;
  c.litros = doc["litros"] | c.litros;
  c.litrosTotal = doc["litros_total"] | c.litros;   // hasta la versión 2.5 había un solo dato
  c.altura = doc["altura"] | c.altura;
  c.offset = doc["offset"] | c.offset;
  c.sensor = doc["sensor"] | c.sensor;
  c.host = doc["host"] | c.host;
  c.ssid = doc["ssid"] | c.ssid;
  c.ssid2 = doc["ssid2"] | c.ssid2;
  c.pass = doc["pass"] | c.pass;
  c.enlace = doc["enlace"] | c.enlace;
  c.apSsid = doc["ap_ssid"] | c.apSsid;
  c.apPass = doc["ap_pass"] | c.apPass;
  c.apIp = doc["ap_ip"] | c.apIp;
  c.intervaloMin = doc["intervalo_min"] | c.intervaloMin;
  JsonArray lista = doc["servidores_hora"];
  if (!lista.isNull()) {
    c.cantServidores = 0;
    for (JsonVariant v : lista) {
      if (c.cantServidores < MAX_SERVIDORES) c.servidores[c.cantServidores++] = v.as<String>();
    }
  }

  String error = configuracionValidar(c);
  if (error.length()) errorConfig = "Configuración rechazada: " + error + ". Se usan los valores por omisión";
  else config = c;
}

// Escribe en un archivo temporal y después lo renombra: si se corta la luz
// a mitad de camino, queda la configuración anterior completa.
bool configuracionGuardar(const Configuracion &c) {
  JsonDocument doc;
  doc["nombre"] = c.nombre;
  doc["litros_total"] = c.litrosTotal;
  doc["litros"] = c.litros;
  doc["altura"] = c.altura;
  doc["offset"] = c.offset;
  doc["sensor"] = c.sensor;
  doc["host"] = c.host;
  doc["ssid"] = c.ssid;
  doc["ssid2"] = c.ssid2;
  doc["pass"] = c.pass;
  doc["enlace"] = c.enlace;
  doc["ap_ssid"] = c.apSsid;
  doc["ap_pass"] = c.apPass;
  doc["ap_ip"] = c.apIp;
  doc["intervalo_min"] = c.intervaloMin;
  JsonArray lista = doc["servidores_hora"].to<JsonArray>();
  for (uint8_t i = 0; i < c.cantServidores; i++) lista.add(c.servidores[i]);

  File f = LittleFS.open(TEMPORAL, "w");
  if (!f) return false;
  size_t esperado = measureJsonPretty(doc);
  size_t escrito = serializeJsonPretty(doc, f);
  f.close();
  return escrito == esperado && LittleFS.rename(TEMPORAL, ARCHIVO);
}

String configuracionValidar(const Configuracion &c) {
  if (c.nombre.length() == 0 || c.nombre.length() > 40) return "el nombre del tanque debe tener de 1 a 40 caracteres";
  if (!(c.litros > 0 && c.litrosTotal <= 1000000)) return "los litros deben ser mayores que 0";
  if (!(c.litros <= c.litrosTotal)) return "los litros efectivos no pueden superar a los totales";
  const TipoSensor *sensor = buscarSensor(c.sensor.c_str());
  if (!sensor) return "el tipo de sensor no es válido";
  if (!medidasValidas(c.altura, c.offset, sensor->minimoCm))
    return "la distancia al fondo debe superar a la del nivel máximo en 1 cm o más, y con el sensor " + c.sensor +
           " ambas deben estar entre " + String((int)sensor->minimoCm) + " y 400 cm";
  if (!nombreDeRedValido(c.host.c_str(), 24, false)) return "la dirección .local solo admite letras, números y guiones (24 como máximo)";
  if (c.ssid.length() > 32 || c.ssid2.length() > 32) return "el nombre de la red WiFi admite 32 caracteres como máximo";
  if (c.ssid2.length() > 0 && c.ssid.length() == 0) return "para usar una segunda red hay que completar la primera";
  if (c.ssid2.length() > 0 && c.ssid2 == c.ssid) return "las dos redes WiFi tienen el mismo nombre: dejar vacía la segunda";
  if (c.enlace && c.ssid.length() == 0) return "para enlazar con otro medidor hay que poner el nombre de su red";
  if (c.enlace && c.ssid2.length() > 0) return "al enlazar con otro medidor no se usa una segunda red";
  if (c.enlace && c.ssid == c.apSsid) return "la red del otro medidor no puede llamarse igual que la propia";
  if (c.pass.length() > 0 && (c.pass.length() < 8 || c.pass.length() > 63)) return "la clave WiFi debe tener de 8 a 63 caracteres";
  if (c.apSsid.length() == 0 || c.apSsid.length() > 32) return "el nombre de la red propia debe tener de 1 a 32 caracteres";
  if (c.apPass.length() < 8 || c.apPass.length() > 63) return "la clave de la red propia debe tener de 8 a 63 caracteres";
  if (!ipValida(c.apIp.c_str())) return "la IP de la red propia no es válida";
  if (c.intervaloMin < 10 || c.intervaloMin > 1440) return "el intervalo de registro debe estar entre 10 y 1440 minutos";
  if (c.cantServidores == 0) return "falta al menos un servidor de hora";
  for (uint8_t i = 0; i < c.cantServidores; i++)
    if (!nombreDeRedValido(c.servidores[i].c_str(), 63, true)) return "un servidor de hora no es válido";
  return "";
}

// Acepta la lista separada por comas, espacios o renglones.
void configuracionPonerServidores(Configuracion &c, const String &lista) {
  c.cantServidores = 0;
  String actual;
  for (unsigned int i = 0; i <= lista.length(); i++) {
    char ch = i < lista.length() ? lista[i] : ',';
    if (ch == ',' || ch == ' ' || ch == '\n' || ch == '\r' || ch == '\t') {
      if (actual.length() && c.cantServidores < MAX_SERVIDORES) c.servidores[c.cantServidores++] = actual;
      actual = "";
    } else {
      actual += ch;
    }
  }
}
