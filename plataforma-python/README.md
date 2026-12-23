# CyberLab MBot2 Pro — Plataforma Python (profesional)

Plataforma de escritorio/CLI en **Python** para controlar y monitorear el mBot2 con el firmware `CyberLabMBot2`.  
Es una alternativa profesional al entorno web (`entorno-web/`), usando el **mismo protocolo** del robot.

## Funciones

- Conexión por **WiFi (HTTP REST)** o por **USB serie** (pyserial opcional).
- Telemetría en vivo: robot, modo, WiFi/IP, RSSI, batería, distancia, sensores de línea.
- Control manual: avanzar / retroceder / girar / parar + velocidad.
- Modos del firmware: `manual`, `linea`, `obstaculos`, `luz`, `melodia`, `remoto`.
- Actuadores rápidos: LED RGB y tono.
- Consola de comandos (mismo protocolo que web/serie/BT).
- Prácticas: plantillas configurables, ejecución línea a línea, guardado a `.txt`.
- Configuración remota: WiFi (`wifi connect`) y nombre Bluetooth (`bt nombre`).
- OTA por WiFi: subida de `.bin` a `/update` con confirmación.
- CLI para scripts/diagnóstico (`estado`, `monitor`, `interactivo`, cualquier comando).

## Requisitos

- Python 3.10+ (probado con Python 3.15 en Windows).
- **Sin dependencias obligatorias** para WiFi/GUI (usa `tkinter` + stdlib).
- Para USB serie: `pyserial`.

Instalación opcional (solo si usarás USB serie):
```bash
pip install -r requirements.txt
```

## Configuración (aula/profesor/robots)

Edita `config.json`:
- `profesor`, `materia`, `centro`, `labNombre`
- `robotHostPorDefecto` (ej. `192.168.4.1` en modo AP)
- `robots`: lista de robots del aula
- `practicas`: plantillas de la clase
- `serialBaudRate`, `telemetriaMs`, velocidades

## Uso — GUI (escritorio)

```bash
cd plataforma-python
python run_gui.py
```

1. Escribe la IP del robot (o selecciona uno guardado) y pulsa **Conectar WiFi**.
   - Modo AP del robot: conecta tu PC al WiFi del robot y usa `192.168.4.1`.
   - Modo STA (red del aula): usa la IP que muestra el robot/serie.
2. O conecta por USB con el puerto COM y pulsa **Conectar USB** (requiere `pyserial`).
3. Usa las pestañas Panel / Control / Consola / Prácticas / Config y OTA.

## Uso — CLI

```bash
cd plataforma-python

# Leer estado por WiFi
python run_cli.py --host 192.168.4.1 estado

# Enviar un comando
python run_cli.py --host 192.168.4.1 modo linea
python run_cli.py --host 192.168.4.1 "led 0 255 0"

# Monitor de telemetria (Ctrl+C para salir)
python run_cli.py --host 192.168.4.1 monitor

# Modo interactivo (REPL)
python run_cli.py --host 192.168.4.1 interactivo

# Por USB serie
python run_cli.py --port COM3 estado
```

## Protocolo (compatible con el firmware)

- `GET /api/estado` → JSON de telemetría
- `GET /api/cmd?c=<comando>` → respuesta texto/JSON
- `POST /update` (multipart `update`) → OTA firmware `.bin`

Comandos soportados por el firmware: `estado`, `parar`, `avanzar <v>`, `retroceder <v>`,
`girar izquierda|derecha <v>`, `led <r> <g> <b>`, `tono <hz> <ms>`,
`modo manual|linea|obstaculos|luz|melodia|remoto`,
`wifi scan|connect <ssid> <pass>|ap`, `bt nombre <nombre>`, `reiniciar`, `ayuda`.

## Estructura

```
plataforma-python/
  config.json            # Configuracion del aula/profesor/robots/practicas
  requirements.txt       # pyserial (opcional, para USB)
  run_gui.py             # Entrada GUI
  run_cli.py             # Entrada CLI
  cyberlab/
    __init__.py
    config.py            # Carga de config con defaults
    robot_client.py      # Cliente WiFi/Serial + OTA (mismo protocolo)
    gui.py               # Dashboard Tkinter
    cli.py               # CLI interactiva / one-shot
```

## Notas

- La OTA y la conexión WiFi requieren que el PC y el robot estén en la misma red (o conectados al AP del robot).
- Para USB serie instala `pyserial` y cierra otros programas que usen el COM (Arduino Serial Monitor, etc.).
- El firmware es la fuente de verdad del protocolo; esta plataforma no modifica el firmware.
