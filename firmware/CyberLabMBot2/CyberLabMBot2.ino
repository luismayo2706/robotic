/*
 * ============================================================
 *  CyberLab MBot2 Pro — Firmware propio (ESP32 / CyberPi)
 *  Programación FUERA de mBlock, con:
 *   - WiFi (estación o punto de acceso de configuración)
 *   - Bluetooth serie (SPP) con nombre configurable
 *   - Servidor web REST en red local + mDNS (cyberlab.local)
 *   - Actualización OTA (firmware .bin por red y por Arduino IDE)
 *   - Consola serie USB con comandos (mismo protocolo que BT/web)
 *   - Prácticas integradas seleccionables (línea, obstáculos, luz…)
 *   - Configuración persistente (Preferences/NVS)
 *
 *  Placa objetivo: CyberPi del mBot2 (ESP32). En Arduino IDE
 *  selecciona el paquete de Makeblock para CyberPi o, para probar
 *  la lógica de red/OTA, "ESP32 Dev Module" genérico.
 *
 *  IMPORTANTE (capa de hardware): la placa mBot2 Shield controla los
 *  motores con su librería oficial, no con pines directos del ESP32.
 *  Por eso los pines de motor/sensores están concentrados en
 *  ConfigHardware.h: ajústalos a tu placa/librería oficial CyberPi
 *  sin tocar el resto del firmware (red, OTA, prácticas…).
 * ============================================================
 */
#include <WiFi.h>
#include <WebServer.h>
#include <Preferences.h>
#include <ESPmDNS.h>
#include <ArduinoOTA.h>
#include <BluetoothSerial.h>
#include "ConfigHardware.h"

// ------------------------------------------------------------------
// Estado global de la práctica/modo de trabajo
// ------------------------------------------------------------------
enum Modo { M_MANUAL, M_LINEA, M_OBSTACULOS, M_LUZ, M_MELODIA, M_REMOTO };
Modo modoActual = M_MANUAL;
const char* nombresModo[] = {"manual", "linea", "obstaculos", "luz", "melodia", "remoto"};

// ------------------------------------------------------------------
// Configuración persistente (sobrevive a reinicios y a las OTA)
// ------------------------------------------------------------------
Preferences prefs;
String cfgNombre   = "CyberLab-MBot2";
String cfgSsid     = "";
String cfgPass     = "";
String cfgBtNombre = "CyberLab-MBot2";
String cfgOtaPass  = "cyberlab123";  // ¡Cámbiala en cuanto puedas!

void cargarConfig() {
  prefs.begin("cyberlab", true);
  cfgNombre   = prefs.getString("nombre", cfgNombre);
  cfgSsid     = prefs.getString("ssid", "");
  cfgPass     = prefs.getString("pass", "");
  cfgBtNombre = prefs.getString("bt", cfgBtNombre);
  cfgOtaPass  = prefs.getString("otapass", cfgOtaPass);
  prefs.end();
}
void guardarConfig() {
  prefs.begin("cyberlab", false);
  prefs.putString("nombre", cfgNombre);
  prefs.putString("ssid", cfgSsid);
  prefs.putString("pass", cfgPass);
  prefs.putString("bt", cfgBtNombre);
  prefs.putString("otapass", cfgOtaPass);
  prefs.end();
}

// ------------------------------------------------------------------
// Capa de hardware (ver ConfigHardware.h para mapear tu placa)
// ------------------------------------------------------------------
void motorSet(int puerto, int velocidad) {  // velocidad: -100..100
  velocidad = constrain(velocidad, -100, 100);
  int pwm = map(abs(velocidad), 0, 100, 0, 255);
  if (puerto == 1) {
    ledcWrite(PIN_MOTOR1_IN1, velocidad >= 0 ? pwm : 0);
    ledcWrite(PIN_MOTOR1_IN2, velocidad >= 0 ? 0 : pwm);
  } else {
    ledcWrite(PIN_MOTOR2_IN1, velocidad >= 0 ? pwm : 0);
    ledcWrite(PIN_MOTOR2_IN2, velocidad >= 0 ? 0 : pwm);
  }
}
void motoresParar() { motorSet(1, 0); motorSet(2, 0); }
void robotAvanzar(int v)  { motorSet(1, v);  motorSet(2, v); }
void robotRetroceder(int v) { motorSet(1, -v); motorSet(2, -v); }
void robotGirarIzq(int v) { motorSet(1, -v); motorSet(2, v); }
void robotGirarDer(int v) { motorSet(1, v);  motorSet(2, -v); }

