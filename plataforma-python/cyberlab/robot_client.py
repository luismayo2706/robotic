"""Cliente de comunicacion con el robot CyberLab (WiFi HTTP / USB Serial).

Protocolo (compatible con firmware CyberLabMBot2):
- GET /api/estado            -> JSON de telemetria
- GET /api/cmd?c=<comando>   -> texto/JSON de respuesta
- POST /update (multipart)   -> OTA firmware (.bin)

Comandos (texto): estado, parar, avanzar <v>, retroceder <v>,
  girar izquierda|derecha <v>, led <r> <g> <b>, tono <hz> <ms>,
  modo manual|linea|obstaculos|luz|melodia|remoto,
  wifi scan|connect <ssid> <pass>|ap, bt nombre <nombre>, reiniciar, ayuda.
"""
from __future__ import annotations

import json
import threading
import time
from dataclasses import dataclass
from typing import Any, Callable, Dict, Optional
from urllib import error, parse, request


class RobotError(Exception):
    pass


def _normalize_base(host: str) -> str:
    host = (host or "").strip()
    if not host:
        return ""
    if not host.startswith(("http://", "https://")):
        host = "http://" + host
    return host.rstrip("/")


@dataclass
class Telemetry:
    raw: Dict[str, Any]
    ts: float

    def get(self, key: str, default: Any = None) -> Any:
        return self.raw.get(key, default)


class BaseTransport:
    name = "base"

    def connect(self) -> None:  # pragma: no cover - interface
        raise NotImplementedError

    def close(self) -> None:
        pass

    def send_command(self, cmd: str, timeout: float = 5.0) -> str:
        raise NotImplementedError

    def get_state(self, timeout: float = 5.0) -> Dict[str, Any]:
        raise NotImplementedError


class WifiTransport(BaseTransport):
    name = "wifi"

    def __init__(self, host: str):
        self.base_url = _normalize_base(host)
        if not self.base_url:
            raise RobotError("Host/IP vacio.")

    def connect(self) -> None:
        # Validar alcanzando /api/estado
        self.get_state(timeout=4.0)

    def _get(self, path: str, timeout: float) -> str:
        url = self.base_url + path
        req = request.Request(url, headers={"Accept": "*/*", "User-Agent": "CyberLabPython/1.0"})
        try:
            with request.urlopen(req, timeout=timeout) as resp:
                charset = resp.headers.get_content_charset() or "utf-8"
                return resp.read().decode(charset, errors="replace")
        except error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            raise RobotError(f"HTTP {e.code} en {url}: {body[:200]}") from e
        except Exception as e:
            raise RobotError(f"No se pudo conectar a {url}: {e}") from e

    def send_command(self, cmd: str, timeout: float = 5.0) -> str:
        cmd = (cmd or "").strip()
        if not cmd:
            raise RobotError("Comando vacio.")
        return self._get("/api/cmd?c=" + parse.quote(cmd, safe=""), timeout=timeout)

    def get_state(self, timeout: float = 5.0) -> Dict[str, Any]:
        text = self._get("/api/estado", timeout=timeout)
        try:
            data = json.loads(text)
            if isinstance(data, dict):
                return data
        except Exception:
            pass
        # Algunos firmwares pueden responder texto; lo envolvemos.
        return {"raw": text}


class SerialTransport(BaseTransport):
    name = "serial"

    def __init__(self, port: str, baudrate: int = 115200):
        self.port = port
        self.baudrate = baudrate
        self._ser = None
        self._lock = threading.Lock()
        self._buffer = ""
        self._listener: Optional[Callable[[str], None]] = None
        self._reader_thread: Optional[threading.Thread] = None
        self._running = False

    def connect(self) -> None:
        try:
            import serial  # type: ignore
        except Exception as e:
            raise RobotError(
                "pyserial no esta instalado. Instala con: pip install pyserial"
            ) from e
        try:
            self._ser = serial.Serial(self.port, self.baudrate, timeout=0.2)
        except Exception as e:
            raise RobotError(f"No se pudo abrir el puerto {self.port}: {e}") from e
        self._running = True
        self._reader_thread = threading.Thread(target=self._reader_loop, daemon=True)
        self._reader_thread.start()
        time.sleep(0.3)  # dejar que el puerto estabilice

    def close(self) -> None:
        self._running = False
        ser = self._ser
        self._ser = None
        if ser:
            try:
                ser.close()
            except Exception:
                pass

    def set_listener(self, fn: Optional[Callable[[str], None]]) -> None:
        self._listener = fn

    def _reader_loop(self) -> None:
        while self._running and self._ser:
            try:
                chunk = self._ser.read(256)
            except Exception:
                break
            if not chunk:
                continue
            try:
                text = chunk.decode("utf-8", errors="replace")
            except Exception:
                continue
            with self._lock:
                self._buffer += text
                lines = []
                while "\n" in self._buffer:
                    line, self._buffer = self._buffer.split("\n", 1)
                    line = line.strip("\r").strip()
                    if line:
                        lines.append(line)
            for line in lines:
                if self._listener:
                    try:
                        self._listener(line)
                    except Exception:
                        pass

    def send_command(self, cmd: str, timeout: float = 5.0) -> str:
        if not self._ser:
            raise RobotError("Puerto serie no abierto.")
        cmd = (cmd or "").strip()
        if not cmd:
            raise RobotError("Comando vacio.")
        payload = (cmd + "\n").encode("utf-8")
        # limpiar buffer previo para asociar respuesta
        with self._lock:
            self._buffer = ""
        try:
            self._ser.write(payload)
            self._ser.flush()
        except Exception as e:
            raise RobotError(f"Error escribiendo en serie: {e}") from e

        # recoger respuesta por una ventana corta (el firmware responde por linea)
        deadline = time.time() + max(0.2, timeout)
        collected: list[str] = []
        while time.time() < deadline:
            time.sleep(0.05)
            with self._lock:
                if "\n" in self._buffer:
                    while "\n" in self._buffer:
                        line, self._buffer = self._buffer.split("\n", 1)
                        line = line.strip("\r").strip()
                        if line:
                            collected.append(line)
                    # si ya recibimos algo, damos un pequeno margen para lineas extra
                    if collected:
                        time.sleep(0.05)
                        with self._lock:
                            while "\n" in self._buffer:
                                line, self._buffer = self._buffer.split("\n", 1)
                                line = line.strip("\r").strip()
                                if line:
                                    collected.append(line)
                        break
        return "\n".join(collected) if collected else "(sin respuesta visible; verifica el puerto/baudios)"

    def get_state(self, timeout: float = 5.0) -> Dict[str, Any]:
        resp = self.send_command("estado", timeout=timeout)
        # puede venir como una o varias lineas; buscamos JSON
        for line in reversed(resp.splitlines()):
            line = line.strip()
            if line.startswith("{") and line.endswith("}"):
                try:
                    obj = json.loads(line)
                    if isinstance(obj, dict):
                        return obj
                except Exception:
                    continue
        return {"raw": resp}


