# Práctica 4 — Sensores, telemetría y gráfica

**Nivel:** media  
**Duración:** 60 min  
**Objetivo:** leer sensores (ultrasonidos, línea/luz, batería), interpretar telemetría JSON y usar la gráfica.

## Materiales
- Robot mBot2 con sensores conectados/adaptados.
- Entorno web conectado.
- Regla, cartulina negra/blanca, linterna.

## Desarrollo

### 1. Telemetría JSON
Ejecuta `estado` y copia una respuesta real. Identifica cada campo:

```json
{"robot":"...","modo":"...","wifi":"...","ipSta":"...","rssi":...,"bateria":...,"distancia":...,"linea":[...]}
```

Explica para qué sirve cada campo.

### 2. Sensor de distancia (ultrasonidos)
Pon un objeto delante del robot a distintas distancias y registra:

| Distancia real (cm) | Distancia medida (cm) | Error |
|---:|---:|---:|
| 10 | | |
| 20 | | |
| 30 | | |
| 50 | | |

Observa la **gráfica de distancia** en el entorno web mientras mueves el objeto.

### 3. Sensores de línea (valores ADC)
En el panel se muestran 4 valores de línea. Prueba:

| Situación | L0 | L1 | L2 | L3 |
|---|---:|---:|---:|---:|
| Sobre blanco | | | | |
| Sobre negro | | | | |
| Borde blanco/negro | | | | |
| Linterna encima | | | | |

Con estos datos decide un `UMBRAL_LINEA` adecuado y ajústalo en `ConfigHardware.h`.

### 4. Señal WiFi y batería
- Anota el `rssi` cerca del punto de acceso y lejos. ¿A partir de qué valor falla?
- Anota el porcentaje de batería al inicio y al final de la sesión.

## Reto
- Define tu propio umbral de línea y justifícalo con la tabla.
- Crea un comando/guía para que el robot muestre por LED si detecta obstáculo a menos de 15 cm (pista: usa modo `obstaculos` y observa, o programa una secuencia de comprobación).
- (Avanzado) Modifica el firmware para que el LED cambie según la distancia.

## Entrega
- JSON anotado + tablas completadas.
- Valor de `UMBRAL_LINEA` elegido y justificación.
- Captura de la gráfica de distancia.

## Criterios de evaluación
- Lectura e interpretación correcta del JSON (25%).
- Medición de distancia con tabla de error (25%).
- Calibración de sensores de línea con umbral justificado (35%).
- Capturas/evidencias (15%).
