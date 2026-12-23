# Práctica 6 — Actualización OTA y proyecto final (entrega profesional)

**Nivel:** alta / proyecto  
**Duración:** 2-3 sesiones  
**Objetivo:** dominar el ciclo profesional de firmware (modificar → compilar → OTA → probar) y entregar un proyecto propio.

## Materiales
- Robot mBot2 con firmware CyberLab funcionando en red.
- Arduino IDE con soporte CyberPi/ESP32.
- Entorno web.

## Parte A — Ciclo OTA

### 1. Modificar el firmware
Haz un cambio pequeño y visible, por ejemplo:
- Cambia el nombre por defecto: `cfgNombre = "Robot-Equipo3";`
- Cambia la melodía (notas del array en `M_MELODIA`).
- Añade un comando nuevo en `procesarComando()`, por ejemplo `saludo` que encienda LED verde y toque un tono.

### 2. Compilar y exportar
1. En Arduino IDE: **Sketch → Export Compiled Binary**.
2. Localiza el `.bin` generado (carpeta del sketch / `build`).

### 3. Subir por OTA
1. Conecta el entorno web al robot por WiFi.
2. Sube el `.bin` en "Actualizar firmware (OTA)".
3. Espera el reinicio y verifica el cambio (`estado`, o tu nuevo comando).

> Si la OTA falla: comprueba que estás en la misma red, que la IP es correcta y que hay espacio suficiente. Como respaldo, flashea por USB.

### 4. Versionado (recomendado)
Lleva un registro en una tabla:

| Versión | Fecha | Cambio | Responsable | Resultado |
|---|---|---|---|---|
| v1.0 | | Firmware base CyberLab | | OK |
| v1.1 | | ... | | |

## Parte B — Proyecto final (elige uno)

### Opción 1: Robot de servicio en aula
Recorre un pasillo, evita obstáculos y emite señal sonora/LED al llegar a "paradas".

### Opción 2: Patrulla de línea con telemetría
Sigue una pista y registra (capturas) la telemetría durante el recorrido; ajusta umbrales.

### Opción 3: Robot controlado por red (teleoperado)
Control desde el entorno web con un "puesto de control": panel de mando + consola + telemetría. Demuestra control desde otro PC.

### Opción 4: Propuesta libre
Define con el profesor objetivo, sensores, comandos nuevos y criterio de éxito.

## Entregables (formato profesional)

1. **Código**: carpeta del firmware (`.ino` + `ConfigHardware.h`) con tus cambios comentados.
2. **Práctica/comandos**: archivo `.txt` exportado desde el editor.
3. **Hoja técnica** (1 página): nombre del robot, IP, nombre BT, versión firmware, cambios realizados.
4. **Registro de versiones** (tabla Parte A).
5. **Demostración** en vivo + vídeo corto (30-60 s).

## Criterios de evaluación (rúbrica)

| Criterio | Puntos |
|---|---:|
| Firmware compila y se sube por OTA/USB | 20 |
| Modificación propia funcional (comando/modo/parámetro) | 25 |
| Configuración WiFi/BT/red documentada | 15 |
| Práctica reproducible (comandos + pasos) | 20 |
| Demostración y trabajo en equipo/seguridad | 10 |
| Documentación (hoja técnica + versiones) | 10 |
| **Total** | **100** |

## Normas de seguridad y aula
- Un robot en movimiento a la vez por zona de pruebas.
- Botón **Parar** siempre accesible; velocidad máxima acordada con el profesor.
- No modificar la red/OTA de robots de otros equipos.
- Guardar la clave de OTA/AP en lugar seguro (no publicarla).
