#include "web.h"
#include <ArduinoJson.h>
#include <ESP8266WiFi.h>
#include <ESPAsyncTCP.h>
#include <ESPAsyncWebServer.h>
#include <LittleFS.h>
#include "archivos.h"
#include "configuracion.h"
#include "enlace.h"
#include "historial.h"
#include "logica.h"
#include "red.h"
#include "reloj.h"
#include "sensor.h"

static const char USUARIO[] = "admin";              // la clave es la de la red propia
static const uint32_t DEMORA_REINICIO_MS = 1500;    // para que la respuesta llegue al navegador

static AsyncWebServer server(80);

enum EstadoGuardado { NADA, PENDIENTE, GUARDANDO, GUARDADO };
static volatile EstadoGuardado guardado = NADA;
static Configuracion nueva;
static bool guardadoOk = false;
static uint32_t guardadoDesde = 0;

static const char PAGINA_ERROR[] PROGMEM =
    "<!DOCTYPE html><html lang=es><meta charset=utf-8><meta name=viewport content='width=device-width'>"
    "<title>Medidor de nivel: error</title><body style='font-family:Arial;padding:30px;max-width:600px;margin:auto'>"
    "<h1>Faltan las páginas del equipo</h1>"
    "<p>El programa funciona, pero no se pudo leer la memoria de archivos (LittleFS) o está vacía.</p>"
    "<p><b>Solución:</b> cargar los archivos de la carpeta <code>data</code> con <code>pio run -t uploadfs</code>.</p>"
    "<p>Mientras tanto, la medición se puede ver en <a href=/nivel>/nivel</a> y el estado en <a href=/estado>/estado</a>.</p>";

// Permite que una página de otro origen lea la respuesta (CORS). Solo para el
// nivel y el historial: /estado tiene el nombre de la WiFi, y /config las opciones.
static void permitirOtrasPaginas(AsyncWebServerResponse *r) {
  r->addHeader("Access-Control-Allow-Origin", "*");
}

static void enviarJson(AsyncWebServerRequest *request, const JsonDocument &doc, bool otrasPaginas = false) {
  String s;
  serializeJson(doc, s);
  AsyncWebServerResponse *r = request->beginResponse(200, "application/json", s);
  r->addHeader("Cache-Control", "no-store");
  if (otrasPaginas) permitirOtrasPaginas(r);
  request->send(r);
}

static void enviarPagina(AsyncWebServerRequest *request, const char *ruta) {
  if (archivosMontados && LittleFS.exists(ruta)) request->send(LittleFS, ruta, "text/html");
  else request->send(503, "text/html", PAGINA_ERROR);
}

static bool autorizado(AsyncWebServerRequest *request) {
  if (request->authenticate(USUARIO, config.apPass.c_str())) return true;
  request->requestAuthentication("Medidor de nivel", false);
  return false;
}

// ---------------------------------------------------------------- GET /nivel
void medicionAJson(JsonObject o, const char *estado, float distancia, float porcentaje, uint8_t validas,
                   const String &nombre, float capacidad, float total) {
  o["estado"] = estado;
  if (!isnan(distancia)) {
    o["distancia_cm"] = roundf(distancia * 10.0f) / 10.0f;
    o["porcentaje"] = (int)lroundf(porcentaje);
    o["litros"] = (int)lroundf(porcentaje * capacidad / 100.0f);
  } else {
    o["distancia_cm"] = nullptr;
    o["porcentaje"] = nullptr;
    o["litros"] = nullptr;
  }
  o["lecturas_validas"] = validas;
  o["nombre"] = nombre;
  o["capacidad_litros"] = capacidad;       // efectiva: la del 100 %
  o["capacidad_total_litros"] = total;
}

void webMedicionAJson(JsonObject o) {
  const char *estado = !medicion.hayRonda ? "iniciando" : (isnan(medicion.distanciaCm) ? "sin_lectura" : "ok");
  medicionAJson(o, estado, medicion.distanciaCm, medicion.porcentaje, medicion.validas, config.nombre, config.litros,
                config.litrosTotal);
}

static void responderNivel(AsyncWebServerRequest *request) {
  JsonDocument doc;
  webMedicionAJson(doc.to<JsonObject>());
  if (enlaceHayOtro()) enlaceOtroAJson(doc["otro"].to<JsonObject>(), millis());
  enviarJson(request, doc, true);
}

