# Práctica 2 — Configuración de WiFi, Bluetooth y acceso por red

**Nivel:** iniciación-media  
**Duración:** 45-60 min  
**Objetivo:** configurar la red y el Bluetooth del robot, y acceder a él de forma remota por la LAN.

## Materiales
- Robot mBot2 con firmware CyberLab.
- Cable USB (para la configuración inicial si no hay red).
- Red WiFi del aula (SSID y contraseña).
- PC/móvil con navegador.

## Desarrollo

### 1. Modo punto de acceso (AP)
1. Si el robot no tiene WiFi configurado, crea un AP propio.
2. En el Monitor Serie (o consola USB del entorno) verás un mensaje tipo "Modo AP (configuración): 192.168.4.1".
3. Conecta tu PC al WiFi del robot (`CyberLab-MBot2`, clave la de OTA por defecto).
4. En el entorno web conecta a `192.168.4.1`. Comprueba `estado`.

### 2. Conectar el robot a la red del aula
1. En el panel "Configuración del robot" escribe el **SSID** y la **contraseña** del aula.
2. Pulsa **Guardar WiFi y reconectar** (equivale a `wifi connect <ssid> <pass>`).
3. El robot reinicia y se une a la red del aula. Vuelve a conectar tu PC a la red del aula.
4. Localiza la IP del robot:
   - por Monitor Serie al arrancar, o
   - comando `wifi scan` / `estado` cuando estés conectado por USB, o
   - probando `http://cyberlab-mbot2.local/api/estado` (mDNS).
5. Conecta el entorno web a la nueva IP.

### 3. Configurar Bluetooth
1. Con el robot conectado (USB o WiFi), escribe un nombre de equipo: `Robot-Equipo3`.
2. En "Bluetooth" pulsa **Aplicar nombre BT** (o comando `bt nombre Robot-Equipo3`).
3. El robot reinicia. Empareja tu móvil/PC con `Robot-Equipo3`.
4. Abre una app de terminal Bluetooth (SPP) a 115200 y envía `estado`.

### 4. Acceso remoto por red (API REST)
Desde un navegador en otro equipo de la misma red, abre:
- `http://IP_DEL_ROBOT/api/estado`
- `http://IP_DEL_ROBOT/api/cmd?c=led%200%200%20255`
- `http://IP_DEL_ROBOT/api/cmd?c=parar`

Anota qué devuelve cada URL.

## Reto
- Monta una "ficha de robot" de tu equipo con: nombre, IP, nombre BT, RSSI, y 3 comandos de prueba con su respuesta.
- Demuestra que otro compañero puede controlar tu robot desde su ordenador usando solo la IP.

## Entrega
- Ficha de robot (tabla).
- Captura de `estado` por WiFi y captura/nota de la conexión Bluetooth.
- Respuestas de las 3 URLs de la API.

## Criterios de evaluación
- Robot conectado a la red del aula (30%).
- Bluetooth renombrado y probado (25%).
- Acceso remoto por API desde otro equipo (25%).
- Ficha completa y clara (20%).