float leerUltrasonidosCm() {
  digitalWrite(PIN_TRIG, LOW); delayMicroseconds(2);
  digitalWrite(PIN_TRIG, HIGH); delayMicroseconds(10);
  digitalWrite(PIN_TRIG, LOW);
  unsigned long dur = pulseIn(PIN_ECHO, HIGH, 30000UL);
  return dur == 0 ? -1 : dur * 0.0343f / 2.0f;
}
int leerSensorLinea(int indice) {  // 0..3, valores ADC
  int pines[4] = {PIN_LINEA0, PIN_LINEA1, PIN_LINEA2, PIN_LINEA3};
  return analogRead(pines[constrain(indice, 0, 3)]);
}
int nivelBateriaPct() {
  int bruto = analogRead(PIN_BATERIA);
  return constrain(map(bruto, 1200, 1650, 0, 100), 0, 100);
}

// ------------------------------------------------------------------
// Telemetría en JSON (la consume el entorno web externo)
// ------------------------------------------------------------------
String telemetriaJson() {
  float dist = modoActual == M_OBSTACULOS ? leerUltrasonidosCm() : -1;
  String json = "{";
  json += "\"robot\":\"" + cfgNombre + "\",";
  json += "\"modo\":\"" + String(nombresModo[modoActual]) + "\",";
  json += "\"ip\":\"" + WiFi.softAPIP().toString() + (WiFi.getMode() & WIFI_STA ? "" : "") + "\",";
  json += "\"wifi\":\"" + (WiFi.status() == WL_CONNECTED ? WiFi.SSID() : (WiFi.getMode() & WIFI_AP ? "AP propio" : "sin red")) + "\",";
  json += "\"ipSta\":\"" + WiFi.localIP().toString() + "\",";
  json += "\"rssi\":" + String(WiFi.RSSI()) + ",";
  json += "\"bateria\":" + String(nivelBateriaPct()) + ",";
  json += "\"distancia\":" + String(dist, 1) + ",";
  json += "\"linea\":[" + String(leerSensorLinea(0)) + "," + String(leerSensorLinea(1)) + "," +
          String(leerSensorLinea(2)) + "," + String(leerSensorLinea(3)) + "]";
  json += "}";
  return json;
}

// ------------------------------------------------------------------
// Prácticas integradas (menú de modos del firmware)
// ------------------------------------------------------------------
unsigned long ultimoPasoPractica = 0;
int notaMelodia = 0;
unsigned long ultimoSonidoMelodia = 0;
// Estados no bloqueantes para el modo obstáculos (no usar delay: bloquea WiFi/web)
enum FaseObs { OBS_AVANZAR, OBS_RETROCEDER, OBS_GIRAR };
FaseObs faseObs = OBS_AVANZAR;
unsigned long faseObsHasta = 0;

void practicaPaso() {
  unsigned long ahora = millis();
  if (ahora - ultimoPasoPractica < 60) return;
  ultimoPasoPractica = ahora;
  switch (modoActual) {
    case M_LINEA: {  // Seguidor de línea con los sensores exteriores
      int izq = leerSensorLinea(0), der = leerSensorLinea(3);
      if (izq > UMBRAL_LINEA && der > UMBRAL_LINEA) robotAvanzar(55);
      else if (izq > UMBRAL_LINEA) robotGirarIzq(45);
      else if (der > UMBRAL_LINEA) robotGirarDer(45);
      else robotAvanzar(35);  // no ve línea: sigue recto despacio
      break;
    }
    case M_OBSTACULOS: {  // Avanza y esquiva a menos de 18 cm (sin bloquear el servidor)
      if (faseObs == OBS_RETROCEDER) {
        robotRetroceder(50);
        if (ahora >= faseObsHasta) { faseObs = OBS_GIRAR; faseObsHasta = ahora + 350; }
      } else if (faseObs == OBS_GIRAR) {
        robotGirarIzq(60);
        if (ahora >= faseObsHasta) { faseObs = OBS_AVANZAR; }
      } else {
        float d = leerUltrasonidosCm();
        if (d > 0 && d < 18) { faseObs = OBS_RETROCEDER; faseObsHasta = ahora + 250; robotRetroceder(50); }
        else robotAvanzar(60);
      }
      break;
    }
    case M_LUZ: {  // Gira buscando la mayor luz (sensor central)
      static unsigned long ultimoGiro = 0;
      if (ahora - ultimoGiro > 300) {
        ultimoGiro = ahora;
        if (leerSensorLinea(1) > leerSensorLinea(2)) robotGirarIzq(40);
        else robotGirarDer(40);
      }
      break;
    }
    case M_MELODIA: {  // Escala musical con el zumbador (sin bloquear el servidor)
      static const int notas[] = {262, 294, 330, 349, 392, 440, 494, 523};
      if (ahora - ultimoSonidoMelodia >= 400) {
        ultimoSonidoMelodia = ahora;
        if (notaMelodia >= 8) notaMelodia = 0;
        tone(PIN_ZUMBADOR, notas[notaMelodia], 320);
        notaMelodia++;
      }
      break;
    }
    default: break;  // manual/remoto: mandan los comandos externos
  }
}

