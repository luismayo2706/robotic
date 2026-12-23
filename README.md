# CyberLab MBot2 Pro

**Entorno profesional para programar el robot mBot2 (CyberPi / ESP32) fuera de mBlock.**  
Autor del proyecto: **José Luis Mayo Galeana** (profesor de Tecnologías y Robótica).

CyberLab permite trabajar con el mBot2 de forma profesional en el aula: firmware propio, actualización OTA, configuración de WiFi y Bluetooth, acceso remoto por red, consola de comandos y prácticas inyectables para el alumnado.

---

## Qué incluye

- **Firmware propio (ESP32/CyberPi)**: `firmware/CyberLabMBot2/`
  - WiFi en modo estación (se conecta a tu red) y modo AP de configuración.
  - mDNS: acceso por nombre `http://cyberlab-mbot2.local` (cuando la red lo permite).
  - API REST HTTP para control y telemetría (`/api/estado`, `/api/cmd`, `/api/motor`, `/api/modo`).
  - Actualización OTA por red: subida de `.bin` desde el navegador (`/update`) y soporte ArduinoOTA.
  - Bluetooth serie (SPP) con nombre configurable.
  - Consola USB serie (115200 baudios) con el mismo protocolo de comandos.
  - Modos/prácticas integradas en firmware: `manual`, `linea`, `obstaculos`, `luz`, `melodia`, `remoto`.
  - Configuración persistente en NVS (Preferences): sobrevive a reinicios y OTA.
- **Entorno web externo (sin mBlock)**: `entorno-web/`
  - Diseño profesional tipo dashboard (pestañas Panel / Control / Consola / Prácticas / Config y OTA).
  - Conexión por WiFi (IP del robot) o por USB serie (Web Serial, Chrome/Edge).
  - Telemetría en directo y gráfica de distancia.
  - Control manual + **joystick táctil** (móvil/tablet) + modos y actuadores rápidos.
  - Consola de comandos.
  - Editor de prácticas (plantillas + ejecución línea a línea + descarga/copiar).
  - Configuración de WiFi y nombre Bluetooth.
  - Actualización de firmware OTA subiendo el `.bin` con barra de progreso.
  - **Configurable** por `config.js` (nombre del aula/profesor, IP por defecto, lista de robots, plantillas).
- **Plataforma Python profesional (escritorio/CLI)**: `plataforma-python/`
  - Misma plataforma en Python (alternativa al web), mismo protocolo del firmware.
  - GUI de escritorio (Tkinter, sin dependencias externas) + CLI para scripts/diagnóstico.
  - WiFi (HTTP) y USB serie (opcional `pyserial`), telemetría, control, modos, consola, prácticas, config WiFi/BT y OTA.
  - Configurable por `config.json` (aula/profesor/robots/plantillas).
- **Prácticas para el alumnado**: `practicas/` (guías numeradas, listas para repartir).

## Estructura del proyecto

```
CyberLab-MBot2-Pro/
├── firmware/
│   └── CyberLabMBot2/
│       ├── CyberLabMBot2.ino      # Firmware principal (red, OTA, BT, API, modos)
│       └── ConfigHardware.h       # Capa de hardware a adaptar a tu placa
├── entorno-web/
│   ├── index.html                 # Interfaz del entorno externo (dashboard por pestañas)
│   ├── styles.css                 # Estilos (tema oscuro profesional)
│   ├── config.js                  # CONFIGURACIÓN del aula/profesor/robots/plantillas
│   └── app.js                     # Lógica (WiFi/Serial, telemetría, joystick, OTA)
├── practicas/
│   ├── 01-primer-contacto-y-consola.md
│   ├── 02-configuracion-wifi-bluetooth-y-red.md
│   ├── 03-control-de-motores-y-movimiento.md
│   ├── 04-sensores-telemetria-y-grafica.md
│   ├── 05-seguidor-de-linea-y-obstaculos.md
│   └── 06-actualizacion-ota-y-proyecto-final.md
├── _referencias/                  # (opcional) repos GitHub usados como referencia de diseño
└── README.md
```

## Requisitos

### Hardware
- Robot **Makeblock mBot2** (CyberPi basado en ESP32 + mBot2 Shield).
- Cable USB-C/datos para el primer flasheo y para conexión serie.
- PC con Windows/macOS/Linux y navegador **Chrome o Edge** (para Web Serial y la UI).

