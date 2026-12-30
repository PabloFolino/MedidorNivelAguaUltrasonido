#include "reloj.h"
#include <coredecls.h>
#include <lwip/apps/sntp.h>
#include <sys/time.h>
#include <time.h>
#include "configuracion.h"

static const uint32_t LIMITE_SERVIDOR_MS = 20000;     // espera a cada servidor
static const uint32_t ESPERA_LISTA_MS = 300000;       // si no respondió ninguno
static const uint32_t VIGENCIA_MS = 3UL * 3600000UL;  // SNTP repite la consulta cada 1 hora
static const uint32_t HORA_BASE = 1767225600UL;       // 01/01/2026: solo si nunca hubo hora

static uint32_t horaInicial = 0;       // hora estimada al encender
static uint64_t microsInicial = 0;
static volatile bool avisoSntp = false;
static bool confirmado = false;
static bool consultando = false;
static bool listaAgotada = false;
static bool hayCorreccion = false;
static int32_t correccion = 0;
static uint8_t indice = 0;
static uint32_t desde = 0;
static uint32_t ultimaRespuesta = 0;
static String servidor;

void relojIniciar(uint32_t ultimaHoraConocida) {
  horaInicial = ultimaHoraConocida > HORA_BASE ? ultimaHoraConocida : HORA_BASE;
  timeval tv = {(time_t)horaInicial, 0};
  settimeofday(&tv, nullptr);
  microsInicial = micros64();
  settimeofday_cb(std::function<void(bool)>([](bool desdeSntp) { if (desdeSntp) avisoSntp = true; }));
}

static void consultar(uint32_t ahora) {
  Serial.printf_P(PSTR("Hora: consulto a %s\n"), config.servidores[indice].c_str());
  configTime(0, 0, config.servidores[indice].c_str());   // UTC
  consultando = true;
  desde = ahora;
}

// El reloj ya tiene la hora nueva; "estimada" es la que tendría si no hubiera cambiado.
static void aceptar(uint32_t ahora, const String &origen) {
  if (!confirmado) {
    uint32_t estimada = horaInicial + (uint32_t)((micros64() - microsInicial) / 1000000ULL);
    correccion = (int32_t)(relojHora() - estimada);
    hayCorreccion = true;
    Serial.printf_P(PSTR("Hora: respondió %s\n"), origen.c_str());
  }
  confirmado = true;
  ultimaRespuesta = ahora;
  servidor = origen;
}

void relojRecibir(uint32_t utc, uint32_t ahora) {
  if (utc <= HORA_BASE) return;
  int32_t diferencia = (int32_t)(utc - relojHora());
  if (!confirmado || diferencia > 1 || diferencia < -1) {   // 1 s: demora del mensaje y redondeo
    timeval tv = {(time_t)utc, 0};
    settimeofday(&tv, nullptr);
  }
  aceptar(ahora, "otro medidor");
}

void relojActualizar(uint32_t ahora, bool hayInternet) {
  if (avisoSntp) {
    avisoSntp = false;
    if (relojHora() > HORA_BASE) {
      consultando = false;
      listaAgotada = false;
      aceptar(ahora, config.servidores[indice]);
    }
  }

  if (!hayInternet) {                        // se vuelve a empezar la lista al reconectar
    consultando = false;
    listaAgotada = false;
    return;
  }
  if (relojVigente(ahora)) return;

  if (consultando) {
    if (ahora - desde < LIMITE_SERVIDOR_MS) return;
    if (++indice < config.cantServidores) {
      consultar(ahora);
    } else {
      Serial.println(F("Hora: no respondió ningún servidor, sigue el reloj interno"));
      sntp_stop();
      consultando = false;
      listaAgotada = true;
      desde = ahora;
    }
  } else if (!listaAgotada || ahora - desde >= ESPERA_LISTA_MS) {
    listaAgotada = false;
    indice = 0;
    consultar(ahora);
  }
}

uint32_t relojHora() { return (uint32_t)time(nullptr); }
bool relojConfirmado() { return confirmado; }
bool relojVigente(uint32_t ahora) { return confirmado && ahora - ultimaRespuesta < VIGENCIA_MS; }
const char *relojServidor() { return servidor.c_str(); }

bool relojTomarCorreccion(int32_t &segundos) {
  if (!hayCorreccion) return false;
  hayCorreccion = false;
  segundos = correccion;
  return true;
}
