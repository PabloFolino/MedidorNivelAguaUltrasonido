// Acceso a LittleFS una vez que el servidor web está en marcha.
//
// Escribir en la memoria flash desde loop() puede ceder el control a mitad de
// la operación, y en ese momento el servidor web podría leer otro archivo.
// Para evitarlo, las escrituras se hacen en un temporizador del sistema, que
// no se interrumpe para atender la red.
#pragma once
#include <functional>

extern bool archivosMontados;

bool archivosOcupados();
void archivosEjecutar(std::function<void()> tarea);   // llamar solo si no está ocupado
