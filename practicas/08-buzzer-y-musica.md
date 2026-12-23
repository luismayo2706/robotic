# Práctica 08 — Zumbador y música

## Objetivo
Programar señales sonoras y melodías con el comando `tono`.

## Comandos
- `tono <hz> <ms>` (frecuencia en Hz, duración en ms)
- `modo melodia`

## Actividades

### 1. Tonos básicos
Prueba:
- `tono 262 300` (Do)
- `tono 294 300` (Re)
- `tono 330 300` (Mi)
- `tono 349 300` (Fa)
- `tono 392 300` (Sol)
- `tono 440 300` (La)
- `tono 494 300` (Si)
- `tono 523 400` (Do alto)

### 2. Bocina de reversa
```
led 255 255 255
tono 1000 200
tono 800 200
tono 1000 200
```

### 3. Alarma de proximidad
Ejecuta `modo obstaculos` y observa. Luego crea una alarma manual:
```
led 255 0 0
tono 1200 150
led 0 0 0
tono 0 80
led 255 0 0
tono 1200 150
```

### 4. Melodía del firmware
`modo melodia`

## Reto
Compón una melodía de 8 notas y ejecútala como práctica (líneas `tono ...`).