// ---------------------------------------------------------------- GET /estado
static void responderEstado(AsyncWebServerRequest *request) {
  uint32_t ahora = millis();
  JsonDocument doc;
  doc["version"] = VERSION_PROGRAMA;
  doc["encendido_s"] = (uint32_t)(micros64() / 1000000ULL);
  doc["memoria_libre"] = ESP.getFreeHeap();
  doc["sensor"] = config.sensor;
  doc["archivos_ok"] = archivosMontados;
  doc["aviso_config"] = errorConfig;

  JsonObject wifi = doc["wifi"].to<JsonObject>();
  wifi["estado"] = redEstadoTexto();
  wifi["red"] = redNombre();
  wifi["fallos"] = fallosRed;
  wifi["motivo"] = motivoRed;
  wifi["proximo_intento_s"] = redProximoIntentoS(ahora);
  if (estadoRed == RED_CONECTADA) {
    wifi["ip"] = WiFi.localIP().toString();
    wifi["senal_dbm"] = WiFi.RSSI();
  }

  if (config.enlace) doc["enlace"] = enlaceResponde(ahora) ? "ok" : "sin_respuesta";

  JsonObject hora = doc["hora"].to<JsonObject>();
  hora["utc"] = relojHora();
  hora["origen"] = relojVigente(ahora) ? "servidor" : (relojConfirmado() ? "interno_ajustado" : "interno_estimado");
  hora["servidor"] = relojServidor();

  doc["registros"] = historialPropio.cantidad();
  enviarJson(request, doc);
}

// ---------------------------------------------------------------- Configuración
static void responderConfig(AsyncWebServerRequest *request) {
  if (!autorizado(request)) return;
  JsonDocument doc;
  doc["nombre"] = config.nombre;
  doc["litros_total"] = config.litrosTotal;
  doc["litros"] = config.litros;
  doc["altura"] = roundf(config.altura * 10.0f) / 10.0f;
  doc["offset"] = roundf(config.offset * 10.0f) / 10.0f;
  doc["sensor"] = config.sensor;
  doc["host"] = config.host;
  doc["ssid"] = config.ssid;
  doc["ssid2"] = config.ssid2;
  doc["enlace"] = config.enlace;
  doc["ap_ssid"] = config.apSsid;
  doc["ap_ip"] = config.apIp;
  doc["intervalo_min"] = config.intervaloMin;
  JsonArray lista = doc["servidores_hora"].to<JsonArray>();
  for (uint8_t i = 0; i < config.cantServidores; i++) lista.add(config.servidores[i]);
  // Las claves nunca se envían: solo se informa si hay una guardada.
  doc["pass_guardada"] = config.pass.length() > 0;
  doc["ap_pass_inicial"] = config.apPass == CLAVE_AP_INICIAL;
  enviarJson(request, doc);
}

static bool aNumero(const String &s, float &v) {
  char *fin;
  v = strtof(s.c_str(), &fin);
  return s.length() > 0 && *fin == 0 && isfinite(v);
}

static void recibirConfig(AsyncWebServerRequest *request) {
  if (!autorizado(request)) return;
  static const char *const CAMPOS[] = {"nombre", "litros", "altura", "offset", "host", "ssid", "ssid2", "pass", "enlace",
                                       "ap_ssid", "ap_pass", "ap_ip", "intervalo_min", "servidores_hora"};
  for (const char *campo : CAMPOS) {
    if (!request->hasParam(campo, true)) {
      request->send(400, "text/plain; charset=utf-8", String("Falta el campo ") + campo);
      return;
    }
  }
  auto valor = [request](const char *campo) { return request->getParam(campo, true)->value(); };

  Configuracion c;
  float intervalo;
  if (!aNumero(valor("litros"), c.litros) || !aNumero(valor("altura"), c.altura) ||
      !aNumero(valor("offset"), c.offset) || !aNumero(valor("intervalo_min"), intervalo)) {
    request->send(400, "text/plain; charset=utf-8", "Hay un número mal escrito");
    return;
  }
  // La página de la versión 2.5 no manda los litros totales: quedan los que están.
  if (!request->hasParam("litros_total", true)) {
    c.litrosTotal = max(config.litrosTotal, c.litros);
  } else if (!aNumero(valor("litros_total"), c.litrosTotal)) {
    request->send(400, "text/plain; charset=utf-8", "Hay un número mal escrito");
    return;
  }
  c.intervaloMin = intervalo >= 0 && intervalo <= 65535 ? (uint16_t)intervalo : 0;
  c.nombre = valor("nombre");
  // La página de la versión 2.4 no manda el sensor: en ese caso queda el que está.
  c.sensor = request->hasParam("sensor", true) ? valor("sensor") : config.sensor;
  c.host = valor("host");
  c.ssid = valor("ssid");
  c.ssid2 = valor("ssid2");
  c.enlace = valor("enlace") == "1";
  c.apSsid = valor("ap_ssid");
  c.apIp = valor("ap_ip");
  configuracionPonerServidores(c, valor("servidores_hora"));

  // Una clave vacía significa «dejar la que está».
  c.pass = valor("pass");
  if (c.pass.length() == 0 && c.ssid == config.ssid) c.pass = config.pass;
  c.apPass = valor("ap_pass");
  if (c.apPass.length() == 0) c.apPass = config.apPass;

  String error = configuracionValidar(c);
  if (error.length() == 0 && c.ssid.length() > 0 && c.pass.length() == 0) error = "falta la clave de la red WiFi";
  if (error.length()) {
    request->send(400, "text/plain; charset=utf-8", "No se guardó: " + error);
    return;
  }
  if (!archivosMontados) {
    request->send(503, "text/plain; charset=utf-8", "No se puede guardar: falla la memoria de archivos");
    return;
  }
  if (guardado != NADA) {
    request->send(503, "text/plain; charset=utf-8", "Ya se está guardando otra configuración");
    return;
  }
  nueva = c;
  guardado = PENDIENTE;
  request->send(200, "text/plain; charset=utf-8", "Guardado. Reiniciando...");
}

