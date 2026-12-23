/* CyberLab MBot2 Pro — app.js
 * Entorno externo profesional (WiFi/REST + USB/Web Serial) para firmware CyberLab.
 * Configurable por config.js.
 */
(() => {
  'use strict';

  const CFG = Object.assign({
    labNombre: 'CyberLab MBot2 Pro',
    labSubtitulo: 'Entorno externo de programación y control',
    profesor: 'Prof. José Luis Mayo Galeana',
    materia: 'Tecnologías y Robótica',
    centro: '',
    robotHostPorDefecto: '192.168.4.1',
    robotNombrePorDefecto: 'CyberLab-MBot2',
    telemetriaMs: 1500,
    serialBaudRate: 115200,
    velocidadInicial: 60,
    velocidadMin: 10,
    velocidadMax: 100,
    mostrarJoystick: true,
    mostrarGrafica: true,
    robots: [],
    practicas: []
  }, window.CYBERLAB_CONFIG || {});

  // -------------------- Estado --------------------
  let baseUrl = '';
  let modoConexion = null; // 'wifi' | 'serie'
  let timerTelemetria = null;
  let puertoSerie = null;
  let lectorSerie = null;
  let escritorSerie = null;
  let bufferSerie = '';
  let leyendoSerie = false;
  let ultimoDato = null;
  let ultimaRespuestaMs = 0;
  const historialDist = [];

  const $ = (id) => document.getElementById(id);
  const ui = {
    ipRobot: $('ipRobot'), btnWifi: $('btnWifi'), btnSerie: $('btnSerie'), btnDesconectar: $('btnDesconectar'),
    estadoConexion: $('estadoConexion'), pillModo: $('pillModo'),
    tRobot: $('tRobot'), tModo: $('tModo'), tWifi: $('tWifi'), tIp: $('tIp'), tRssi: $('tRssi'),
    tBateria: $('tBateria'), tDistancia: $('tDistancia'), tLinea: $('tLinea'), grafica: $('grafica'),
    badgeTelemetria: $('badgeTelemetria'), graficaUltimo: $('graficaUltimo'),
    infoTransporte: $('infoTransporte'), infoEndpoint: $('infoEndpoint'), infoUltima: $('infoUltima'),
    listaRobots: $('listaRobots'), btnScanRapido: $('btnScanRapido'),
    velocidad: $('velocidad'), velValor: $('velValor'), btnMelodia: $('btnMelodia'),
    consola: $('consola'), comando: $('comando'), btnEnviar: $('btnEnviar'), btnLimpiarConsola: $('btnLimpiarConsola'),
    plantilla: $('plantilla'), editor: $('editor'), btnEjecutar: $('btnEjecutar'), btnDescargar: $('btnDescargar'), btnCopiar: $('btnCopiar'),
    cfgSsid: $('cfgSsid'), cfgPass: $('cfgPass'), btnWifiCfg: $('btnWifiCfg'), cfgBt: $('cfgBt'), btnBtCfg: $('btnBtCfg'),
    ficheroBin: $('ficheroBin'), btnOta: $('btnOta'), progresoOta: $('progresoOta'), otaEstado: $('otaEstado'),
    joy: $('joystick'), joyKnob: $('joystickKnob'), joyX: $('joyX'), joyY: $('joyY'), joyAccion: $('joyAccion')
  };

  // -------------------- Utilidades --------------------
  function log(msg, tipo) {
    const hora = new Date().toLocaleTimeString();
    const prefijo = tipo === 'tx' ? '> ' : tipo === 'err' ? '! ' : '< ';
    ui.consola.textContent += `[${hora}] ${prefijo}${msg}\n`;
    ui.consola.scrollTop = ui.consola.scrollHeight;
  }
  function setEstado(texto, ok) {
    ui.estadoConexion.textContent = texto;
    ui.estadoConexion.className = 'estado' + (ok ? ' on' : '');
    ui.btnDesconectar.disabled = !ok;
    ui.badgeTelemetria.textContent = ok ? 'CONECTADO' : 'EN ESPERA';
    ui.badgeTelemetria.style.color = ok ? '#7ee787' : '';
    ui.infoTransporte.textContent = modoConexion ? (modoConexion === 'wifi' ? 'WiFi (HTTP REST)' : 'USB (Web Serial)') : '—';
    ui.infoEndpoint.textContent = modoConexion === 'wifi' ? baseUrl : (modoConexion === 'serie' ? 'Puerto serie 115200' : '—');
  }
  function vel() { return Number(ui.velValor.textContent) || CFG.velocidadInicial || 60; }
  function normalizarBase(url) {
    url = (url || '').trim();
    if (!url) return '';
    if (!/^https?:\/\//i.test(url)) url = 'http://' + url;
    return url.replace(/\/+$/, '');
  }
  function actualizarUltima() {
    ultimaRespuestaMs = Date.now();
    ui.infoUltima.textContent = new Date(ultimaRespuestaMs).toLocaleTimeString();
  }
  function escapar(s) { return String(s).replace(/[&<>]/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;'}[m])); }

  // -------------------- Config --------------------
  function aplicarConfig() {
    document.title = CFG.labNombre + ' — Entorno externo';
    const set = (id, val) => { const el = $(id); if (el) el.textContent = val; };
    set('cfgLabNombre', CFG.labNombre);
    set('cfgLabSub', CFG.labSubtitulo);
    const meta = [CFG.profesor, CFG.materia, CFG.centro].filter(Boolean).join(' · ');
    set('cfgMetaProf', meta);
    set('cfgFooter', [CFG.labNombre, CFG.profesor, CFG.materia].filter(Boolean).join(' — '));

    ui.velocidad.min = String(CFG.velocidadMin);
    ui.velocidad.max = String(CFG.velocidadMax);
    ui.velocidad.value = String(CFG.velocidadInicial);
    ui.velValor.textContent = String(CFG.velocidadInicial);

    ui.ipRobot.value = CFG.robotHostPorDefecto || '';

    // robots
    ui.listaRobots.innerHTML = '<option value="">Robots…</option>';
    (CFG.robots || []).forEach(r => {
      const opt = document.createElement('option');
      opt.value = r.host || '';
      opt.textContent = r.nombre ? `${r.nombre} (${r.host})` : r.host;
      ui.listaRobots.appendChild(opt);
    });
    ui.listaRobots.addEventListener('change', () => { if (ui.listaRobots.value) ui.ipRobot.value = ui.listaRobots.value; });

    // prácticas
    const practicas = (CFG.practicas && CFG.practicas.length) ? CFG.practicas : [
      { id:'linea', nombre:'Seguidor de línea', codigo:'modo linea\n' }
    ];
    ui.plantilla.innerHTML = '';
    practicas.forEach(p => {
      const opt = document.createElement('option');
      opt.value = p.id; opt.textContent = p.nombre; opt.dataset.codigo = p.codigo || '';
      ui.plantilla.appendChild(opt);
    });

    if (!CFG.mostrarJoystick && ui.joy) {
      const card = ui.joy.closest('.tarjeta');
      if (card) card.style.display = 'none';
    }
  }

  // -------------------- Tabs --------------------
  function prepararTabs() {
    const tabs = Array.from(document.querySelectorAll('.tab[data-tab]'));
    const panels = Array.from(document.querySelectorAll('.tab-panel'));
    tabs.forEach(tab => {
      tab.addEventListener('click', () => {
        tabs.forEach(t => t.classList.toggle('activa', t === tab));
        panels.forEach(p => p.classList.toggle('activa', p.id === 'tab-' + tab.dataset.tab));
      });
    });
  }

  // -------------------- Conexión WiFi --------------------
  async function conectarWifi() {
    baseUrl = normalizarBase(ui.ipRobot.value);
    if (!baseUrl) { log('Indica la IP o el nombre del robot (ej. 192.168.4.1).', 'err'); return; }
    try {
      log('Conectando por WiFi a ' + baseUrl + ' ...');
      const r = await fetch(baseUrl + '/api/estado', { cache: 'no-store' });
      if (!r.ok) throw new Error('HTTP ' + r.status);
      const datos = await r.json();
      modoConexion = 'wifi';
      setEstado('Conectado por WiFi', true);
      log('Conectado. Robot: ' + (datos.robot || '?') + ' | modo: ' + (datos.modo || '?'));
      actualizarUltima();
      aplicarTelemetria(datos);
      arrancarTelemetria();
    } catch (e) {
      modoConexion = null;
      setEstado('Sin conexión', false);
      log('No se pudo conectar por WiFi: ' + e.message + '. Comprueba que estás en la misma red y la IP.', 'err');
    }
  }

  function arrancarTelemetria() {
    pararTelemetria();
    timerTelemetria = setInterval(async () => {
      if (modoConexion !== 'wifi') return;
      try {
        const r = await fetch(baseUrl + '/api/estado', { cache: 'no-store' });
        if (!r.ok) return;
        actualizarUltima();
        aplicarTelemetria(await r.json());
      } catch (_) { /* robot reiniciando o red inestable */ }
    }, Math.max(600, Number(CFG.telemetriaMs) || 1500));
  }
  function pararTelemetria() { if (timerTelemetria) { clearInterval(timerTelemetria); timerTelemetria = null; } }

  // -------------------- Conexión USB (Web Serial) --------------------
  async function conectarSerie() {
    if (!('serial' in navigator)) {
      log('Tu navegador no soporta Web Serial. Usa Chrome o Edge.', 'err');
      return;
    }
    try {
      puertoSerie = await navigator.serial.requestPort();
      await puertoSerie.open({ baudRate: Number(CFG.serialBaudRate) || 115200 });
      escritorSerie = puertoSerie.writable.getWriter();
      modoConexion = 'serie';
      setEstado('Conectado por USB (serie)', true);
      log('Puerto serie abierto a ' + (Number(CFG.serialBaudRate) || 115200) + ' baudios.');
      leyendoSerie = true;
      leerSerie(); // bucle async
      await enviarComando('estado');
    } catch (e) {
      log('No se pudo abrir el puerto serie: ' + e.message, 'err');
      await desconectar();
    }
  }

  async function leerSerie() {
    const decoder = new TextDecoderStream();
    puertoSerie.readable.pipeTo(decoder.writable).catch(() => {});
    lectorSerie = decoder.readable.getReader();
    try {
      while (leyendoSerie) {
        const { value, done } = await lectorSerie.read();
        if (done) break;
        if (value) {
          bufferSerie += value;
          let idx;
          while ((idx = bufferSerie.indexOf('\n')) >= 0) {
            const linea = bufferSerie.slice(0, idx).replace(/\r$/, '').trim();
            bufferSerie = bufferSerie.slice(idx + 1);
            if (linea) procesarLineaEntrante(linea);
          }
        }
      }
    } catch (_) { /* puerto cerrado */ }
  }

  function procesarLineaEntrante(linea) {
    log(linea, 'rx');
    actualizarUltima();
    if (linea.startsWith('{')) {
      try {
        const obj = JSON.parse(linea);
        if (obj && (obj.modo !== undefined || obj.bateria !== undefined || obj.robot !== undefined)) aplicarTelemetria(obj);
      } catch (_) { /* no JSON */ }
    }
  }

  async function enviarSerie(texto) {
    if (!escritorSerie) throw new Error('Puerto serie no abierto');
    const data = new TextEncoder().encode(texto + '\n');
    await escritorSerie.write(data);
  }

  // -------------------- Comandos --------------------
  async function enviarComando(cmd, opts) {
    cmd = (cmd || '').trim();
    if (!cmd) return;
    const silencioso = opts && opts.silencioso;
    if (!silencioso) log(cmd, 'tx');
    try {
      if (modoConexion === 'wifi') {
        const r = await fetch(baseUrl + '/api/cmd?c=' + encodeURIComponent(cmd), { cache: 'no-store' });
        const txt = await r.text();
        if (!silencioso) log(txt, 'rx');
        actualizarUltima();
        if (/^(modo|wifi|bt|reiniciar|estado)/i.test(cmd)) setTimeout(refrescarEstado, 400);
      } else if (modoConexion === 'serie') {
        await enviarSerie(cmd);
      } else {
        log('No hay conexión. Conecta por WiFi o por USB primero.', 'err');
      }
    } catch (e) {
      log('Error enviando comando: ' + e.message, 'err');
    }
  }

  async function refrescarEstado() {
    if (modoConexion === 'wifi') {
      try { const r = await fetch(baseUrl + '/api/estado', { cache: 'no-store' }); if (r.ok) { actualizarUltima(); aplicarTelemetria(await r.json()); } } catch (_) {}
    } else if (modoConexion === 'serie') {
      try { await enviarSerie('estado'); } catch (_) {}
    }
  }

  async function desconectar() {
    pararTelemetria();
    leyendoSerie = false;
    try { if (lectorSerie) { await lectorSerie.cancel(); lectorSerie.releaseLock(); } } catch (_) {}
    try { if (escritorSerie) { escritorSerie.releaseLock(); } } catch (_) {}
    try { if (puertoSerie) { await puertoSerie.close(); } } catch (_) {}
    puertoSerie = null; lectorSerie = null; escritorSerie = null; bufferSerie = '';
    modoConexion = null; baseUrl = '';
    setEstado('Sin conexión', false);
    log('Desconectado.');
  }

  // -------------------- Telemetría --------------------
  function aplicarTelemetria(d) {
    if (!d || typeof d !== 'object') return;
    ultimoDato = d;
    if (d.robot !== undefined) ui.tRobot.textContent = d.robot;
    if (d.modo !== undefined) ui.tModo.textContent = d.modo;
    if (d.wifi !== undefined) ui.tWifi.textContent = d.wifi;
    if (d.ipSta !== undefined || d.ip !== undefined) ui.tIp.textContent = (d.ipSta && d.ipSta !== '0.0.0.0') ? d.ipSta : (d.ip || '—');
    if (d.rssi !== undefined) ui.tRssi.textContent = d.rssi + ' dBm';
    if (d.bateria !== undefined) ui.tBateria.textContent = d.bateria + ' %';
    if (d.distancia !== undefined) {
      const distNum = Number(d.distancia);
      ui.tDistancia.textContent = (distNum >= 0 ? d.distancia + ' cm' : '—');
      if (!Number.isNaN(distNum) && distNum >= 0) {
        historialDist.push(distNum);
        if (historialDist.length > 80) historialDist.shift();
        ui.graficaUltimo.textContent = distNum + ' cm';
        dibujarGrafica();
      }
    }
    if (Array.isArray(d.linea)) ui.tLinea.textContent = d.linea.join('  |  ');
  }

  function dibujarGrafica() {
    const c = ui.grafica; if (!c) return;
    const ctx = c.getContext('2d');
    const w = c.width, h = c.height;
    ctx.clearRect(0, 0, w, h);
    ctx.fillStyle = '#0a0f15'; ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = '#1b2a3d'; ctx.lineWidth = 1;
    for (let i = 0; i < 5; i++) { const y = (h / 4) * i; ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke(); }
    if (historialDist.length < 2) {
      ctx.fillStyle = '#6b7888'; ctx.font = '14px Consolas'; ctx.fillText('Sin datos de distancia todavía', 20, h/2);
      return;
    }
    const max = Math.max(100, ...historialDist);
    ctx.strokeStyle = '#00d4aa'; ctx.lineWidth = 2.5; ctx.beginPath();
    historialDist.forEach((v, i) => {
      const x = (i / (historialDist.length - 1)) * w;
      const y = h - (v / max) * (h - 20) - 10;
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();
    // área suave
    ctx.lineTo(w, h); ctx.lineTo(0, h); ctx.closePath();
    ctx.fillStyle = 'rgba(0,212,170,0.08)'; ctx.fill();
    ctx.fillStyle = '#9fb0c3'; ctx.font = '12px Consolas';
    ctx.fillText('distancia (cm)  máx ' + Math.round(max), 10, 16);
    ctx.fillStyle = '#00d4aa';
    ctx.fillText(String(Math.round(historialDist[historialDist.length - 1])) + ' cm', w - 70, 16);
  }

  // -------------------- Controles --------------------
  function prepararControles() {
    ui.velocidad.addEventListener('input', () => { ui.velValor.textContent = ui.velocidad.value; });

    document.querySelectorAll('[data-cmd]').forEach((btn) => {
      const cmdBase = btn.getAttribute('data-cmd');
      const mantener = btn.hasAttribute('data-mantener');
      const ejecutar = () => {
        if (cmdBase === 'parar') return enviarComando('parar');
        if (cmdBase === 'avanzar' || cmdBase === 'retroceder') return enviarComando(cmdBase + ' ' + vel());
        if (cmdBase.startsWith('girar')) return enviarComando(cmdBase + ' ' + vel());
        return enviarComando(cmdBase);
      };
      btn.addEventListener('click', (e) => { if (!mantener) { e.preventDefault(); ejecutar(); } });
      if (mantener) {
        btn.addEventListener('pointerdown', (e) => { e.preventDefault(); ejecutar(); });
        btn.addEventListener('pointerup', (e) => { e.preventDefault(); enviarComando('parar'); });
        btn.addEventListener('pointerleave', () => { /* no parar agresivo al salir */ });
        btn.addEventListener('pointercancel', () => enviarComando('parar'));
      }
    });

    // seguridad: si se suelta fuera de un botón de mantener
    window.addEventListener('pointerup', () => {
      // solo se para si el joystick no está activo; el joystick gestiona su propio stop
      if (!joyActivo) {
        // no enviar parar constantemente; los botones mantener ya lo envían en pointerup
      }
    });

    document.querySelectorAll('[data-modo]').forEach((btn) => {
      btn.addEventListener('click', () => enviarComando('modo ' + btn.getAttribute('data-modo')));
    });

    if (ui.btnMelodia) ui.btnMelodia.addEventListener('click', () => enviarComando('tono 440 300'));
    if (ui.btnScanRapido) ui.btnScanRapido.addEventListener('click', () => enviarComando('wifi scan'));
  }

  // -------------------- Joystick --------------------
  let joyActivo = false;
  let joyPointerId = null;
  let joyUltimoEnvio = 0;
  let joyUltimaAccion = 'parar';

  function prepararJoystick() {
    if (!ui.joy || !ui.joyKnob) return;
    const centro = () => {
      ui.joyKnob.style.transform = 'translate(-50%, -50%)';
      ui.joyKnob.style.left = '50%';
      ui.joyKnob.style.top = '50%';
      ui.joyX.textContent = '0'; ui.joyY.textContent = '0'; ui.joyAccion.textContent = 'parado';
    };

    const mover = (clientX, clientY) => {
      const rect = ui.joy.getBoundingClientRect();
      const cx = rect.left + rect.width / 2;
      const cy = rect.top + rect.height / 2;
      const maxR = rect.width / 2 - 42;
      let dx = clientX - cx;
      let dy = clientY - cy;
      const dist = Math.hypot(dx, dy);
      if (dist > maxR) { dx = dx / dist * maxR; dy = dy / dist * maxR; }
      const nx = dx / maxR; // -1..1
      const ny = -dy / maxR; // arriba positivo
      ui.joyKnob.style.left = (50 + (dx / rect.width) * 100) + '%';
      ui.joyKnob.style.top = (50 + (dy / rect.height) * 100) + '%';
      ui.joyKnob.style.transform = 'translate(-50%, -50%)';
      ui.joyX.textContent = nx.toFixed(2);
      ui.joyY.textContent = ny.toFixed(2);

      const zonaMuerta = 0.28;
      let accion = 'parar';
      let cmd = 'parar';
      if (Math.abs(nx) < zonaMuerta && Math.abs(ny) < zonaMuerta) {
        accion = 'parado'; cmd = 'parar';
      } else if (Math.abs(ny) >= Math.abs(nx)) {
        const v = Math.round(Math.abs(ny) * vel());
        if (ny > 0) { accion = 'avanzar ' + v; cmd = 'avanzar ' + Math.max(20, v); }
        else { accion = 'retroceder ' + v; cmd = 'retroceder ' + Math.max(20, v); }
      } else {
        const v = Math.round(Math.abs(nx) * vel());
        if (nx > 0) { accion = 'girar derecha ' + v; cmd = 'girar derecha ' + Math.max(20, v); }
        else { accion = 'girar izquierda ' + v; cmd = 'girar izquierda ' + Math.max(20, v); }
      }
      ui.joyAccion.textContent = accion;

      const ahora = Date.now();
      // throttling: no inundar; enviar si cambia acción o cada 220ms
      if (cmd !== joyUltimaAccion || (ahora - joyUltimoEnvio) > 220) {
        const cambio = cmd !== joyUltimaAccion;
        joyUltimoEnvio = ahora;
        joyUltimaAccion = cmd;
        // en movimiento continuo logueamos solo los cambios para no saturar consola
        enviarComando(cmd, { silencioso: !cambio && cmd !== 'parar' });
      }
    };

    const soltar = () => {
      if (!joyActivo) return;
      joyActivo = false;
      joyPointerId = null;
      centro();
      joyUltimaAccion = 'parar';
      enviarComando('parar');
    };

    ui.joy.addEventListener('pointerdown', (e) => {
      joyActivo = true; joyPointerId = e.pointerId; ui.joy.setPointerCapture(e.pointerId); mover(e.clientX, e.clientY);
    });
    ui.joy.addEventListener('pointermove', (e) => { if (joyActivo && e.pointerId === joyPointerId) mover(e.clientX, e.clientY); });
    ui.joy.addEventListener('pointerup', soltar);
    ui.joy.addEventListener('pointercancel', soltar);
    ui.joy.addEventListener('pointerleave', (e) => { if (joyActivo && e.pointerId === joyPointerId) soltar(); });
    centro();
  }

  // -------------------- Consola --------------------
  function prepararConsola() {
    ui.btnEnviar.addEventListener('click', () => { enviarComando(ui.comando.value); ui.comando.value = ''; ui.comando.focus(); });
    ui.comando.addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); ui.btnEnviar.click(); } });
    if (ui.btnLimpiarConsola) ui.btnLimpiarConsola.addEventListener('click', () => { ui.consola.textContent = ''; log('Consola limpiada.'); });
  }

  // -------------------- Editor de prácticas --------------------
  function prepararEditor() {
    const cargar = () => {
      const opt = ui.plantilla.options[ui.plantilla.selectedIndex];
      ui.editor.value = (opt && opt.dataset.codigo) ? opt.dataset.codigo : '';
    };
    ui.plantilla.addEventListener('change', cargar);
    cargar();

    ui.btnEjecutar.addEventListener('click', async () => {
      const lineas = ui.editor.value.split(/\r?\n/);
      const comandos = lineas.map(l => l.trim()).filter(l => l && !l.startsWith('#'));
      if (!comandos.length) { log('No hay comandos para ejecutar (las líneas con # son comentarios).', 'err'); return; }
      if (!modoConexion) { log('Conecta con el robot antes de ejecutar la práctica.', 'err'); return; }
      log('--- Ejecutando práctica (' + comandos.length + ' comandos) ---');
      for (const cmd of comandos) {
        await enviarComando(cmd);
        await new Promise(r => setTimeout(r, 250));
      }
      log('--- Práctica enviada ---');
    });

    ui.btnDescargar.addEventListener('click', () => {
      const nombre = 'practica-' + (ui.plantilla.value || 'robot') + '.txt';
      const blob = new Blob([ui.editor.value], { type: 'text/plain;charset=utf-8' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob); a.download = nombre; a.click();
      URL.revokeObjectURL(a.href);
      log('Práctica descargada como ' + nombre);
    });

    if (ui.btnCopiar) ui.btnCopiar.addEventListener('click', async () => {
      try { await navigator.clipboard.writeText(ui.editor.value); log('Práctica copiada al portapapeles.'); }
      catch (_) { log('No se pudo copiar (permiso del navegador).', 'err'); }
    });
  }

  // -------------------- Config WiFi / BT --------------------
  function prepararConfig() {
    ui.btnWifiCfg.addEventListener('click', async () => {
      const ssid = ui.cfgSsid.value.trim();
      const pass = ui.cfgPass.value;
      if (!ssid) { log('Escribe el nombre (SSID) de la red WiFi.', 'err'); return; }
      if (!modoConexion) { log('Conecta con el robot primero (USB o AP del robot).', 'err'); return; }
      log('Enviando configuración WiFi. El robot se reiniciará y se conectará a "' + ssid + '".');
      await enviarComando('wifi connect ' + ssid + ' ' + pass);
      log('Si estaba en AP, reconecta tu PC a la red "' + ssid + '" y luego conecta por la nueva IP.');
    });

    ui.btnBtCfg.addEventListener('click', async () => {
      const nombre = ui.cfgBt.value.trim();
      if (!nombre) { log('Escribe un nombre Bluetooth.', 'err'); return; }
      if (!modoConexion) { log('Conecta con el robot primero.', 'err'); return; }
      log('Cambiando nombre Bluetooth a "' + nombre + '". El robot se reiniciará.');
      await enviarComando('bt nombre ' + nombre);
    });
  }

  // -------------------- OTA --------------------
  function prepararOta() {
    ui.btnOta.addEventListener('click', () => {
      const fichero = ui.ficheroBin.files && ui.ficheroBin.files[0];
      if (!fichero) { log('Selecciona un archivo .bin compilado (Arduino IDE > Sketch > Exportar binario).', 'err'); return; }
      if (!fichero.name.toLowerCase().endsWith('.bin')) { log('El archivo debe ser .bin', 'err'); return; }
      if (modoConexion !== 'wifi' || !baseUrl) { log('La actualización OTA requiere conexión WiFi con el robot.', 'err'); return; }
      if (!confirm('Se va a subir "' + fichero.name + '" a ' + baseUrl + '. El robot se reiniciará. ¿Continuar?')) return;

      const form = new FormData();
      form.append('update', fichero, fichero.name);
      const xhr = new XMLHttpRequest();
      xhr.open('POST', baseUrl + '/update', true);
      xhr.upload.onprogress = (e) => {
        if (e.lengthComputable) {
          const pct = Math.round((e.loaded / e.total) * 100);
          ui.progresoOta.style.width = pct + '%';
          ui.progresoOta.textContent = pct + '%';
          ui.otaEstado.textContent = 'Subiendo... ' + pct + '%';
        }
      };
      xhr.onload = () => {
        if (xhr.status >= 200 && xhr.status < 300) {
          ui.progresoOta.style.width = '100%';
          ui.progresoOta.textContent = '100%';
          ui.otaEstado.textContent = 'OTA completada. El robot se está reiniciando...';
          log('OTA completada: ' + xhr.responseText + '. El robot se está reiniciando...');
          setEstado('Reiniciando tras OTA...', false);
          pararTelemetria();
        } else {
          ui.otaEstado.textContent = 'Error en OTA.';
          log('Error OTA (' + xhr.status + '): ' + xhr.responseText, 'err');
        }
      };
      xhr.onerror = () => { ui.otaEstado.textContent = 'Error de red durante la OTA.'; log('Error de red durante la OTA.', 'err'); };
      log('Subiendo firmware ' + fichero.name + ' (' + Math.round(fichero.size / 1024) + ' KB) ...');
      ui.progresoOta.style.width = '0%'; ui.progresoOta.textContent = '';
      ui.otaEstado.textContent = 'Subiendo firmware...';
      xhr.send(form);
    });
  }

  // -------------------- Mando Xbox / Gamepad (Gamepad API) --------------------
  let gpIndex = null;
  let gpUltimoEnvio = 0;
  let gpUltimaAccion = 'parar';
  let gpActivo = false;
  let gpLoopId = null;

  function gpSetEstado(texto, ok) {
    const el = document.getElementById('gpEstado');
    if (!el) return;
    el.textContent = texto;
    el.style.color = ok ? '#7ee787' : '';
    el.style.borderColor = ok ? 'rgba(46,230,166,.35)' : '';
  }
  function gpSet(id, val){ const el=document.getElementById(id); if(el) el.textContent=val; }

  function leerGamepad() {
    const pads = navigator.getGamepads ? navigator.getGamepads() : [];
    if (gpIndex !== null && pads[gpIndex]) return pads[gpIndex];
    // fallback: primer gamepad conectado
    for (const p of pads) { if (p) { gpIndex = p.index; return p; } }
    return null;
  }

  function gpBoton(gp, idx) {
    const b = gp.buttons && gp.buttons[idx];
    if (!b) return false;
    return typeof b === 'object' ? !!b.pressed : !!b;
  }
  function gpEje(gp, idx) {
    const v = gp.axes && gp.axes[idx];
    return typeof v === 'number' ? v : 0;
  }

  function aplicarDeadzone(v, dz) {
    if (Math.abs(v) < dz) return 0;
    const s = v > 0 ? 1 : -1;
    return s * ((Math.abs(v) - dz) / (1 - dz));
  }

  function procesarGamepad() {
    gpLoopId = requestAnimationFrame(procesarGamepad);
    const gp = leerGamepad();
    if (!gp) {
      gpActivo = false;
      return;
    }
    gpSet('gpNombre', (gp.id || 'Gamepad').slice(0, 42));

    // ejes: stick izquierdo
    let x = aplicarDeadzone(gpEje(gp, 0), 0.22);
    let y = aplicarDeadzone(gpEje(gp, 1), 0.22); // arriba suele ser -1
    // D-pad (botones 12-15) como alternativa
    const up = gpBoton(gp, 12);
    const down = gpBoton(gp, 13);
    const left = gpBoton(gp, 14);
    const right = gpBoton(gp, 15);
    if (up || down || left || right) {
      x = (right ? 1 : 0) - (left ? 1 : 0);
      y = (down ? 1 : 0) - (up ? 1 : 0); // down positivo => retroceder
    }

    // botones
    const btnA = gpBoton(gp, 0); // parar
    const btnB = gpBoton(gp, 1); // tono
    const btnX = gpBoton(gp, 2); // LED azul
    const btnY = gpBoton(gp, 3); // LED verde
    const lb = gpBoton(gp, 4);
    const rb = gpBoton(gp, 5);
    const rt = typeof gp.buttons[7] === 'object' ? gp.buttons[7].value : (gpBoton(gp,7)?1:0);

    // ajustes velocidad con LB/RB
    if (rb || lb) {
      const ahoraBtn = Date.now();
      if (!procesarGamepad._lastBtn || (ahoraBtn - procesarGamepad._lastBtn) > 220) {
        const v = Number(ui.velocidad.value);
        const nuevo = Math.max(Number(ui.velocidad.min||10), Math.min(Number(ui.velocidad.max||100), v + (rb?5:-5)));
        ui.velocidad.value = String(nuevo);
        ui.velValor.textContent = String(nuevo);
        procesarGamepad._lastBtn = ahoraBtn;
      }
    }

    const velBase = vel();
    const velEff = Math.round(Math.min(100, velBase + (rt * 25)));
    gpSet('gpStick', x.toFixed(2) + ' / ' + (-y).toFixed(2));

    // acciones por boton (discretas)
    const ahora = Date.now();
    if (btnA) {
      gpSet('gpAccion', 'PARAR (A)');
      if (gpUltimaAccion !== 'parar' || (ahora - gpUltimoEnvio) > 300) {
        gpUltimaAccion = 'parar'; gpUltimoEnvio = ahora; gpActivo = true;
        enviarComando('parar');
      }
      return;
    }
    if (btnB && (!procesarGamepad._lastB || (ahora - procesarGamepad._lastB) > 500)) {
      procesarGamepad._lastB = ahora; enviarComando('tono 660 180'); gpSet('gpAccion','tono (B)');
      return;
    }
    if (btnX && (!procesarGamepad._lastX || (ahora - procesarGamepad._lastX) > 500)) {
      procesarGamepad._lastX = ahora; enviarComando('led 0 0 255'); gpSet('gpAccion','LED azul (X)');
      return;
    }
    if (btnY && (!procesarGamepad._lastY || (ahora - procesarGamepad._lastY) > 500)) {
      procesarGamepad._lastY = ahora; enviarComando('led 0 255 0'); gpSet('gpAccion','LED verde (Y)');
      return;
    }

    // movimiento por stick/dpad (y: -1 arriba = avanzar)
    let accion = 'parado';
    let cmd = 'parar';
    const ny = -y; // arriba positivo
    const nx = x;
    const zona = 0.18;
    if (Math.abs(nx) < zona && Math.abs(ny) < zona) {
      accion = 'parado'; cmd = 'parar';
    } else if (Math.abs(ny) >= Math.abs(nx)) {
      const v = Math.max(20, Math.round(Math.abs(ny) * velEff));
      if (ny > 0) { accion = 'avanzar ' + v; cmd = 'avanzar ' + v; }
      else { accion = 'retroceder ' + v; cmd = 'retroceder ' + v; }
    } else {
      const v = Math.max(20, Math.round(Math.abs(nx) * velEff));
      if (nx > 0) { accion = 'girar derecha ' + v; cmd = 'girar derecha ' + v; }
      else { accion = 'girar izquierda ' + v; cmd = 'girar izquierda ' + v; }
    }
    gpSet('gpAccion', accion);

    if (cmd === 'parar') {
      if (gpActivo && gpUltimaAccion !== 'parar') {
        gpUltimaAccion = 'parar'; gpUltimoEnvio = ahora; gpActivo = false;
        enviarComando('parar');
      }
      return;
    }

    if (cmd !== gpUltimaAccion || (ahora - gpUltimoEnvio) > 220) {
      const cambio = cmd !== gpUltimaAccion;
      gpUltimaAccion = cmd;
      gpUltimoEnvio = ahora;
      gpActivo = true;
      enviarComando(cmd, { silencioso: !cambio });
    }
  }

  function iniciarGamepad() {
    if (!('getGamepads' in navigator)) {
      gpSetEstado('NO SOPORTADO', false);
      gpSet('gpNombre', 'Navegador sin Gamepad API');
      return;
    }
    window.addEventListener('gamepadconnected', (e) => {
      gpIndex = e.gamepad.index;
      gpSetEstado('CONECTADO', true);
      gpSet('gpNombre', (e.gamepad.id || 'Mando').slice(0, 42));
      log('Mando detectado: ' + e.gamepad.id);
      if (!gpLoopId) gpLoopId = requestAnimationFrame(procesarGamepad);
    });
    window.addEventListener('gamepaddisconnected', (e) => {
      if (gpIndex === e.gamepad.index) gpIndex = null;
      gpSetEstado('DESCONECTADO', false);
      gpSet('gpNombre', '--');
      gpSet('gpAccion', 'parado');
      gpSet('gpStick', '0 / 0');
      if (gpActivo) { gpActivo = false; gpUltimaAccion = 'parar'; enviarComando('parar'); }
      log('Mando desconectado.');
    });
    // si ya hay uno conectado
    const pads = navigator.getGamepads ? navigator.getGamepads() : [];
    for (const p of pads) {
      if (p) { gpIndex = p.index; gpSetEstado('CONECTADO', true); gpSet('gpNombre', (p.id||'Mando').slice(0,42)); break; }
    }
    if (!gpLoopId) gpLoopId = requestAnimationFrame(procesarGamepad);
  }

  // -------------------- Init --------------------
  function iniciar() {
    aplicarConfig();
    prepararTabs();
    prepararControles();
    prepararJoystick();
    iniciarGamepad();
    prepararConsola();
    prepararEditor();
    prepararConfig();
    prepararOta();
    dibujarGrafica();

    ui.btnWifi.addEventListener('click', conectarWifi);
    ui.btnSerie.addEventListener('click', conectarSerie);
    ui.btnDesconectar.addEventListener('click', desconectar);
    ui.ipRobot.addEventListener('keydown', (e) => { if (e.key === 'Enter') conectarWifi(); });

    // Si se sirve desde el propio robot, usar su host
    if (location.protocol.startsWith('http') && location.hostname && location.hostname !== 'localhost' && location.hostname !== '127.0.0.1') {
      ui.ipRobot.value = location.host;
    }

    log('CyberLab listo. ' + (CFG.profesor || ''));
    log('IMPORTANTE: Primero conecta el robot por USB (cable de datos) para la configuracion inicial.');
    log('Luego puedes conectar por WiFi (IP del robot) o seguir por USB (Chrome/Edge).');
    log('Si el robot esta en modo AP: conecta su WiFi y usa 192.168.4.1');
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', iniciar); else iniciar();
})();
