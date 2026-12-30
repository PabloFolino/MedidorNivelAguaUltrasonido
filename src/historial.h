// Registro periódico del nivel, para estudiar cómo se llena y vacía el tanque.
//
// Se guarda en archivos 000001.bin, 000002.bin... de 1023 registros de 8 bytes.
// Se conservan los 8 más nuevos: entre 7161 y 8184 registros por tanque.
// La carpeta /h tiene los de este equipo y /o los del medidor enlazado.
#pragma once
#include <Arduino.h>
#include "logica.h"

// Con 1023 (8184 bytes) cada archivo ocupa 2 bloques de LittleFS. Con 1024
// necesita un tercero, y los dos historiales no entrarían en la memoria.
static const uint16_t REGISTROS_POR_ARCHIVO = 1023;
static const uint8_t ARCHIVOS_HISTORIAL = 8;

class Historial {
 public:
  explicit Historial(const char *carpeta) : carpeta_(carpeta) {}
  void iniciar();                              // antes de arrancar el servidor web
  uint32_t ultimaHora() const { return horaUltima_; }       // 0 si está vacío
  uint32_t primerArchivo() const { return primero_; }
  uint32_t ultimoArchivo() const { return ultimo_; }        // 0 si está vacío
  uint32_t cantidad() const { return cantidad_; }
  String ruta(uint32_t n) const;

  void pedirCorreccion(int32_t segundos, uint32_t intervalo);
  bool corregirPendiente();                    // true si empezó a corregir
  bool toca(uint32_t periodo) const { return primerRegistro_ || periodo > periodoUltimo_; }
  bool esElPrimero() const { return primerRegistro_; }
  void registrar(uint32_t periodo, float cm, float porcentaje);

 private:
  void agregar(const Registro &r);
  void corregir(int32_t segundos);

  const char *carpeta_;
  uint32_t primero_ = 0, ultimo_ = 0;          // números de archivo; 0 = no hay
  uint32_t bytesUltimo_ = 0;
  uint32_t cantidad_ = 0;
  uint32_t horaUltima_ = 0;
  uint32_t archivoInicio_ = 0;                 // dónde empezaron los registros de este encendido
  uint32_t posInicio_ = 0;
  bool primerRegistro_ = true;
  uint32_t periodoUltimo_ = 0;
  bool porCorregir_ = false;
  int32_t correccion_ = 0;
};

extern Historial historialPropio;
extern Historial historialOtro;

void historialIniciar();
void historialActualizar(uint32_t ahora);
