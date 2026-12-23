# Práctica 3 — Control de motores y movimiento preciso

**Nivel:** media  
**Duración:** 60 min  
**Objetivo:** controlar los motores por comandos, entender velocidad/signo y programar una trayectoria.

## Materiales
- Robot mBot2 con firmware CyberLab y capa de hardware adaptada.
- Entorno web conectado (USB o WiFi).
- Cinta aislante para marcar un recorrido en el suelo (cuadrado de 60x60 cm).

## Seguridad
- Prueba primero con velocidad baja (30-40).
- Ten a mano el botón **Parar** o el comando `parar`.
- Deja espacio libre alrededor del robot.

## Desarrollo

### 1. Control individual de motores
Prueba (anota el comportamiento real de tu montaje):

| Comando | Comportamiento observado |
|---|---|
| `motor 1 60` | |
| `motor 2 60` | |
| `motor 1 -60` | |
| `motor 1 0` | |
| `parar` | |

> Si un motor gira al revés, corrígelo en `ConfigHardware.h` / la función `motorSet()` o invierte el signo en tu práctica.

### 2. Movimientos básicos
Usa el panel de control y también la consola:
- `avanzar 50` (2 s) → `parar`
- `retroceder 50` (2 s) → `parar`
- `girar izquierda 50` (0,5 s) → `parar`
- `girar derecha 50` (0,5 s) → `parar`

Ajusta la velocidad con el deslizador y observa la diferencia.

### 3. Trayectoria en cuadrado (editor de prácticas)
Pega en el editor y ajusta los tiempos/velocidades a tu robot:

```
# Práctica 3: cuadrado
avanzar 60
# (espera aprox 1.5 s antes del siguiente comando; ejecútalo paso a paso)
parar
girar derecha 55
parar
avanzar 60
parar
girar derecha 55
parar
avanzar 60
parar
girar derecha 55
parar
avanzar 60
parar
```

Ejecuta con **Ejecutar en el robot** y mide si cierra el cuadrado. Ajusta velocidad/pausas.

### 4. Rampa de velocidad
Prueba: `avanzar 20`, luego 40, 60, 80, 100, y `parar`. Anota a partir de qué valor el robot se mueve con fiabilidad.

## Reto
- Programa una trayectoria "ida y vuelta" o un zigzag usando al menos 8 comandos.
- Añade señales LED (verde = avanza, rojo = parado, azul = giro).
- Entrega el `.txt`.

## Entrega
- Tabla de motores completada.
- Archivo `practica-03-trayectoria.txt`.
- Vídeo corto o demostración al profesor del recorrido.

## Criterios de evaluación
- Identifica correctamente el sentido de cada motor (25%).
- Ejecuta movimientos básicos con control de parada (25%).
- Trayectoria reproducible y documentada (35%).
- Uso de LED como señalización (15%).
