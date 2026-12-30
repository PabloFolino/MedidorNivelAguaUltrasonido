#include "historial.h"
#include <LittleFS.h>
#include "archivos.h"
#include "configuracion.h"
#include "enlace.h"
#include "reloj.h"
#include "sensor.h"

static const uint32_t ESPERA_HORA_MS = 90000;   // primer registro sin esperar más a los servidores

Historial historialPropio("/h");
Historial historialOtro("/o");

String Historial::ruta(uint32_t n) const {
  char s[24];
  snprintf(s, sizeof(s), "%s/%06lu.bin", carpeta_, (unsigned long)n);
  return s;
}

void Historial::iniciar() {
  LittleFS.mkdir(carpeta_);
  LittleFS.remove(String(carpeta_) + "/tmp");
  Dir d = LittleFS.openDir(carpeta_);
  while (d.next()) {
    uint32_t n = strtoul(d.fileName().c_str(), nullptr, 10);
    if (n == 0) continue;
    cantidad_ += d.fileSize() / sizeof(Registro);
    if (primero_ == 0 || n < primero_) primero_ = n;
    if (n > ultimo_) {
      ultimo_ = n;
      bytesUltimo_ = d.fileSize();
    }
  }
  if (ultimo_ && bytesUltimo_ >= sizeof(Registro)) {
    File f = LittleFS.open(ruta(ultimo_), "r");
    Registro r;
    f.seek((bytesUltimo_ / sizeof(Registro) - 1) * sizeof(Registro));
    if (f.read((uint8_t *)&r, sizeof(r)) == sizeof(r)) horaUltima_ = r.t;
    f.close();
  }
}

void Historial::agregar(const Registro &r) {
  // Archivo lleno, o cortado a mitad de un registro por falta de luz: se empieza otro.
  if (ultimo_ == 0 || bytesUltimo_ >= REGISTROS_POR_ARCHIVO * sizeof(Registro) || bytesUltimo_ % sizeof(Registro)) {
    ultimo_++;
    bytesUltimo_ = 0;
    if (primero_ == 0) primero_ = ultimo_;
    while (ultimo_ - primero_ >= ARCHIVOS_HISTORIAL) {
      String viejo = ruta(primero_);
      File f = LittleFS.open(viejo, "r");
      if (f) {
        cantidad_ -= f.size() / sizeof(Registro);
        f.close();
        LittleFS.remove(viejo);
      }
      primero_++;
    }
  }
  if (archivoInicio_ == 0) {
    archivoInicio_ = ultimo_;
    posInicio_ = bytesUltimo_;
  }
  File f = LittleFS.open(ruta(ultimo_), "a");
  size_t n = f ? f.write((const uint8_t *)&r, sizeof(r)) : 0;
  if (f) f.close();
  bytesUltimo_ += n;
  if (n == sizeof(r)) {
    cantidad_++;
    horaUltima_ = r.t;
  } else {
    Serial.println(F("Historial: no se pudo escribir"));
  }
}

// Al llegar la hora real, corrige los registros que se hicieron desde el
// encendido con la hora estimada. Copia cada archivo y lo reemplaza al final.
void Historial::corregir(int32_t segundos) {
  if (archivoInicio_ == 0) return;
  String temporal = String(carpeta_) + "/tmp";
  for (uint32_t n = archivoInicio_ < primero_ ? primero_ : archivoInicio_; n <= ultimo_; n++) {
    File origen = LittleFS.open(ruta(n), "r");
    File destino = LittleFS.open(temporal, "w");
    if (!origen || !destino) return;
    uint32_t pos = 0;
    bool ok = true;
    Registro r;
    while (origen.read((uint8_t *)&r, sizeof(r)) == sizeof(r)) {
      if (n > archivoInicio_ || pos >= posInicio_) {
        r.t += segundos;
        r.nivel |= NIVEL_HORA_CONFIRMADA;
      }
      ok = ok && destino.write((const uint8_t *)&r, sizeof(r)) == sizeof(r);
      pos += sizeof(r);
    }
    origen.close();
    destino.close();
    if (ok) LittleFS.rename(temporal, ruta(n));
    if (n == ultimo_) horaUltima_ = r.t;
  }
}

void Historial::pedirCorreccion(int32_t segundos, uint32_t intervalo) {
  if (primerRegistro_) return;   // todavía no hay nada que corregir
  correccion_ = segundos;
  porCorregir_ = true;
  periodoUltimo_ = (horaUltima_ + segundos) / intervalo;
}

bool Historial::corregirPendiente() {
  if (!porCorregir_) return false;
  porCorregir_ = false;
  archivosEjecutar([this]() { corregir(correccion_); });
  return true;
}

void Historial::registrar(uint32_t periodo, float cm, float porcentaje) {
  Registro r = armarRegistro(relojHora(), cm, porcentaje, relojConfirmado(), primerRegistro_);
  primerRegistro_ = false;
  periodoUltimo_ = periodo;
  archivosEjecutar([this, r]() { agregar(r); });
}

void historialIniciar() {
  historialPropio.iniciar();
  historialOtro.iniciar();
}

// Hace una sola escritura por vuelta: la siguiente espera a que termine.
void historialActualizar(uint32_t ahora) {
  if (!archivosMontados || archivosOcupados()) return;
  uint32_t intervalo = config.intervaloMin * 60UL;

  int32_t segundos;
  if (relojTomarCorreccion(segundos)) {
    historialPropio.pedirCorreccion(segundos, intervalo);
    historialOtro.pedirCorreccion(segundos, intervalo);
  }
  if (historialPropio.corregirPendiente() || historialOtro.corregirPendiente()) return;

  // El primer registro espera la hora de un servidor, pero no para siempre.
  bool esperarHora = !relojConfirmado() && ahora < ESPERA_HORA_MS;
  uint32_t periodo = relojHora() / intervalo;

  if (medicion.hayRonda && historialPropio.toca(periodo) && !(historialPropio.esElPrimero() && esperarHora)) {
    historialPropio.registrar(periodo, medicion.distanciaCm, medicion.porcentaje);
    return;
  }
  float cm, porcentaje;
  if (historialOtro.toca(periodo) && !(historialOtro.esElPrimero() && esperarHora) &&
      enlaceOtroMedicion(ahora, cm, porcentaje)) {
    historialOtro.registrar(periodo, cm, porcentaje);
    return;
  }
  enlaceGuardarDatos();
}
