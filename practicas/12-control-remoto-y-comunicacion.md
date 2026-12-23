# Práctica 12 — Control remoto y comunicación

## Objetivo
Usar el modo remoto y entender los canales de comunicación (USB, WiFi, Bluetooth).

## Canales
- **USB (primero):** configuración inicial y diagnóstico confiable.
- **WiFi:** control por dashboard (web/Python) y telemetría.
- **Bluetooth:** control desde app/terminal BT (según firmware).

## Actividades

### 1. USB
1. Conecta por USB.
2. Envía `estado`, `led 0 0 255`, `tono 440 200`.

### 2. WiFi
1. Configura WiFi con `wifi connect <ssid> <pass>`.
2. Conecta por IP en el dashboard.
3. Compara latencia con USB.

### 3. Modo remoto
```
modo remoto
avanzar 50
parar
girar derecha 50
parar
modo manual
```

## Reto
Define qué canal usarías en cada caso: configuración, clase, competencia, demostración.
