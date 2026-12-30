#include "archivos.h"
#include <Arduino.h>
#include <Ticker.h>

bool archivosMontados = false;

static Ticker temporizador;
static std::function<void()> tareaActual;
static volatile bool ocupado = false;

bool archivosOcupados() { return ocupado; }

void archivosEjecutar(std::function<void()> tarea) {
  ocupado = true;
  tareaActual = tarea;
  temporizador.once_ms(1, []() {
    tareaActual();
    ocupado = false;
  });
}
