# Práctica 11 — Diagnóstico y seguridad

## Objetivo
Aprender a diagnosticar el robot y aplicar paradas seguras.

## Checklist antes de operar
- [ ] Robot conectado primero por **USB** (configuración inicial).
- [ ] Batería suficiente.
- [ ] Área libre de obstáculos.
- [ ] Botón **PARAR** localizado.

## Diagnóstico
1. `estado` (verifica modo, IP, batería, sensores).
2. `wifi scan` (verifica redes disponibles).
3. Prueba motores a velocidad baja:
   - `avanzar 30` -> `parar`
   - `retroceder 30` -> `parar`
   - `girar izquierda 30` -> `parar`

## Prueba de seguridad
- Durante un avance, pulsa **PARAR**.
- Verifica que el robot se detiene inmediatamente.
- Prueba `modo manual` para recuperar control.

## Reto
Crea una "tarjeta de salud" del robot con: nombre, IP, RSSI, batería, estado de sensores.