// ------------------------------------------------------------------
// Protocolo de comandos (el mismo por USB, Bluetooth y web)
//   motor <1|2> <velocidad>   parar   avanzar <v>  retroceder <v>
//   girar izquierda|derecha <v>   led <r> <g> <b>  tono <hz> <ms>
//   modo <nombre>   estado   wifi scan   wifi connect <ssid> <pass>
//   wifi ap   bt nombre <nombre>   reiniciar   ayuda
// ------------------------------------------------------------------
BluetoothSerial btSerial;
WebServer servidor(80);

void responder(String texto) {
  Serial.println(texto);
  if (btSerial.hasClient()) btSerial.println(texto);
}

void procesarComando(String linea) {
  linea.trim();
  if (!linea.length()) return;
  int espacios[4], nesp = 0;
  for (int i = 0; i < linea.length() && nesp < 4; i++)
    if (linea[i] == ' ') espacios[nesp++] = i;
  String cmd = nesp ? linea.substring(0, espacios[0]) : linea;
  cmd.toLowerCase();

  if (cmd == "ayuda") {
    responder("Comandos: estado | motor 1|2 vel | parar | avanzar v | retroceder v |");
    responder("girar izquierda|derecha v | led r g b | tono hz ms | modo manual|linea|obstaculos|luz|melodia|remoto |");
    responder("wifi scan | wifi connect ssid pass | wifi ap | bt nombre X | reiniciar");
  } else if (cmd == "estado") {
    responder(telemetriaJson());
  } else if (cmd == "parar") {
    motoresParar(); responder("{\"ok\":\"parado\"}");
  } else if (cmd == "motor" && nesp >= 2) {
    int puerto = linea.substring(espacios[0] + 1, espacios[1]).toInt();
    int vel = linea.substring(espacios[1] + 1).toInt();
    motorSet(puerto, vel);
    responder("{\"ok\":\"motor\"}");
  } else if (cmd == "avanzar") {
    robotAvanzar(linea.substring(espacios[0] + 1).toInt()); responder("{\"ok\":\"avanzando\"}");
  } else if (cmd == "retroceder") {
    robotRetroceder(linea.substring(espacios[0] + 1).toInt()); responder("{\"ok\":\"retrocediendo\"}");
  } else if (cmd == "girar" && nesp >= 2) {
    String lado = linea.substring(espacios[0] + 1, espacios[1]);
    int v = linea.substring(espacios[1] + 1).toInt();
    if (lado == "izquierda") robotGirarIzq(v); else robotGirarDer(v);
    responder("{\"ok\":\"girando\"}");
  } else if (cmd == "led" && nesp >= 3) {
    int r = linea.substring(espacios[0] + 1, espacios[1]).toInt();
    int finG = (nesp > 2) ? espacios[2] : (int)linea.length();
    int g = linea.substring(espacios[1] + 1, finG).toInt();
    int b = (nesp > 2) ? linea.substring(espacios[2] + 1).toInt() : 0;
    ledcWrite(PIN_LED_R, constrain(r, 0, 255));
    ledcWrite(PIN_LED_G, constrain(g, 0, 255));
    ledcWrite(PIN_LED_B, constrain(b, 0, 255));
    responder("{\"ok\":\"led\"}");
  } else if (cmd == "tono" && nesp >= 1) {
    int finHz = (nesp > 1) ? espacios[1] : (int)linea.length();
    int hz = linea.substring(espacios[0] + 1, finHz).toInt();
    int ms = (nesp > 1) ? linea.substring(espacios[1] + 1).toInt() : 300;
    tone(PIN_ZUMBADOR, hz, ms);
    responder("{\"ok\":\"tono\"}");
  } else if (cmd == "modo" && nesp >= 1) {
    String nombre = linea.substring(espacios[0] + 1);
    nombre.toLowerCase();
    for (int i = 0; i < 6; i++) {
      if (nombre == nombresModo[i]) {
        modoActual = (Modo)i;
        motoresParar();
        faseObs = OBS_AVANZAR; faseObsHasta = 0; notaMelodia = 0; ultimoSonidoMelodia = 0;
        break;
      }
    }
    responder("{\"ok\":\"modo\",\"modo\":\"" + String(nombresModo[modoActual]) + "\"}");
  } else if (cmd == "wifi" && nesp >= 1) {
    String sub = linea.substring(espacios[0] + 1, nesp > 1 ? espacios[1] : linea.length());
    if (sub == "scan") {
      int n = WiFi.scanNetworks();
      String lista = "{\"wifi\":[";
      for (int i = 0; i < n; i++) {
        if (i) lista += ",";
        lista += "\"" + WiFi.SSID(i) + "\"";
      }
      responder(lista + "]}");
    } else if (sub == "connect" && nesp >= 3) {
      cfgSsid = linea.substring(espacios[1] + 1, espacios[2]);
      cfgPass = linea.substring(espacios[2] + 1);
      guardarConfig();
      responder("{\"ok\":\"reiniciando para conectar\"}");
      delay(400); ESP.restart();
    } else if (sub == "ap") {
      cfgSsid = ""; guardarConfig();
      responder("{\"ok\":\"reiniciando en modo AP\"}");
      delay(400); ESP.restart();
    } else responder("{\"error\":\"uso: wifi scan|connect ssid pass|ap\"}");
  } else if (cmd == "bt" && nesp >= 2) {
    cfgBtNombre = linea.substring(espacios[1] + 1);
    guardarConfig();
    responder("{\"ok\":\"reiniciando para aplicar nombre BT\"}");
    delay(400); ESP.restart();
  } else if (cmd == "reiniciar") {
    responder("{\"ok\":\"reiniciando\"}"); delay(300); ESP.restart();
  } else {
    responder("{\"error\":\"comando no reconocido, prueba 'ayuda'\"}");
  }
}

