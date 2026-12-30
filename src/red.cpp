#include "red.h"
#include <ESP8266WiFi.h>
#include <ESP8266mDNS.h>
#include <utility>
#include "configuracion.h"
#include "enlace.h"
#include "logica.h"

static const uint32_t LIMITE_BUSQUEDA_MS = 10000;  // tiempo para buscar las redes
static const uint32_t LIMITE_INTENTO_MS = 20000;   // tiempo para conectarse
static const uint32_t MINIMO_INTENTO_MS = 2000;    // antes de esto el estado puede ser el del intento anterior
static const uint32_t TOLERANCIA_CORTE_MS = 5000;  // un corte más breve no cuenta

EstadoRed estadoRed = RED_SIN_CONFIGURAR;
uint16_t fallosRed = 0;
const char *motivoRed = "";

static uint32_t desde = 0;        // inicio del estado actual
static uint32_t espera = 0;
static uint32_t corteDesde = 0;
static bool enCorte = false;

// Redes para probar en esta ronda, de la mejor señal a la peor.
struct Candidata {
  uint8_t red;          // 0: config.ssid, 1: config.ssid2
  int32_t senal;        // dBm
  int32_t canal;        // 0: sin datos, la busca el propio ESP8266
  uint8_t bssid[6];
};
static Candidata candidatas[2];
static uint8_t cantCandidatas = 0;
static uint8_t actual = 0;

static const String &nombreRed(uint8_t red) { return red == 0 ? config.ssid : config.ssid2; }

static void iniciarMDNS() {
  if (MDNS.begin(config.host.c_str())) MDNS.addService("http", "tcp", 80);
  else Serial.println(F("No se pudo iniciar mDNS"));
}

static void intentar(uint32_t ahora) {
  const Candidata &c = candidatas[actual];
  const String &nombre = nombreRed(c.red);
  Serial.printf_P(PSTR("WiFi: intento %u con %s\n"), fallosRed + 1, nombre.c_str());
  if (c.canal > 0) WiFi.begin(nombre.c_str(), config.pass.c_str(), c.canal, c.bssid);
  else WiFi.begin(nombre.c_str(), config.pass.c_str());
  estadoRed = RED_INTENTANDO;
  desde = ahora;
}

static void fallar(uint32_t ahora, const char *motivo) {
  WiFi.disconnect(false);
  if (fallosRed < 65535) fallosRed++;
  motivoRed = motivo;
  // Buscar la WiFi puede cortar a quien esté conectado a la red propia,
  // porque el ESP8266 tiene una sola radio. En ese caso se espera lo máximo.
  // El otro medidor no cuenta: está siempre conectado.
  int personas = WiFi.softAPgetStationNum() - (enlaceOtroVigente(ahora) ? 1 : 0);
  espera = personas > 0 ? ESPERA_MAXIMA_MS : esperaReintentoMs(fallosRed);
  estadoRed = RED_ESPERANDO;
  desde = ahora;
  Serial.printf_P(PSTR("WiFi: %s. Reintento en %lu s\n"), motivo, (unsigned long)(espera / 1000));
}

// Deja las redes en el orden en que se configuraron, sin datos de señal.
static void candidatasSinBuscar() {
  cantCandidatas = config.ssid2.length() ? 2 : 1;
  for (uint8_t i = 0; i < cantCandidatas; i++) candidatas[i] = {i, 0, 0, {0}};
  actual = 0;
}

// Con una sola red se conecta directo. Con dos, primero mira cuál llega mejor.
static void empezar(uint32_t ahora) {
  if (config.ssid2.length() == 0) {
    candidatasSinBuscar();
    intentar(ahora);
    return;
  }
  cantCandidatas = 0;
  WiFi.scanNetworks(true);
  estadoRed = RED_BUSCANDO;
  desde = ahora;
}

static void elegir(uint32_t ahora, int cantidad) {
  cantCandidatas = 0;
  actual = 0;
  for (uint8_t red = 0; red < 2; red++) {
    int mejor = -1;   // puede haber varios equipos con el mismo nombre
    for (int i = 0; i < cantidad; i++)
      if (WiFi.SSID(i) == nombreRed(red) && (mejor < 0 || WiFi.RSSI(i) > WiFi.RSSI(mejor))) mejor = i;
    if (mejor < 0) continue;
    Candidata &c = candidatas[cantCandidatas++];
    c.red = red;
    c.senal = WiFi.RSSI(mejor);
    c.canal = WiFi.channel(mejor);
    memcpy(c.bssid, WiFi.BSSID(mejor), sizeof(c.bssid));
    Serial.printf_P(PSTR("WiFi: %s a %d dBm\n"), nombreRed(red).c_str(), (int)c.senal);
  }
  WiFi.scanDelete();
  if (cantCandidatas == 2 && candidatas[1].senal > candidatas[0].senal) std::swap(candidatas[0], candidatas[1]);
  if (cantCandidatas) intentar(ahora);
  else fallar(ahora, "no se encuentra ninguna de las dos redes");
}

