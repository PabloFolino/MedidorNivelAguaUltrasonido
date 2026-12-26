/*=============================================================================
 * Author: Pablo Daniel Folino  <pfolino@gmail.com>
 * Date: 27/07/2025
 * Version: 1
 *===========================================================================*/
/*Descripción: este programa programa un ESP01 de 1M, y tiene conectado un
               sensor de ultrasoniso HC-SR04 de la siguiente manera:
               * TRIG a GPIO0
               * ECHO a GPIO2(usando un divisor resistivo ya que el HC-SR04
                 se alimenta con 5v)
  Además en la constante del programa ALTURA_TANQUE se especifica la altura
  del tanque en cm. El programa asume que:
                            “nivel = ALTURA_TANQUE - distancia_medida”.

 Nota:
 1) Compilar el proyecto
 2) Setear al ESP01 en modo programación(jumper).
 3) Luego hacer upload.
 4) Setear nuevamente al ESP01 en modo programación(jumper).
 5) Compilar de nuevo o hacer desde "PlatformIO Core CLI" --> pio run -t upload
 ===========================================================================*/

#include <Arduino.h>
#include <LittleFS.h>
#include <ESP8266WiFi.h>
#include <ESPAsyncTCP.h>
#include <ESPAsyncWebServer.h>
#include <ESP8266mDNS.h>

// LABEL Debug
#define LABEL_DEBUG true

// Modo de wuncionamiento WiFi
#define WIFI_ACCESS_POINT  true  // true para habilitar, si no false
#define WIFI_STATION  true       // true para habilitar, si no false

// Definiciones de la conexión con el HC_SR04
#define TRIG_PIN 0
#define ECHO_PIN 3

// vPuerto TCP en donde se encuentra la WEB
AsyncWebServer server(80);

// Medidas del tanque
static const float DEFAULT_TANK_HEIGHT_CM = 140.0f;
static const float OFFSET_CM = 40.0f;
float tankHeight = DEFAULT_TANK_HEIGHT_CM;
float offset = OFFSET_CM;

// Ultrasonido
static const unsigned long MEASURE_TIMEOUT_US = 30000;

// Datos de nuestro WiFi como cliente
String ssid = "";
String pass = "";
#define REINTENTOS 50

// Red propia el IP es http://192.168.4.1/
//String ap_ssid = "TanquePrincipal";  // default
String ap_ssid = "TanqueSegundario";  // default
String ap_pass = "System99";         // default
String ap_ip = "192.168.6.1";        // default

// DNS desde el navegador se llama como http://tanque_principal.local
const char* DNS_name="tanque-segundario";
bool mdnsOk = false;

// Variable del LOOP principal
uint32_t count_print;
#define LOOP_PRINCIPAL 5000000

String loadConfig() {
  File f = LittleFS.open("/config.txt", "r");
  if (!f) {
    if(LABEL_DEBUG) Serial.println("No se pudo leer el archivo de configuracion");
    return "Homewireless 2.4GHz;System99;140.0;40.0;TanquePrincipal;System99;192.168.5.1";
    }
  String content = f.readStringUntil('\0');
  f.close();
  if(LABEL_DEBUG) Serial.println("Se leyo el archivo de configuracion");
  return content;
}

void saveConfig(const String& content) {
  File f = LittleFS.open("/config.txt", "w");
  if (f) {
    f.print(content);
    f.close();
  }
}

float measureDistanceCm() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  unsigned long duration = pulseIn(ECHO_PIN, HIGH, MEASURE_TIMEOUT_US);
  if (duration == 0) return NAN;
  return duration / 58.0f;
}

float clamp(float v, float lo, float hi) {
  if (v < lo) return lo;
  if (v > hi) return hi;
  return v;
}

void connectionWiFi(void){
  uint16_t reintentos=REINTENTOS;  // Se usa para que en la conexión no sea un loop infinito 
   // Esperar a que nos conectemos
  while (WiFi.status() != WL_CONNECTED) {
    delay(200);
    if(LABEL_DEBUG) Serial.print('.');
    reintentos--;
    if (reintentos<5) break;
  }
  if(WiFi.status() == WL_CONNECTED){
    // Logré conectarme  
    if(LABEL_DEBUG){;
      Serial.print("\nConectado! IP: ");
      Serial.println(WiFi.localIP());
      }
    } else{
      if(LABEL_DEBUG) Serial.printf("\nNo me pude conectar a %s\n", ssid.c_str()); 
    }
}