void webActualizar(uint32_t ahora) {
  if (guardado == PENDIENTE && !archivosOcupados()) {
    guardado = GUARDANDO;
    archivosEjecutar([]() {
      guardadoOk = configuracionGuardar(nueva);
      guardado = GUARDADO;
    });
    guardadoDesde = ahora;
  } else if (guardado == GUARDADO && ahora - guardadoDesde >= DEMORA_REINICIO_MS && !archivosOcupados()) {
    if (guardadoOk) {
      ESP.restart();
    } else {
      errorConfig = "No se pudo escribir la configuración nueva: sigue la anterior";
      Serial.println(errorConfig);
      guardado = NADA;
    }
  }
}

// ---------------------------------------------------------------- Historial
static void listaHistorial(JsonObject o, const Historial &h, const String &nombre, float capacidad) {
  o["nombre"] = nombre;
  o["capacidad_litros"] = capacidad;
  o["intervalo_min"] = config.intervaloMin;
  o["primero"] = h.primerArchivo();
  o["ultimo"] = h.ultimoArchivo();
}

static void responderListaHistorial(AsyncWebServerRequest *request) {
  JsonDocument doc;
  listaHistorial(doc.to<JsonObject>(), historialPropio, config.nombre, config.litros);
  if (enlaceHayOtro()) listaHistorial(doc["otro"].to<JsonObject>(), historialOtro, enlaceOtroNombre(), enlaceOtroCapacidad());
  enviarJson(request, doc, true);
}

static void responderHistorial(AsyncWebServerRequest *request) {
  uint32_t n = request->hasParam("archivo") ? strtoul(request->getParam("archivo")->value().c_str(), nullptr, 10) : 0;
  bool otro = request->hasParam("tanque") && request->getParam("tanque")->value() == "otro";
  String ruta = (otro ? historialOtro : historialPropio).ruta(n);
  if (n == 0 || !archivosMontados || !LittleFS.exists(ruta)) {
    request->send(404, "text/plain; charset=utf-8", "No existe ese archivo");
    return;
  }
  AsyncWebServerResponse *r = request->beginResponse(LittleFS, ruta, "application/octet-stream");
  permitirOtrasPaginas(r);
  request->send(r);
}

void webIniciar() {
  // Las rutas más largas van primero: "/config" también atiende "/config/...".
  server.on("/config.json", HTTP_GET, responderConfig);
  server.on("/historial.json", HTTP_GET, responderListaHistorial);
  server.on("/historial", HTTP_GET, responderHistorial);
  server.on("/nivel", HTTP_GET, responderNivel);
  server.on("/estado", HTTP_GET, responderEstado);
  server.on("/config", HTTP_POST, recibirConfig);
  server.on("/config", HTTP_GET, [](AsyncWebServerRequest *request) {
    if (autorizado(request)) enviarPagina(request, "/config.html");
  });
  server.on("/estadisticas", HTTP_GET, [](AsyncWebServerRequest *request) { enviarPagina(request, "/estadisticas.html"); });
  server.on("/index", HTTP_GET, [](AsyncWebServerRequest *request) { enviarPagina(request, "/index.html"); });
  server.on("/", HTTP_GET, [](AsyncWebServerRequest *request) { enviarPagina(request, "/index.html"); });
  server.onNotFound([](AsyncWebServerRequest *request) {
    request->send(404, "text/plain; charset=utf-8", config.nombre + ": página no encontrada");
  });
  server.begin();
}
