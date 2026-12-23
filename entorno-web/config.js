/* CyberLab MBot2 Pro - Configuracion del entorno (edita este archivo)
 * Este archivo permite adaptar el entorno a tu aula/centro sin tocar el codigo.
 */
window.CYBERLAB_CONFIG = {
  // Identidad del aula / profesor
  labNombre: "CyberLab MBot2 Pro",
  labSubtitulo: "Entorno externo de programacion y control",
  profesor: "Prof. Jose Luis Mayo Galeana",
  materia: "Tecnologias y Robotica",
  centro: "",

  // Robot por defecto (IP o mDNS). Dejalo vacio para escribirlo manualmente.
  robotHostPorDefecto: "192.168.4.1",   // 192.168.4.1 = modo AP del robot
  robotNombrePorDefecto: "CyberLab-MBot2",

  // Conexion
  telemetriaMs: 1500,        // intervalo de lectura de telemetria (ms)
  serialBaudRate: 115200,    // baudios USB serie

  // Control
  velocidadInicial: 60,
  velocidadMin: 10,
  velocidadMax: 100,

  // UI
  mostrarJoystick: true,     // joystick tactil para movil/tablet
  mostrarGrafica: true,
  tema: "oscuro",            // "oscuro" (por defecto)

  // Lista de robots del aula (opcional): aparece como accesos rapidos
  // Ejemplo: [{ nombre: "Robot 1", host: "192.168.1.51" }, { nombre: "Robot 2", host: "192.168.1.52" }]
  robots: [
    // { nombre: "Robot AP (configuracion)", host: "192.168.4.1" },
    // { nombre: "Robot aula 1", host: "192.168.1.51" }
  ],

  // Practicas visibles en el selector (puedes anadir las tuyas)
  practicas: [
    { id: "diagnostico", nombre: "01 - Diagnostico y seguridad (USB primero)", codigo: "# Practica 01: Diagnostico y seguridad\n# IMPORTANTE: conecta primero por USB para la configuracion inicial.\nestado\nwifi scan\n# Prueba motores a baja velocidad:\navanzar 30\nparar\ngirar izquierda 30\nparar\nled 0 0 255\ntono 440 150\n" },
    { id: "movimiento", nombre: "02 - Movimientos basicos", codigo: "# Practica 02: Movimientos basicos\n# Usa velocidad baja y ten listo PARAR\navanzar 50\nparar\nretroceder 50\nparar\ngirar izquierda 50\nparar\ngirar derecha 50\nparar\n" },
    { id: "cuadrado", nombre: "03 - Trayectoria en cuadrado", codigo: "# Practica 03: Cuadrado (ajusta velocidad/pausas segun tu robot)\nled 0 255 0\navanzar 55\nparar\ngirar derecha 55\nparar\navanzar 55\nparar\ngirar derecha 55\nparar\navanzar 55\nparar\ngirar derecha 55\nparar\navanzar 55\nparar\nled 0 0 0\n" },
    { id: "linea", nombre: "04 - Seguidor de linea", codigo: "# Practica 04: Seguidor de linea\n# Coloca el robot sobre una pista con linea negra\nmodo linea\n# Observa sensores en el Panel. Para detener:\n# parar\n" },
    { id: "obstaculos", nombre: "05 - Evitar obstaculos", codigo: "# Practica 05: Evitar obstaculos\n# El robot avanza y gira cuando detecta un objeto cercano\nmodo obstaculos\n# Reto: cambia la distancia en el firmware (18 cm) y recompila\n# parar\n" },
    { id: "luz", nombre: "06 - Robot curioso (luz)", codigo: "# Practica 06: Seguidor de luz\n# Usa una linterna y observa el comportamiento\nmodo luz\n# Para detener: parar\n" },
    { id: "leds", nombre: "07 - LEDs y semaforo", codigo: "# Practica 07: Senales con LED RGB\nled 255 0 0\ntono 440 150\nled 255 180 0\ntono 660 150\nled 0 255 0\ntono 880 150\nled 0 0 0\n" },
    { id: "musica", nombre: "08 - Buzzer y musica", codigo: "# Practica 08: Melodia (escala)\ntono 262 250\ntono 294 250\ntono 330 250\ntono 349 250\ntono 392 250\ntono 440 250\ntono 494 250\ntono 523 350\n# O usa la melodia del firmware:\n# modo melodia\n" },
    { id: "patrulla", nombre: "09 - Patrulla / mision", codigo: "# Practica 09: Patrulla de inspeccion\nled 0 0 255\navanzar 50\nparar\ngirar izquierda 50\nparar\navanzar 50\nparar\ngirar derecha 50\nparar\nled 0 255 0\ntono 880 200\n" },
    { id: "estacionamiento", nombre: "10 - Estacionamiento", codigo: "# Practica 10: Maniobra de estacionamiento\navanzar 40\nparar\nretroceder 35\nparar\ngirar derecha 40\nparar\nretroceder 30\nparar\nled 255 0 0\ntono 1000 200\n" },
    { id: "remoto", nombre: "11 - Control remoto y comunicacion", codigo: "# Practica 11: Canales de comunicacion\n# 1) Primero por USB (configuracion)\nestado\n# 2) Luego WiFi / remoto\nmodo remoto\navanzar 40\nparar\nmodo manual\n" },
    { id: "red", nombre: "12 - Red y diagnostico WiFi", codigo: "# Practica 12: Diagnostico de red\nestado\nwifi scan\n# Configurar WiFi (reemplaza SSID/PASS):\n# wifi connect MI_RED MI_CLAVE\n# Ver IP en estado y conectar por WiFi\n" },
    { id: "reto", nombre: "13 - Reto final (coreografia)", codigo: "# Practica 13: Coreografia (reto por equipos)\nled 255 0 0\navanzar 50\nparar\nled 0 255 0\ngirar derecha 60\nparar\nled 0 0 255\nretroceder 50\nparar\nled 255 180 0\ntono 523 200\ntono 659 200\ntono 784 300\nled 0 255 0\n" }
  ]
};