// ------------------------------------------------------------------
// Servidor web (API REST sencilla para el entorno externo y el móvil)
// ------------------------------------------------------------------
void enviarJson(String cuerpo) {
  servidor.sendHeader("Access-Control-Allow-Origin", "*");
  servidor.send(200, "application/json", cuerpo);
}

void registrarRutas() {
  servidor.on("/", HTTP_GET, []() {
    if (WiFi.getMode() & WIFI_AP) {  // portal de configuración en modo AP
      String html = "<h2>CyberLab MBot2 — Configuración</h2><form action=/config method=POST>"
                    "WiFi (SSID): <input name=ssid><br>Contraseña: <input name=pass type=password><br>"
                    "<button>Guardar y conectar</button></form>";
      servidor.send(200, "text/html", html);
    } else {
      servidor.sendHeader("Access-Control-Allow-Origin", "*");
      servidor.send(200, "text/plain", "CyberLab MBot2 Pro en marcha. Usa el entorno web CyberLab.");
    }
  });
  servidor.on("/config", HTTP_POST, []() {
    cfgSsid = servidor.arg("ssid"); cfgPass = servidor.arg("pass");
    guardarConfig();
    servidor.send(200, "text/html", "<p>Guardado. Reiniciando para conectar…</p>");
    delay(600); ESP.restart();
  });
  servidor.on("/api/estado", HTTP_GET, []() { enviarJson(telemetriaJson()); });
  servidor.on("/api/cmd", HTTP_GET, []() {
    procesarComando(servidor.arg("c"));
    enviarJson("{\"ok\":true}");
  });
  servidor.on("/api/motor", HTTP_GET, []() {
    motorSet(servidor.arg("m").toInt(), servidor.arg("s").toInt());
    enviarJson("{\"ok\":true}");
  });
  servidor.on("/api/parar", HTTP_GET, []() { motoresParar(); enviarJson("{\"ok\":true}"); });
  servidor.on("/api/modo", HTTP_GET, []() {
    procesarComando("modo " + servidor.arg("m"));
    enviarJson("{\"ok\":true,\"modo\":\"" + String(nombresModo[modoActual]) + "\"}");
  });
  // OTA por red: sube el .bin desde el entorno web (Update de ESP32)
  servidor.on("/update", HTTP_OPTIONS, []() {
    servidor.sendHeader("Access-Control-Allow-Origin", "*");
    servidor.sendHeader("Access-Control-Allow-Methods", "POST, OPTIONS");
    servidor.sendHeader("Access-Control-Allow-Headers", "Content-Type");
    servidor.send(204);
  });
  servidor.on("/update", HTTP_POST, []() {
    servidor.sendHeader("Connection", "close");
    servidor.sendHeader("Access-Control-Allow-Origin", "*");
    servidor.send(200, "text/plain", Update.hasError() ? "ERROR OTA" : "OK — reiniciando");
    delay(400); ESP.restart();
  }, []() {
    HTTPUpload &subida = servidor.upload();
    if (subida.status == UPLOAD_FILE_START) {
      if (!Update.begin(UPDATE_SIZE_UNKNOWN)) Update.abort();
    } else if (subida.status == UPLOAD_FILE_WRITE) {
      Update.write(subida.buf, subida.currentSize);
    } else if (subida.status == UPLOAD_FILE_END) {
      Update.end(true);
    }
  });
  servidor.begin();
}