class RobotClient:
    """Fachada de alto nivel usada por GUI/CLI."""

    def __init__(self) -> None:
        self.transport: Optional[BaseTransport] = None
        self.lock = threading.Lock()

    @property
    def connected(self) -> bool:
        return self.transport is not None

    @property
    def mode(self) -> str:
        return self.transport.name if self.transport else "desconectado"

    def connect_wifi(self, host: str) -> Dict[str, Any]:
        t = WifiTransport(host)
        t.connect()
        state = t.get_state()
        with self.lock:
            old = self.transport
            self.transport = t
        if old:
            try:
                old.close()
            except Exception:
                pass
        return state

    def connect_serial(self, port: str, baudrate: int = 115200) -> str:
        t = SerialTransport(port, baudrate)
        t.connect()
        with self.lock:
            old = self.transport
            self.transport = t
        if old:
            try:
                old.close()
            except Exception:
                pass
        return f"Conectado a {port} @ {baudrate}"

    def disconnect(self) -> None:
        with self.lock:
            t = self.transport
            self.transport = None
        if t:
            t.close()

    def command(self, cmd: str, timeout: float = 5.0) -> str:
        with self.lock:
            t = self.transport
        if not t:
            raise RobotError("No hay conexion. Conecta por WiFi o USB primero.")
        return t.send_command(cmd, timeout=timeout)

    def state(self, timeout: float = 5.0) -> Dict[str, Any]:
        with self.lock:
            t = self.transport
        if not t:
            raise RobotError("No hay conexion. Conecta por WiFi o USB primero.")
        return t.get_state(timeout=timeout)

    # Helpers de alto nivel
    def stop(self) -> str:
        return self.command("parar")

    def forward(self, speed: int) -> str:
        return self.command(f"avanzar {int(speed)}")

    def backward(self, speed: int) -> str:
        return self.command(f"retroceder {int(speed)}")

    def turn_left(self, speed: int) -> str:
        return self.command(f"girar izquierda {int(speed)}")

    def turn_right(self, speed: int) -> str:
        return self.command(f"girar derecha {int(speed)}")

    def set_mode(self, mode: str) -> str:
        return self.command(f"modo {mode}")

    def led(self, r: int, g: int, b: int) -> str:
        return self.command(f"led {int(r)} {int(g)} {int(b)}")

    def tone(self, hz: int, ms: int) -> str:
        return self.command(f"tono {int(hz)} {int(ms)}")


def upload_ota(host: str, bin_path: str, timeout: float = 120.0,
               progress_cb: Optional[Callable[[int, int], None]] = None) -> str:
    """Sube firmware .bin al endpoint /update (WiFi). Sin dependencias externas."""
    from pathlib import Path

    base = _normalize_base(host)
    if not base:
        raise RobotError("Host/IP vacio.")
    path = Path(bin_path)
    data = path.read_bytes()
    boundary = "----CyberLabBoundary" + str(int(time.time() * 1000))
    body = bytearray()
    body.extend(f"--{boundary}\r\n".encode())
    body.extend(
        f'Content-Disposition: form-data; name="update"; filename="{path.name}"\r\n'.encode()
    )
    body.extend(b"Content-Type: application/octet-stream\r\n\r\n")
    body.extend(data)
    body.extend(f"\r\n--{boundary}--\r\n".encode())
    payload = bytes(body)

    req = request.Request(
        base + "/update",
        data=payload,
        headers={
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "Content-Length": str(len(payload)),
            "User-Agent": "CyberLabPython/1.0",
        },
        method="POST",
    )
    if progress_cb:
        progress_cb(0, len(payload))
    try:
        with request.urlopen(req, timeout=timeout) as resp:
            result = resp.read().decode("utf-8", errors="replace")
        if progress_cb:
            progress_cb(len(payload), len(payload))
        return result
    except error.HTTPError as e:
        body_err = e.read().decode("utf-8", errors="replace")
        raise RobotError(f"HTTP {e.code} en OTA: {body_err[:200]}") from e
    except Exception as e:
        raise RobotError(f"Error subiendo OTA: {e}") from e
