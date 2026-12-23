#pragma once
/*
 * ConfigHardware.h — Capa de adaptación de hardware (mBot2 / CyberPi)
 *
 * MUY IMPORTANTE (mBot2 real):
 * El mBot2 usa CyberPi (ESP32) + mBot2 Shield. Los motores encoder y
 * muchos sensores se controlan por la librería oficial de Makeblock,
 * NO por pines GPIO directos. Este firmware separa la capa de hardware
 * para que puedas adaptarlo sin tocar red/OTA/BT/prácticas.
 *
 * CÓMO ADAPTARLO AL MBOT2 REAL (recomendado):
 *  1. Instala en Arduino IDE el paquete de placas de Makeblock (CyberPi)
 *     y la librería "cyberpi" / "mbot2" oficial.
 *  2. Sustituye las funciones motorSet(), leerUltrasonidosCm(),
 *     leerSensorLinea() y nivelBateriaPct() del .ino por las llamadas
 *     oficiales, por ejemplo (nombres orientativos, confirma en tu lib):
 *       - motores:  Encoder_1.set_speed(v);  Encoder_2.set_speed(-v);
 *       - ultrasón: Ultrasonic2.get_distance();
 *       - línea:    QuadRGB.get_gray(index);
 *       - batería:  Power.get_battery();
 *     y elimina/ajusta los ledcAttachPin de motores.
 *  3. Los pines de abajo sirven como PLANTILLA para una placa ESP32
 *     genérica con puente H y sensores externos (útil para pruebas).
 *
 * Si solo quieres probar red/OTA/BT/consola sin hardware de motor,
 * puedes compilar para "ESP32 Dev Module" con esta plantilla.
 */

// -------------------- PLANTILLA ESP32 GENÉRICO --------------------
// Motores DC (puente H): IN1/IN2 por motor (PWM)
#define PIN_MOTOR1_IN1 26
#define PIN_MOTOR1_IN2 27
#define PIN_MOTOR2_IN1 14
#define PIN_MOTOR2_IN2 12

// Sensor ultrasónico de distancia (HC-SR04 y similares)
#define PIN_TRIG 5
#define PIN_ECHO 18

// Sensores de línea (analógicos) — 4 de exterior a interior
#define PIN_LINEA0 34
#define PIN_LINEA1 35
#define PIN_LINEA2 32
#define PIN_LINEA3 33
#define UMBRAL_LINEA 1800   // ajusta según tu superficie/luz (lee valores con 'estado')

// LED RGB (pines PWM libres; evita conflicto con motores)
#define PIN_LED_R 21
#define PIN_LED_G 22
#define PIN_LED_B 23

// Zumbador/altavoz y batería (divisor resistivo opcional)
#define PIN_ZUMBADOR 15
#define PIN_BATERIA  36

// -------------------- NOTAS DE RED / SEGURIDAD --------------------
// - La contraseña OTA y del AP se define en el .ino (cfgOtaPass).
//   Cámbiala antes de usar en aula.
// - El nombre Bluetooth y la red WiFi se configuran en tiempo real
//   desde el entorno web o por comandos (wifi connect / bt nombre).
// - mDNS publica el robot como: http://cyberlab-mbot2.local (si la red lo permite).
