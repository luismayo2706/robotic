# Práctica 07 — LEDs y señales de estado

## Objetivo
Usar el LED RGB del robot como sistema de señalización (semáforo, estados, alarmas).

## Comandos
- `led <r> <g> <b>` (0-255)
- `led 0 0 0` apagar

## Actividades

### 1. Semáforo
1. Rojo: `led 255 0 0` (alto)
2. Amarillo: `led 255 180 0` (precaución)
3. Verde: `led 0 255 0` (avanzar)
4. Registra en qué situaciones de aula usarías cada color.

### 2. Estados del robot
- Listo/manual: `led 0 0 255`
- En movimiento: `led 0 255 0`
- Obstáculo/peligro: `led 255 0 0`
- Error/desconectado: `led 255 80 0`

### 3. Secuencia (desde Consola/Prácticas)
Ejecuta esta secuencia:
```
led 255 0 0
tono 440 150
led 255 180 0
tono 660 150
led 0 255 0
tono 880 150
```

## Reto
Diseña un código de colores para tu equipo (ej. "calibrando", "siguiendo línea", "meta alcanzada").