// Falló una red: prueba enseguida la otra, si se la encontró. Si no, espera.
static void seguir(uint32_t ahora, const char *motivo) {
  if (actual + 1 < cantCandidatas) {
    Serial.printf_P(PSTR("WiFi: %s: %s\n"), nombreRed(candidatas[actual].red).c_str(), motivo);
    WiFi.disconnect(false);
    actual++;
    intentar(ahora);
  } else {
    fallar(ahora, motivo);
  }
}

void redIniciar() {
  WiFi.persistent(false);         // no gasta la flash: la configuración ya está en LittleFS
  WiFi.setAutoReconnect(false);   // los reintentos los maneja este módulo
  WiFi.hostname(config.host);
  WiFi.mode(config.ssid.length() ? WIFI_AP_STA : WIFI_AP);

  IPAddress ip;
  ip.fromString(config.apIp);
  WiFi.softAPConfig(ip, ip, IPAddress(255, 255, 255, 0));
  bool ok = WiFi.softAP(config.apSsid.c_str(), config.apPass.c_str());
  Serial.printf_P(PSTR("Red propia %s: %s, http://%s\n"), config.apSsid.c_str(),
                  ok ? "activa" : "ERROR", WiFi.softAPIP().toString().c_str());
  iniciarMDNS();
  if (config.ssid.length()) empezar(millis());
}

void redActualizar(uint32_t ahora) {
  MDNS.update();
  wl_status_t s = WiFi.status();

  switch (estadoRed) {
    case RED_SIN_CONFIGURAR:
      break;

    case RED_BUSCANDO: {
      int cantidad = WiFi.scanComplete();
      if (cantidad >= 0) {
        elegir(ahora, cantidad);
      } else if (cantidad == WIFI_SCAN_FAILED || ahora - desde >= LIMITE_BUSQUEDA_MS) {
        Serial.println(F("WiFi: no se pudo buscar; se prueban las redes en orden"));
        candidatasSinBuscar();
        intentar(ahora);
      }
      break;
    }

    case RED_INTENTANDO:
      if (s == WL_CONNECTED) {
        estadoRed = RED_CONECTADA;
        fallosRed = 0;
        motivoRed = "";
        enCorte = false;
        Serial.printf_P(PSTR("WiFi: conectada a %s, http://%s (%d dBm)\n"), redNombre().c_str(), WiFi.localIP().toString().c_str(), (int)WiFi.RSSI());
        iniciarMDNS();
      } else if (ahora - desde >= MINIMO_INTENTO_MS) {
        if (s == WL_NO_SSID_AVAIL) seguir(ahora, "no se encuentra la red");
        else if (s == WL_WRONG_PASSWORD) seguir(ahora, "clave incorrecta");
        else if (s == WL_CONNECT_FAILED) seguir(ahora, "la red rechazó la conexión");
        else if (ahora - desde >= LIMITE_INTENTO_MS) seguir(ahora, "sin respuesta en 20 s");
      }
      break;

    case RED_ESPERANDO:
      if (ahora - desde >= espera) empezar(ahora);
      break;

    case RED_CONECTADA:
      if (s == WL_CONNECTED) {
        enCorte = false;
      } else if (!enCorte) {
        enCorte = true;
        corteDesde = ahora;
      } else if (ahora - corteDesde >= TOLERANCIA_CORTE_MS) {
        Serial.println(F("WiFi: se perdió la conexión"));
        WiFi.disconnect(false);
        empezar(ahora);
      }
      break;
  }
}

const char *redEstadoTexto() {
  switch (estadoRed) {
    case RED_BUSCANDO: return "buscando";
    case RED_INTENTANDO: return "intentando";
    case RED_ESPERANDO: return "esperando";
    case RED_CONECTADA: return "conectada";
    default: return "sin_configurar";
  }
}

String redNombre() {
  return actual < cantCandidatas ? nombreRed(candidatas[actual].red) : config.ssid;
}

uint32_t redProximoIntentoS(uint32_t ahora) {
  if (estadoRed != RED_ESPERANDO) return 0;
  uint32_t pasado = ahora - desde;
  return pasado >= espera ? 0 : (espera - pasado + 999) / 1000;
}