bool setupMDNS() {
  if (MDNS.begin(DNS_name)) {
    if(LABEL_DEBUG) Serial.println("MDNS se configuro correctamente");
    MDNS.addService("http", "tcp", 80);
    return true;
  } else {
    if(LABEL_DEBUG) Serial.printf("WARNING: MDNS begin falló para '%s'\n", DNS_name);
    return false;
  }
}

void setup()
{
  // Iniciamos comunicación Serial y ponemos el pin del rele como salida
  Serial.begin(115200);
  Serial.flush();

  Serial.println("");

  // Inicializo pines del HC-SR04
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  digitalWrite(TRIG_PIN, LOW);

  // Iniciamos el sistema Flash
  if (!LittleFS.begin())
  {
    if(LABEL_DEBUG) Serial.println("Ocurrio un ERROR al montar LittleFS");
    return;
  }
  
  // ************** Configuración como cliente ****************************
 
  // Leyendo configuración
  String cfg = loadConfig();
  int sep1 = cfg.indexOf(';');
  int sep2 = cfg.indexOf(';', sep1 + 1);
  int sep3 = cfg.indexOf(';', sep2 + 1);
  int sep4 = cfg.indexOf(';', sep3 + 1);
  int sep5 = cfg.indexOf(';', sep4 + 1);
  int sep6 = cfg.indexOf(';', sep5 + 1);
  if (sep6 > 0) {
    ssid     = cfg.substring(0, sep1);
    pass     = cfg.substring(sep1 + 1, sep2);
    tankHeight = cfg.substring(sep2 + 1, sep3).toFloat();
    offset     = cfg.substring(sep3 + 1, sep4).toFloat();
    ap_ssid    = cfg.substring(sep4 + 1, sep5);
    ap_pass    = cfg.substring(sep5 + 1, sep6);
    ap_ip      = cfg.substring(sep6 + 1);
  }

  if(LABEL_DEBUG){
    Serial.print("SSID: "); Serial.println(ssid);
    Serial.print("PASS: "); Serial.println(pass);
    Serial.print("Altura del tanque: "); Serial.println(tankHeight);
    Serial.print("OFFSET: "); Serial.println(offset);
    Serial.print("AP_SSID: "); Serial.println(ap_ssid);
    Serial.print("AP_PASS: "); Serial.println(ap_pass);
    Serial.print("AP_IP AP: "); Serial.println(ap_ip);
  }

  delay(10);
  if (WIFI_ACCESS_POINT==true && WIFI_STATION==true) WiFi.mode(WIFI_AP_STA);
  if (WIFI_ACCESS_POINT==true && WIFI_STATION==false) WiFi.mode(WIFI_AP);
  if (WIFI_ACCESS_POINT==false && WIFI_STATION==true) WiFi.mode(WIFI_STA);

  // Conexión como cliente STA
  if(WIFI_STATION==true){
    WiFi.begin(ssid.c_str(), pass.c_str());
    if(LABEL_DEBUG) Serial.printf("\nConectando a %s:\n", ssid.c_str()); 
    connectionWiFi();
  }

  if(WIFI_ACCESS_POINT==true){
    // Crear red propia como AP
    IPAddress local_ip;
    if (local_ip.fromString(ap_ip)) {
        WiFi.softAPConfig(local_ip, local_ip, IPAddress(255, 255, 255, 0));
        WiFi.softAP(ap_ssid.c_str(), ap_pass.c_str());   
    } else {
      if(LABEL_DEBUG) Serial.printf("\nIP de AP invalida: '%s', se usara la default\n", ap_ip.c_str());
    }
    if(LABEL_DEBUG){
      WiFi.softAP(ap_ssid.c_str(), ap_pass.c_str());
      Serial.println("Punto de acceso activo:");
      Serial.print("SSID: "); Serial.println(ap_ssid);
      Serial.print("PASS: "); Serial.println(ap_pass);
      Serial.print("IP AP: "); Serial.println(WiFi.softAPIP());
    }
  }

  // ******************** Ahorro de energía ******************
  // WiFi.setSleepMode(WIFI_LIGHT_SLEEP);


  // ************** FIN-Configuración como cliente ***********

  mdnsOk = setupMDNS();  // intento inicial


  // A partir de aqui vamos a resolver las solicitudes del cliente

  // ======== Cuando ingresen a nuestra página principal ===============================
  server.on("/", HTTP_GET, [](AsyncWebServerRequest *request){
    request->send(LittleFS, "/index.html", "text/html");
  });
  server.on("/index", HTTP_GET, [](AsyncWebServerRequest *request){
    request->send(LittleFS, "/index.html", "text/html");
  });

  server.on("/nivel", HTTP_GET, [](AsyncWebServerRequest *request){
    float dist = measureDistanceCm();
    float porcentaje = 0;
    if (!isnan(dist)) {
      porcentaje = clamp((tankHeight - dist) / (tankHeight-offset) * 100.0f, 0.0f, 100.0f);
    }
    String json = "{";
    json += "\"distancia_cm\":" + String(isnan(dist) ? -1 : dist, 2) + ",";
    json += "\"porcentaje\":" + String(porcentaje, 0);
    json += "}";
    request->send(200, "application/json", json);
  });

  server.on("/config", HTTP_POST, [](AsyncWebServerRequest *request){
  String newSsid    = request->getParam("ssid", true)->value();
  String newPass    = request->getParam("pass", true)->value();
  String newAltura  = request->getParam("altura", true)->value();
  String newOffset  = request->getParam("offset", true)->value();
  String newApSsid  = request->getParam("ap_ssid", true)->value();
  String newApPass  = request->getParam("ap_pass", true)->value();
  String newApIp    = request->getParam("ap_ip", true)->value();
  saveConfig(newSsid + ";" + newPass + ";" + newAltura + ";" + newOffset + ";" + 
           newApSsid + ";" + newApPass + ";" + newApIp);
    request->send(200, "text/plain", "Guardado. Reiniciando...");
    delay(1000);
    ESP.restart();
  });

  server.on("/config", HTTP_GET, [](AsyncWebServerRequest *request){
    request->send(LittleFS, "/config.html", "text/html");
  });

  server.on("/config.json", HTTP_GET, [](AsyncWebServerRequest *request){
  String json = "{";
  json += "\"ssid\":\"" + ssid + "\",";
  json += "\"pass\":\"" + pass + "\",";
  json += "\"altura\":" + String(tankHeight, 1) + ",";
  json += "\"offset\":" + String(offset, 1) + ",";
  json += "\"ap_ssid\":\"" + ap_ssid + "\",";
  json += "\"ap_pass\":\"" + ap_pass + "\",";
  json += "\"ap_ip\":\"" + ap_ip + "\"";;
  json += "}";
  request->send(200, "application/json", json);
  });
  //  ==================== Cuando no encuentra el mensaje ===============================
  server.onNotFound([](AsyncWebServerRequest *request)
                    { request->send(404, "text/html", "<h1>TANQUE PRINCIPAL: ERROR-404-</h1>Pagina NO encontrada</br>Intenta otra pagina</br>"); });
  //*************************  Acciones *****************************

  // Inicializo variables temporales
  count_print=0;

  // Iniciamos servidor WEB
  server.begin();
}

void loop()
{
  MDNS.update();

  count_print++;
  if (count_print==LOOP_PRINCIPAL){
    count_print=0;
    // DNS
    mdnsOk = setupMDNS();

    if(WIFI_ACCESS_POINT==true){
      if(LABEL_DEBUG) Serial.printf("\nEstaciones conectadas a soft-AP = %d\n", WiFi.softAPgetStationNum());
    }

    if(WIFI_STATION==true){
      // Mostrar mensaje de exito y dirección IP asignada
      if(WiFi.status() == WL_CONNECTED){
        if(LABEL_DEBUG){
          Serial.println();
          Serial.print("Conectado a:");
          Serial.println(WiFi.SSID()); 
          Serial.print("IP address:");
          Serial.println(WiFi.localIP());
          Serial.print("Potencia del WiFi: ");
          Serial.print(WiFi.RSSI());
          Serial.println(" dBm");
        }
      }
      else{
        WiFi.reconnect();
        connectionWiFi(); 
      };
    }
  }
}
