// Parámetros del equipo. Se guardan en /configuracion.json (LittleFS).
#pragma once
#include <Arduino.h>

static const uint8_t MAX_SERVIDORES = 6;
static const char CLAVE_AP_INICIAL[] = "cambiar-1234";

// Los valores de esta estructura son los ÚNICOS valores por omisión del programa.
struct Configuracion {
  String nombre = "Tanque sin configurar";
  float litrosTotal = 1000.0f;            // los del tanque lleno hasta el borde; solo se muestran
  float litros = 1000.0f;                 // efectivos: entre el fondo y el nivel del 100 %
  float altura = 140.0f;                  // cm, del sensor al fondo
  float offset = 40.0f;                   // cm, del sensor al nivel máximo del agua
  String sensor = "HC-SR04";              // un nombre de SENSORES (logica.h)
  String host = "medidor-nivel";          // http://<host>.local
  String ssid = "";                       // vacío: solo red propia
  String ssid2 = "";                      // segunda red (extensor); vacío: no hay
  String pass = "";                       // la misma clave para las dos
  bool enlace = false;                    // true: ssid es la red propia de otro medidor
  String apSsid = "MedidorNivel";
  String apPass = CLAVE_AP_INICIAL;
  String apIp = "192.168.6.1";
  uint16_t intervaloMin = 90;             // minutos entre registros del historial
  uint8_t cantServidores = 4;
  String servidores[MAX_SERVIDORES] = {"ar.pool.ntp.org", "time.google.com",
                                       "time.cloudflare.com", "pool.ntp.org"};
};

extern Configuracion config;
extern String errorConfig;                // vacío si se leyó bien

void configuracionLeer();
bool configuracionGuardar(const Configuracion &c);
String configuracionValidar(const Configuracion &c);   // vacío si es válida
void configuracionPonerServidores(Configuracion &c, const String &lista);