### Software
- [Arduino IDE 2.x](https://www.arduino.cc/en/software).
- Soporte ESP32 / paquete de placa CyberPi de Makeblock (recomendado para el mBot2 real).
- Librerías incluidas en el core ESP32: `WiFi`, `WebServer`, `Preferences`, `ESPmDNS`, `ArduinoOTA`, `BluetoothSerial`, `Update`.

> **Nota mBot2 real:** los motores encoder y sensores del Shield se controlan con la librería oficial de Makeblock/CyberPi, no por GPIO directos. El firmware trae una **capa de hardware** (`ConfigHardware.h` + funciones `motorSet/leerUltrasonicosCm/leerSensorLinea` en el `.ino`) que debes adaptar a las llamadas de la librería oficial. La parte de red, OTA, Bluetooth, consola y API funciona igual.

## Instalación y primer flasheo (USB)

1. Instala Arduino IDE 2.x.
2. Instala el soporte de placas:
   - Para pruebas genéricas: *ESP32 by Espressif* (Gestor de placas).
   - Para mBot2 real: paquete de Makeblock para **CyberPi** y su librería.
3. Abre `firmware/CyberLabMBot2/CyberLabMBot2.ino`.
4. Revisa `ConfigHardware.h` y adapta los pines/llamadas a tu hardware (ver nota anterior).
5. Selecciona la placa (CyberPi / ESP32 Dev Module según tu caso) y el puerto COM.
6. **Importante (seguridad):** cambia `cfgOtaPass` en el `.ino` antes de usar en aula.
7. Pulsa **Subir**. Al terminar, abre el Monitor Serie a **115200** baudios.
8. El robot mostrará su IP/modo y aceptará comandos (`ayuda`).

## Conexión WiFi

### Opción A — Punto de acceso propio (primera vez / sin red)
1. Si no hay WiFi configurado, el robot crea un AP con el nombre `CyberLab-MBot2` (contraseña: la de `cfgOtaPass`).
2. Conecta tu PC al WiFi del robot.
3. Abre el entorno web (`entorno-web/index.html`) y conecta a `192.168.4.1`.
4. En "Configuración del robot" introduce el SSID/clave de tu red de aula y pulsa **Guardar WiFi**.

### Opción B — Conectado a la red del aula
1. El robot se une a la red y muestra su IP en el Monitor Serie (`estado`).
2. Abre el entorno web y conecta por esa IP (o por `cyberlab-mbot2.local`).
3. Ya puedes controlar, ver telemetría y subir prácticas desde cualquier equipo de la misma red.

## Conexión por USB (serie)

1. Conecta el robot por USB.
2. Abre `entorno-web/index.html` en **Chrome o Edge**.
3. Pulsa **Conectar por USB (serie)** y elige el puerto del robot.
4. Funciona la consola, el control y la configuración (no requiere WiFi).

## Conexión Bluetooth

- El firmware expone **Bluetooth Serial (SPP)** con el nombre configurado (`CyberLab-MBot2` por defecto).
- Empareja el PC/móvil con el robot y usa un terminal serie Bluetooth a 115200 baudios.
- Los comandos son los mismos que por USB/WiFi (`ayuda`, `estado`, `avanzar 60`, etc.).
- Puedes cambiar el nombre desde el entorno web o con: `bt nombre MiRobot01` (el robot reinicia para aplicar).

## Acceso remoto por red

- Con el robot en la red WiFi del aula, cualquier equipo de la misma red puede abrir el entorno web y apuntar a la IP del robot.
- API de ejemplo (desde navegador o scripts):
  - `http://<IP>/api/estado` → telemetría JSON.
  - `http://<IP>/api/cmd?c=avanzar%2060` → ejecuta un comando.
  - `http://<IP>/api/cmd?c=parar` → para.
  - `http://<IP>/api/modo?m=linea` → cambia de modo.
- Para acceso fuera de la LAN se recomienda VPN/túnel gestionado por el centro (no exponer el robot directamente a Internet).

## Actualizar el firmware (OTA)

1. En Arduino IDE: **Sketch → Export compiled Binary** (genera el `.bin`).
2. Conecta el entorno web al robot por WiFi.
3. En "Actualizar firmware (OTA)", selecciona el `.bin` y pulsa **Actualizar firmware por red**.
4. Espera a la barra de progreso: el robot se reinicia con el nuevo firmware.
5. La configuración guardada (WiFi/BT/nombre) se mantiene (NVS).

Alternativa: **ArduinoOTA** por puerto de red desde Arduino IDE (mismo hostname/contraseña OTA).

## Comandos (protocolo unificado)

```
ayuda
estado
motor <1|2> <velocidad -100..100>
avanzar <vel> | retroceder <vel> | girar izquierda|derecha <vel> | parar
led <r> <g> <b>
tono <hz> <ms>
modo manual|linea|obstaculos|luz|melodia|remoto
wifi scan
wifi connect <ssid> <pass>
wifi ap
bt nombre <nombre>
reiniciar
```

## Uso en el aula (flujo recomendado)

1. **Profesor** flashea el firmware base por USB y configura el WiFi del aula.
2. **Profesor** abre el entorno web, comprueba telemetría y deja la IP visible.
3. **Alumnado** abre `entorno-web/index.html`, conecta por IP y realiza la práctica de la carpeta `practicas/`.
4. Cada práctica se puede "inyectar" cargando su plantilla en el editor y ejecutándola, o siguiendo la guía paso a paso.
5. Para evaluación: el alumnado entrega el `.txt` de su práctica (botón Descargar) y/o capturas de la consola/telemetría.

## Seguridad y buenas prácticas

- Cambia la contraseña OTA/AP por defecto (`cyberlab123`).
- Usa una red de aula separada si es posible.
- No expongas el puerto del robot a Internet sin autenticación/VPN.
- Antes de una práctica de movimiento, deja espacio libre y ten a mano el botón **Parar**.

## Licencia y créditos

Proyecto educativo creado para uso en el aula por **José Luis Mayo Galeana**.  
Basado en tecnologías abiertas (ESP32/Arduino). mBot2 y CyberPi son productos de Makeblock.