// ------------------------------------------------------------------
// Arranque
// ------------------------------------------------------------------
void setup() {
  Serial.begin(115200);
  cargarConfig();

  // Motores (PWM LEDC) y sensores
  // NOTA ESP32 Arduino core: este código usa la API LEDC 2.x (ledcSetup/ledcAttachPin).
  // Si usas core 3.x, cambia a: ledcAttach(PIN_MOTOR1_IN1, 1000, 8); ... y ledcWrite(PIN, duty).
  // El paquete CyberPi de Makeblock suele basarse en core 2.x.
  ledcSetup(0, 1000, 8); ledcSetup(1, 1000, 8); ledcSetup(2, 1000, 8); ledcSetup(3, 1000, 8);
  ledcAttachPin(PIN_MOTOR1_IN1, 0); ledcAttachPin(PIN_MOTOR1_IN2, 1);
  ledcAttachPin(PIN_MOTOR2_IN1, 2); ledcAttachPin(PIN_MOTOR2_IN2, 3);
  ledcSetup(4, 5000, 8); ledcSetup(5, 5000, 8); ledcSetup(6, 5000, 8);
  ledcAttachPin(PIN_LED_R, 4); ledcAttachPin(PIN_LED_G, 5); ledcAttachPin(PIN_LED_B, 6);
  pinMode(PIN_TRIG, OUTPUT); pinMode(PIN_ECHO, INPUT);
  pinMode(PIN_ZUMBADOR, OUTPUT);

  // Red: intenta estación; si no hay credenciales o falla, punto propio
  WiFi.mode(WIFI_AP_STA);
  bool conectado = false;
  if (cfgSsid.length()) {
    WiFi.begin(cfgSsid.c_str(), cfgPass.c_str());
    for (int i = 0; i < 24 && WiFi.status() != WL_CONNECTED; i++) delay(500);
    conectado = WiFi.status() == WL_CONNECTED;
  }
  if (!conectado) {
    WiFi.softAP(cfgBtNombre.c_str(), cfgOtaPass.c_str());  // AP de configuración
    Serial.println("Modo AP (configuración): " + WiFi.softAPIP().toString());
  } else {
    WiFi.softAPdisconnect(true);
    Serial.println("WiFi conectado: " + WiFi.localIP().toString());
  }
  MDNS.begin(cfgNombre.c_str());  // http://cyberlab-mbot2.local
  MDNS.addService("http", "tcp", 80);

  // Bluetooth serie (nombre configurable; se aplica al reiniciar)
  btSerial.begin(cfgBtNombre);

  // OTA por red (misma clave que el AP: cámbiala en ConfigHardware)
  ArduinoOTA.setHostname(cfgNombre.c_str());
  ArduinoOTA.setPassword(cfgOtaPass.c_str());
  ArduinoOTA.begin();

  registrarRutas();
  responder("{\"listo\":\"" + cfgNombre + "\",\"ayuda\":\"escribe 'ayuda'\"}");
}

String lineaSerial = "";
String lineaBt = "";
void loop() {
  servidor.handleClient();
  ArduinoOTA.handle();

  if (Serial.available()) {
    char c = Serial.read();
    if (c == '\n' || c == '\r') { procesarComando(lineaSerial); lineaSerial = ""; }
    else lineaSerial += c;
  }
  if (btSerial.available()) {
    char c = btSerial.read();
    if (c == '\n' || c == '\r') { procesarComando(lineaBt); lineaBt = ""; }
    else lineaBt += c;
  }
  practicaPaso();
}
