# Práctica 09 — Misiones y rutas (secuencias)

## Objetivo
Combinar movimiento, LEDs y sonidos para completar misiones.

## Reglas de seguridad
- Prueba con velocidad baja (30-50).
- Ten listo el botón **PARAR**.
- Primero conecta por **USB** para configuración inicial.

## Misión 1: Cuadrado
Secuencia (ajusta tiempos según tu robot/superficie):
```
led 0 255 0
avanzar 55
# esperar ~1.2s (envía parar manualmente o por pasos)
parar
girar derecha 55
# esperar ~0.5s
parar
```
Repite 4 veces para formar un cuadrado.

## Misión 2: Patrulla
```
modo manual
led 0 0 255
avanzar 50
# (observa telemetría)
parar
girar izquierda 50
parar
avanzar 50
parar
```

## Misión 3: Estacionamiento
```
avanzar 40
parar
retroceder 35
parar
girar derecha 40
parar
retroceder 35
parar
led 0 255 0
tono 880 200
```

## Misión 4: Inspección con sensores
```
estado
modo luz
# deja que busque luz 10-15s
parar
modo obstaculos
# observa reacción ante objetos
parar
modo manual
```

## Reto
Diseña una misión de "rescate": salir, evitar obstáculo, señalizar con LED/tono y volver al inicio.
