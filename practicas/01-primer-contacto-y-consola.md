# Práctica 1 — Primer contacto y consola de comandos

**Nivel:** iniciación  
**Duración:** 45-60 min  
**Objetivo:** conectar con el robot por USB/WiFi, conocer el protocolo de comandos y leer la telemetría.

## Materiales
- Robot mBot2 con firmware CyberLab cargado.
- Cable USB de datos.
- PC con Chrome/Edge y el entorno web `entorno-web/index.html`.

## Conocimientos previos
- Qué es una IP y un puerto serie (nivel básico).
- Manejo básico del navegador.

## Desarrollo

### 1. Conexión por USB
1. Conecta el robot al PC por USB.
2. Abre `entorno-web/index.html` en Chrome/Edge.
3. Pulsa **Conectar por USB (serie)** y selecciona el puerto del robot.
4. Comprueba que el estado pasa a "Conectado por USB".

### 2. Consola de comandos
Escribe estos comandos en la consola (uno a uno) y anota la respuesta:

| Comando | Qué hace | Respuesta observada |
|---|---|---|
| `ayuda` | lista comandos | |
| `estado` | telemetría JSON | |
| `modo manual` | modo manual | |
| `led 0 255 0` | LED verde | |
| `led 255 0 0` | LED rojo | |
| `led 0 0 0` | apagar LED | |
| `tono 440 300` | pitido 440 Hz | |

### 3. Lectura de telemetría
1. Envía `estado` y localiza en el JSON: `modo`, `bateria`, `distancia`, `linea`.
2. Acerca la mano al sensor ultrasónico y vuelve a pedir `estado`. ¿Cambia `distancia`?
3. Tapa un sensor de línea y observa el valor en el panel de telemetría.

### 4. Prueba por WiFi (si hay red configurada)
1. Anota la IP que muestra `estado`.
2. Desconecta USB, pulsa **Conectar WiFi** e introduce la IP.
3. Repite el comando `estado` y comprueba que responde igual.

## Reto
- Crea una secuencia de 5 comandos (LED + tonos) que haga una "señal de inicio" y ejecútala desde el editor de prácticas.
- Descarga el `.txt` de tu secuencia y entrégalo.

## Entrega
- Tabla de comandos completada.
- Archivo `practica-01-señal.txt` con tu secuencia.
- Captura de la consola mostrando la respuesta a `estado`.

## Criterios de evaluación
- Conecta correctamente por USB y/o WiFi (30%).
- Interpreta la telemetría JSON (30%).
- Secuencia de comandos funcional y entregada (40%).
