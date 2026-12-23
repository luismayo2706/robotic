# Práctica 5 — Modos autónomos: seguidor de línea y evita-obstáculos

**Nivel:** media-alta  
**Duración:** 60-90 min  
**Objetivo:** usar y comprender los modos integrados del firmware, ajustar parámetros y diseñar una pista/reto.

## Materiales
- Robot mBot2 adaptado (motores + sensor de línea + ultrasónico).
- Cinta aislante negra sobre fondo claro (pista) o pista impresa.
- Cajas/obstáculos blandos.
- Entorno web.

## Desarrollo

### 1. Modo seguidor de línea
1. Coloca el robot sobre la pista.
2. Desde el entorno web pulsa el modo **Línea** (o `modo linea`).
3. Observa el comportamiento. Registra:
   - ¿Sigue la línea recta?
   - ¿Pierde la curva?
   - ¿Oscila mucho?
4. Para ajustar, modifica en `ConfigHardware.h`:
   - `UMBRAL_LINEA` (sensibilidad blanco/negro)
   y en el `.ino` las velocidades del caso `M_LINEA` (55/45/35).
5. Recompila, sube (USB u OTA) y vuelve a probar. Anota los valores finales.

### 2. Modo evita-obstáculos
1. Activa **Obstáculos** (`modo obstaculos`).
2. Pon la mano/una caja delante a distintas distancias.
3. Ajusta en el código: distancia de detección (18 cm), velocidad y tiempos de giro.
4. Comprueba que el servidor web sigue respondiendo durante el modo (telemetría se actualiza): esto confirma que el modo es no bloqueante.

### 3. Modo luz
1. Activa **Luz** (`modo luz`).
2. Ilumina un lado del robot con una linterna y observa.
3. Explica qué sensores usa y cómo decide el giro.

### 4. Prueba de modos desde el editor
Usa el editor de prácticas para lanzar una secuencia:
```
# demo modos
modo linea
# (observar 10 s)
modo obstaculos
# (observar 10 s)
parar
estado
```

## Reto de aula (en equipos)
- Diseña una pista con: recta, curva suave, curva cerrada y un cruce.
- El robot debe completarla sin salirse.
- Entrega una "hoja de ajuste": umbral, velocidades y 2 problemas encontrados con su solución.

## Entrega
- Valores de calibración (umbral/velocidades) antes y después.
- Hoja de ajuste del reto.
- Vídeo/demostración del recorrido.

## Criterios de evaluación
- Calibración del umbral con evidencia (25%).
- Ajuste de velocidades y comprensión del código del modo (30%).
- Robot completa el reto de pista (30%).
- Documentación de problemas/soluciones (15%).
