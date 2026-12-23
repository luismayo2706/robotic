"""CLI profesional para CyberLab MBot2 Pro.

Ejemplos:
  python run_cli.py --host 192.168.4.1 estado
  python run_cli.py --host 192.168.4.1 modo linea
  python run_cli.py --host 192.168.4.1 interactivo
  python run_cli.py --port COM3 --baud 115200 estado
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from typing import List

from .config import load_config
from .robot_client import RobotClient, RobotError


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="cyberlab-cli", description="CyberLab MBot2 Pro - CLI")
    p.add_argument("--host", help="IP/host del robot (WiFi). Ej: 192.168.4.1", default=None)
    p.add_argument("--port", help="Puerto serie (USB). Ej: COM3", default=None)
    p.add_argument("--baud", type=int, default=None, help="Baudios serie (default: config)")
    p.add_argument("--config", default=None, help="Ruta a config.json")
    p.add_argument("--json", action="store_true", help="Salida JSON cuando sea posible")
    p.add_argument("command", nargs=argparse.REMAINDER, help="Comando a enviar (o 'interactivo')")
    return p


def print_state(state: dict, as_json: bool) -> None:
    if as_json:
        print(json.dumps(state, ensure_ascii=False, indent=2))
        return
    if not state:
        print("(sin datos)")
        return
    # salida legible
    order = ["robot", "modo", "wifi", "ip", "ipSta", "rssi", "bateria", "distancia", "linea", "uptime"]
    shown = set()
    for k in order:
        if k in state:
            print(f"{k:>12}: {state[k]}")
            shown.add(k)
    for k, v in state.items():
        if k not in shown:
            print(f"{k:>12}: {v}")


def interactive(client: RobotClient) -> int:
    print("CyberLab CLI interactivo. Escribe comandos ('ayuda', 'estado', 'parar'). 'salir' para terminar.")
    while True:
        try:
            line = input("cyberlab> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not line:
            continue
        if line.lower() in {"salir", "exit", "quit"}:
            return 0
        try:
            if line.lower() == "estado":
                print_state(client.state(), as_json=False)
            else:
                resp = client.command(line)
                if resp:
                    print(resp)
        except RobotError as e:
            print(f"[error] {e}")
        except Exception as e:
            print(f"[error] {e}")


def main(argv: List[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    cfg = load_config(args.config)
    host = args.host or cfg.get("robotHostPorDefecto")
    port = args.port
    baud = args.baud or int(cfg.get("serialBaudRate", 115200))
    cmd_parts = list(args.command or [])
    # argparse REMAINDER may keep a leading '--'
    if cmd_parts and cmd_parts[0] == "--":
        cmd_parts = cmd_parts[1:]
    command = " ".join(cmd_parts).strip()

    if not port and not host:
        print("Debes indicar --host <ip> o --port <COM>.", file=sys.stderr)
        return 2

    client = RobotClient()
    try:
        if port:
            print(f"Conectando por USB a {port} @ {baud}...")
            print(client.connect_serial(port, baud))
        else:
            print(f"Conectando por WiFi a {host}...")
            st = client.connect_wifi(host)
            print("Conectado. Estado inicial:")
            print_state(st, as_json=args.json)

        if not command or command.lower() == "interactivo":
            return interactive(client)

        if command.lower() == "estado":
            print_state(client.state(), as_json=args.json)
        elif command.lower() == "monitor":
            # monitor simple de telemetria
            print("Monitor de telemetria (Ctrl+C para salir)")
            try:
                while True:
                    st = client.state()
                    if args.json:
                        print(json.dumps(st, ensure_ascii=False))
                    else:
                        dist = st.get("distancia")
                        linea = st.get("linea")
                        print(f"modo={st.get('modo')} bat={st.get('bateria')}% dist={dist} linea={linea} wifi={st.get('wifi')}")
                    time.sleep(max(0.5, int(cfg.get("telemetriaMs", 1500)) / 1000.0))
            except KeyboardInterrupt:
                print("\nMonitor detenido.")
        else:
            resp = client.command(command)
            if resp:
                # si parece JSON y pidieron json, formatear
                if args.json:
                    try:
                        print(json.dumps(json.loads(resp), ensure_ascii=False, indent=2))
                    except Exception:
                        print(resp)
                else:
                    print(resp)
        return 0
    except RobotError as e:
        print(f"[error] {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print()
        return 130
    finally:
        try:
            client.disconnect()
        except Exception:
            pass


if __name__ == "__main__":
    raise SystemExit(main())
