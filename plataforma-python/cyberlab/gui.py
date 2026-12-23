"""GUI profesional (Tkinter) para CyberLab MBot2 Pro.

- Conexion WiFi (HTTP) o USB serie (pyserial opcional)
- Telemetria en vivo
- Control manual, modos, actuadores
- Consola de comandos
- Practicas (plantillas configurables)
- OTA (subida de .bin por WiFi)

Sin dependencias externas obligatorias (tkinter + stdlib).
"""
from __future__ import annotations

import json
import os
import queue
import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Any, Dict, List

from .config import load_config
from .robot_client import RobotClient, RobotError, upload_ota


# Identidad visual premium (grafito profundo + esmeralda/cian + acentos dorados)
DARK_BG = "#070c14"
DARK_PANEL = "#111b2a"
DARK_PANEL2 = "#162235"
DARK_BORDER = "#24344a"
DARK_FG = "#eef4fa"
MUTED = "#95a9bf"
ACCENT = "#2ee6a6"
ACCENT2 = "#58b7ff"
GOLD = "#f2c46d"
DANGER = "#ff6f7d"
WARN = "#ffcc66"
MONO = ("Consolas", 10)
MONO_SM = ("Consolas", 9)
SANS = ("Segoe UI", 10)
SANS_B = ("Segoe UI", 10, "bold")
SANS_H = ("Segoe UI", 13, "bold")
SANS_TITLE = ("Segoe UI", 19, "bold")


class CyberLabApp(tk.Tk):
    def __init__(self, config_path: str | None = None):
        super().__init__()
        self.cfg = load_config(config_path)
        self.client = RobotClient()
        self.uiq: queue.Queue = queue.Queue()
        self.telemetry_running = False
        self._last_state: Dict[str, Any] = {}
        self._session_start = time.time()
        self.stats: Dict[str, Any] = {
            "cmds": 0,
            "errors": 0,
            "telemetry_reads": 0,
            "modes": {"manual": 0, "linea": 0, "obstaculos": 0, "luz": 0, "melodia": 0, "remoto": 0},
            "dist_hist": [],
            "conn_wifi": 0,
            "conn_serial": 0,
        }

        self.title(f"{self.cfg.get('labNombre', 'CyberLab')} - Plataforma Python")
        self.geometry("1360x860")
        self.minsize(1180, 740)
        self.configure(bg=DARK_BG)
        self._set_app_icon()

        self._setup_style()
        self._build_ui()
        self._poll_ui_queue()
        self._log(f"Listo. {self.cfg.get('profesor', '')}")
        self._log("IMPORTANTE: Para la primera configuracion, conecta el robot por USB.")
        self._log("Luego puedes usar WiFi (IP del robot) o seguir por USB (puerto serie).")
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # ---------------- Style / UI ----------------
    def _setup_style(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure(".", background=DARK_BG, foreground=DARK_FG, fieldbackground=DARK_PANEL2, font=SANS)
        style.configure("TFrame", background=DARK_BG)
        style.configure("Panel.TFrame", background=DARK_PANEL)
        style.configure("TLabel", background=DARK_BG, foreground=DARK_FG, font=SANS)
        style.configure("Panel.TLabel", background=DARK_PANEL, foreground=DARK_FG, font=SANS)
        style.configure("Muted.TLabel", background=DARK_PANEL, foreground=MUTED, font=SANS)
        style.configure("Title.TLabel", background=DARK_BG, foreground=DARK_FG, font=SANS_TITLE)
        style.configure("Sub.TLabel", background=DARK_BG, foreground=MUTED, font=SANS)
        style.configure("H.TLabel", background=DARK_PANEL, foreground=DARK_FG, font=SANS_H)
        style.configure("Card.TLabel", background=DARK_PANEL2, foreground=MUTED, font=("Segoe UI", 9))
        style.configure("CardVal.TLabel", background=DARK_PANEL2, foreground=DARK_FG, font=("Consolas", 13, "bold"))
        style.configure("TButton", background=DARK_PANEL2, foreground=DARK_FG, padding=6)
        style.map("TButton", background=[("active", "#243145")])
        style.configure("Accent.TButton", background="#0f3d35", foreground=ACCENT, padding=6)
        style.map("Accent.TButton", background=[("active", "#145248")])
        style.configure("Danger.TButton", background="#3a1f24", foreground=DANGER, padding=6)
        style.map("Danger.TButton", background=[("active", "#4a252b")])
        style.configure("TNotebook", background=DARK_BG, borderwidth=0)
        style.configure("TNotebook.Tab", background=DARK_PANEL2, foreground=MUTED, padding=(12, 8))
        style.map("TNotebook.Tab", background=[("selected", DARK_PANEL)], foreground=[("selected", ACCENT)])
        style.configure("TEntry", fieldbackground="#0f1722", foreground=DARK_FG, insertcolor=DARK_FG)
        style.configure("TCombobox", fieldbackground="#0f1722", foreground=DARK_FG)
        style.configure("Horizontal.TScale", background=DARK_PANEL)

    def _set_app_icon(self) -> None:
        """Icono profesional de ventana (PNG generado, sin dependencias externas)."""
        try:
            candidates = []
            # desarrollo
            candidates.append(Path(__file__).resolve().parent.parent / "assets" / "icons" / "cyberlab_icon.png")
            # pyinstaller onefile (_MEIPASS)
            try:
                import sys
                if hasattr(sys, "_MEIPASS"):
                    candidates.append(Path(sys._MEIPASS) / "assets" / "icons" / "cyberlab_icon.png")
            except Exception:
                pass
            for png in candidates:
                if png.exists():
                    self._icon_img = tk.PhotoImage(file=str(png))
                    self.iconphoto(True, self._icon_img)
                    return
        except Exception:
            pass

    def _build_ui(self) -> None:
        # Header
        header = ttk.Frame(self, style="TFrame")
        header.pack(fill="x", padx=14, pady=(12, 6))
        left = ttk.Frame(header)
        left.pack(side="left", fill="x", expand=True)
        ttk.Label(left, text=self.cfg.get("labNombre", "CyberLab MBot2 Pro"), style="Title.TLabel").pack(anchor="w")
        meta = " · ".join([str(x) for x in [self.cfg.get("profesor"), self.cfg.get("materia"), self.cfg.get("centro")] if x])
        ttk.Label(left, text=self.cfg.get("labSubtitulo", ""), style="Sub.TLabel").pack(anchor="w")
        if meta:
            ttk.Label(left, text=meta, style="Sub.TLabel").pack(anchor="w")
        badge = tk.Label(left, text="  PREMIUM CONTROL SUITE  •  USB PRIMERO  •  WiFi/Serial  ",
                         bg="#13263a", fg=GOLD, font=("Segoe UI", 8, "bold"), padx=8, pady=3)
        badge.pack(anchor="w", pady=(6, 0))

        self.status_var = tk.StringVar(value="SIN CONEXION")
        self.status_lbl = tk.Label(header, textvariable=self.status_var, bg="#2a1f1f", fg=DANGER,
                                   font=("Consolas", 10, "bold"), padx=12, pady=8)
        self.status_lbl.pack(side="right", padx=6)

        # Connection bar
        conn = tk.Frame(self, bg=DARK_PANEL, highlightbackground=DARK_BORDER, highlightthickness=1)
        conn.pack(fill="x", padx=14, pady=6)
        tk.Label(conn, text="ROBOT (IP/HOST)", bg=DARK_PANEL, fg=MUTED, font=("Consolas", 9)).grid(row=0, column=0, sticky="w", padx=10, pady=(8, 0))
        tk.Label(conn, text="PUERTO SERIE (USB) - PRIMERA CONEXION", bg=DARK_PANEL, fg=ACCENT, font=("Consolas", 9, "bold")).grid(row=0, column=2, sticky="w", padx=10, pady=(8, 0))

        self.host_var = tk.StringVar(value=self.cfg.get("robotHostPorDefecto", "192.168.4.1"))
        self.host_entry = ttk.Entry(conn, textvariable=self.host_var, width=28)
        self.host_entry.grid(row=1, column=0, padx=10, pady=(2, 10), sticky="w")

        self.robot_combo = ttk.Combobox(conn, width=28, state="readonly")
        robots = self.cfg.get("robots") or []
        self.robot_combo["values"] = ["(robots guardados)"] + [f"{r.get('nombre','Robot')} :: {r.get('host','')}" for r in robots]
        self.robot_combo.current(0)
        self.robot_combo.grid(row=1, column=1, padx=4, pady=(2, 10), sticky="w")
        self.robot_combo.bind("<<ComboboxSelected>>", self._on_robot_selected)

        self.port_var = tk.StringVar(value="COM3")
        self.port_entry = ttk.Entry(conn, textvariable=self.port_var, width=16)
        self.port_entry.grid(row=1, column=2, padx=10, pady=(2, 10), sticky="w")

        btns = tk.Frame(conn, bg=DARK_PANEL)
        btns.grid(row=1, column=3, padx=10, pady=(2, 10), sticky="e")
        ttk.Button(btns, text="Conectar USB (recomendado)", style="Accent.TButton", command=self.connect_serial).pack(side="left", padx=3)
        ttk.Button(btns, text="Conectar WiFi", command=self.connect_wifi).pack(side="left", padx=3)
        ttk.Button(btns, text="Desconectar", style="Danger.TButton", command=self.disconnect).pack(side="left", padx=3)
        ttk.Button(btns, text="Actualizar estado", command=self.refresh_state).pack(side="left", padx=3)
        ttk.Button(btns, text="Ver arquitectura", command=self._open_architecture).pack(side="left", padx=3)
        conn.grid_columnconfigure(4, weight=1)

        notice = tk.Frame(self, bg="#112a25", highlightbackground=ACCENT, highlightthickness=1)
        notice.pack(fill="x", padx=14, pady=(0, 4))
        tk.Label(notice, text="  IMPORTANTE: Primero conecta el robot por USB (cable de datos) para la configuracion inicial. Luego ya puedes usar WiFi.  ",
                 bg="#112a25", fg=ACCENT, font=("Segoe UI", 9, "bold"), pady=6).pack(anchor="w")

        # Main notebook
        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=14, pady=(6, 12))

        self.tab_dashboard = tk.Frame(nb, bg=DARK_BG)
        self.tab_panel = tk.Frame(nb, bg=DARK_BG)
        self.tab_control = tk.Frame(nb, bg=DARK_BG)
        self.tab_console = tk.Frame(nb, bg=DARK_BG)
        self.tab_practicas = tk.Frame(nb, bg=DARK_BG)
        self.tab_config = tk.Frame(nb, bg=DARK_BG)
        nb.add(self.tab_dashboard, text="  Dashboard ejecutivo  ")
        nb.add(self.tab_panel, text="  Panel  ")
        nb.add(self.tab_control, text="  Control  ")
        nb.add(self.tab_console, text="  Consola  ")
        nb.add(self.tab_practicas, text="  Practicas  ")
        nb.add(self.tab_config, text="  Config y OTA  ")

        self._build_dashboard_tab()
        self._build_panel_tab()
        self._build_control_tab()
        self._build_console_tab()
        self._build_practicas_tab()
        self._build_config_tab()

    def _card(self, parent: tk.Frame, title: str, value: str, row: int, col: int) -> tk.StringVar:
        card = tk.Frame(parent, bg=DARK_PANEL2, highlightbackground=DARK_BORDER, highlightthickness=1)
        card.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")
        tk.Label(card, text=title.upper(), bg=DARK_PANEL2, fg=MUTED, font=("Consolas", 9)).pack(anchor="w", padx=10, pady=(10, 2))
        var = tk.StringVar(value=value)
        tk.Label(card, textvariable=var, bg=DARK_PANEL2, fg=DARK_FG, font=("Consolas", 14, "bold")).pack(anchor="w", padx=10, pady=(0, 10))
        return var

    # ---------------- Dashboard ejecutivo ----------------
    def _build_dashboard_tab(self) -> None:
        wrap = tk.Frame(self.tab_dashboard, bg=DARK_BG)
        wrap.pack(fill="both", expand=True, padx=8, pady=8)

        hdr = tk.Frame(wrap, bg=DARK_BG)
        hdr.pack(fill="x")
        tk.Label(hdr, text="Dashboard ejecutivo", bg=DARK_BG, fg=DARK_FG, font=SANS_H).pack(side="left")
        tk.Label(hdr, text="  |  Vision general de sesion y telemetria", bg=DARK_BG, fg=MUTED, font=SANS).pack(side="left")
        ttk.Button(hdr, text="Ver arquitectura", command=self._open_architecture).pack(side="right", padx=(6,0))
        ttk.Button(hdr, text="Actualizar dashboard", command=self._refresh_dashboard).pack(side="right")

        kpi = tk.Frame(wrap, bg=DARK_BG)
        kpi.pack(fill="x", pady=(8, 6))
        for c in range(5):
            kpi.grid_columnconfigure(c, weight=1)
        self.kpi_conn = self._kpi_card(kpi, "ESTADO CONEXION", "Sin conexion", 0, 0, DANGER)
        self.kpi_cmds = self._kpi_card(kpi, "COMANDOS ENVIADOS", "0", 0, 1, ACCENT2)
        self.kpi_uptime = self._kpi_card(kpi, "TIEMPO SESION", "00:00", 0, 2, ACCENT)
        self.kpi_bat = self._kpi_card(kpi, "BATERIA ROBOT", "--", 0, 3, WARN)
        self.kpi_signal = self._kpi_card(kpi, "SENAL / ESTADO", "--", 0, 4, ACCENT2)

        charts = tk.Frame(wrap, bg=DARK_BG)
        charts.pack(fill="both", expand=True, pady=(6, 0))
        charts.grid_columnconfigure(0, weight=3)
        charts.grid_columnconfigure(1, weight=2)
        charts.grid_rowconfigure(0, weight=1)

        bar_panel = tk.Frame(charts, bg=DARK_PANEL, highlightbackground=DARK_BORDER, highlightthickness=1)
        bar_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        tk.Label(bar_panel, text="Telemetria clave (barras)", bg=DARK_PANEL, fg=DARK_FG, font=SANS_H).pack(anchor="w", padx=12, pady=(10, 2))
        tk.Label(bar_panel, text="Indicadores operativos actuales del robot", bg=DARK_PANEL, fg=MUTED, font=SANS).pack(anchor="w", padx=12)
        self.bar_canvas = tk.Canvas(bar_panel, bg="#0d131b", highlightthickness=0, height=320)
        self.bar_canvas.pack(fill="both", expand=True, padx=12, pady=12)

        pie_panel = tk.Frame(charts, bg=DARK_PANEL, highlightbackground=DARK_BORDER, highlightthickness=1)
        pie_panel.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        tk.Label(pie_panel, text="Distribucion de actividad (pastel)", bg=DARK_PANEL, fg=DARK_FG, font=SANS_H).pack(anchor="w", padx=12, pady=(10, 2))
        tk.Label(pie_panel, text="Modos/comandos usados en la sesion", bg=DARK_PANEL, fg=MUTED, font=SANS).pack(anchor="w", padx=12)
        self.pie_canvas = tk.Canvas(pie_panel, bg="#0d131b", highlightthickness=0, height=320)
        self.pie_canvas.pack(fill="both", expand=True, padx=12, pady=12)
        self.pie_legend = tk.Frame(pie_panel, bg=DARK_PANEL)
        self.pie_legend.pack(fill="x", padx=12, pady=(0, 10))

        foot = tk.Frame(wrap, bg=DARK_PANEL, highlightbackground=DARK_BORDER, highlightthickness=1)
        foot.pack(fill="x", pady=(8, 0))
        self.exec_summary = tk.StringVar(value="Resumen: esperando conexion del robot. Conecta primero por USB para la configuracion inicial.")
        tk.Label(foot, textvariable=self.exec_summary, bg=DARK_PANEL, fg=MUTED, font=("Consolas", 10), anchor="w", justify="left").pack(fill="x", padx=12, pady=10)
        self.after(800, self._refresh_dashboard)

    def _kpi_card(self, parent, title, value, row, col, color):
        card = tk.Frame(parent, bg=DARK_PANEL2, highlightbackground=DARK_BORDER, highlightthickness=1)
        card.grid(row=row, column=col, padx=5, pady=4, sticky="nsew")
        tk.Label(card, text=title, bg=DARK_PANEL2, fg=MUTED, font=("Consolas", 9)).pack(anchor="w", padx=10, pady=(10, 2))
        var = tk.StringVar(value=value)
        tk.Label(card, textvariable=var, bg=DARK_PANEL2, fg=color, font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=10, pady=(0, 10))
        return var

    def _open_architecture(self) -> None:
        """Abre el diagrama de arquitectura del proyecto en el navegador."""
        import webbrowser
        candidates = [
            Path(__file__).resolve().parent.parent / "assets" / "arquitectura.html",
            Path.cwd() / "arquitectura.html",
        ]
        try:
            import sys
            if hasattr(sys, "_MEIPASS"):
                candidates.insert(0, Path(sys._MEIPASS) / "assets" / "arquitectura.html")
            if getattr(sys, "frozen", False):
                candidates.insert(0, Path(sys.executable).resolve().parent / "arquitectura.html")
        except Exception:
            pass
        for p in candidates:
            if p.exists():
                webbrowser.open(p.as_uri())
                self._log(f"Diagrama de arquitectura abierto: {p}")
                return
        messagebox.showwarning("Arquitectura", "No se encontro arquitectura.html. Coloca el archivo junto al programa o en assets/.")

    def _refresh_dashboard(self) -> None:
        elapsed = int(time.time() - self._session_start)
        mm, ss = divmod(elapsed, 60)
        hh, mm = divmod(mm, 60)
        self.kpi_uptime.set(f"{hh:02d}:{mm:02d}:{ss:02d}" if hh else f"{mm:02d}:{ss:02d}")
        self.kpi_cmds.set(str(self.stats.get("cmds", 0)))
        self.kpi_conn.set(self.client.mode.upper() if self.client.connected else "DESCONECTADO")
        st = self._last_state or {}
        bat = st.get("bateria")
        self.kpi_bat.set(f"{bat} %" if bat is not None else "--")
        rssi = st.get("rssi")
        if isinstance(rssi, (int, float)):
            quality = max(0, min(100, int((float(rssi) + 90) * (100/60))))
            self.kpi_signal.set(f"WiFi {quality}% ({int(rssi)} dBm)")
        else:
            self.kpi_signal.set(st.get("modo", "--") or "--")
        self._draw_bar_chart()
        self._draw_pie_chart()
        modo = st.get("modo", "--")
        dist = st.get("distancia", "--")
        conn = self.client.mode if self.client.connected else "desconectado"
        err = int(self.stats.get("errors", 0))
        self.exec_summary.set(
            f"Resumen: conexion={conn} | modo={modo} | distancia={dist} | comandos={self.stats.get('cmds',0)} | errores={err} | "
            f"telemetrias={self.stats.get('telemetry_reads',0)} | recomendacion: conectar primero por USB para configuracion inicial."
        )
        self.after(1500, self._refresh_dashboard)

    def _draw_bar_chart(self) -> None:
        c = self.bar_canvas
        c.delete("all")
        w = max(320, c.winfo_width())
        h = max(260, c.winfo_height())
        c.create_rectangle(0, 0, w, h, fill="#0d131b", outline="")
        for i in range(5):
            y = 30 + i * ((h - 80) / 4)
            c.create_line(50, y, w-20, y, fill="#1b2a3d")
            val = int(100 - i*25)
            c.create_text(28, y, text=str(val), fill="#6b7888", font=("Consolas", 9))
        st = self._last_state or {}
        def clamp(v): return max(0, min(100, int(v)))
        bat = st.get("bateria")
        bat_v = clamp(bat) if isinstance(bat, (int, float)) else 0
        rssi = st.get("rssi")
        signal_v = clamp((float(rssi) + 90) * (100/60)) if isinstance(rssi, (int, float)) else 0
        dist = st.get("distancia")
        if isinstance(dist, (int, float)) and dist >= 0:
            prox_v = clamp(100 - float(dist))
            dist_label = f"{int(dist)}cm"
        else:
            prox_v = 0
            dist_label = "--"
        act_v = clamp(int(self.stats.get("cmds", 0)) * 5)
        tel_v = clamp(int(self.stats.get("telemetry_reads", 0)) * 2)
        bars = [("Bateria %", bat_v, "#00d4aa"), ("Senal WiFi", signal_v, "#3aa0ff"), ("Proximidad", prox_v, "#ffcc66"), ("Actividad cmds", act_v, "#9b7dff"), ("Telemetria", tel_v, "#4dd0e1")]
        left, right, bottom, top = 60, w-30, h-40, 30
        slot = (right-left) / len(bars)
        bar_w = min(70, slot * 0.45)
        for i, (label, val, color) in enumerate(bars):
            x = left + i * slot + (slot - bar_w) / 2
            bh = (val / 100) * (bottom - top)
            y0 = bottom - bh
            c.create_rectangle(x+2, y0+2, x+bar_w+2, bottom, fill="#091018", outline="")
            c.create_rectangle(x, y0, x+bar_w, bottom, fill=color, outline="")
            c.create_rectangle(x, y0, x+bar_w, y0+max(2, bh*0.12), fill="#cffff5", outline="")
            c.create_text(x + bar_w/2, y0 - 10, text=f"{val}%", fill="#d7e6f5", font=("Consolas", 9, "bold"))
            c.create_text(x + bar_w/2, bottom + 16, text=label, fill="#9fb0c3", font=("Segoe UI", 9))
        c.create_text(w-20, 16, text=f"Distancia: {dist_label}", fill="#9fb0c3", font=("Consolas", 9), anchor="e")

    def _draw_pie_chart(self) -> None:
        import math
        c = self.pie_canvas
        c.delete("all")
        for wdg in self.pie_legend.winfo_children():
            wdg.destroy()
        w = max(260, c.winfo_width())
        h = max(260, c.winfo_height())
        c.create_rectangle(0, 0, w, h, fill="#0d131b", outline="")
        modes = self.stats.get("modes", {})
        data = [(k, v) for k, v in modes.items() if v > 0]
        colors = {"manual":"#00d4aa","linea":"#3aa0ff","obstaculos":"#ffcc66","luz":"#9b7dff","melodia":"#ff6b8a","remoto":"#4dd0e1"}
        if not data:
            if self.client.connected:
                data = [("Conectado", 1), ("Sin actividad", 1)]
                color_list = ["#00d4aa", "#263244"]
            else:
                data = [("Sin conexion", 1), ("Listo para conectar (USB)", 1)]
                color_list = ["#ff6b6b", "#00d4aa"]
        else:
            color_list = [colors.get(k, "#3aa0ff") for k, _ in data]
        total = sum(v for _, v in data) or 1
        cx, cy, r = w * 0.45, h * 0.52, min(w, h) * 0.30
        start = 90.0
        for (label, val), col in zip(data, color_list):
            extent = (val / total) * 360.0
            if extent <= 0: continue
            c.create_arc(cx-r, cy-r, cx+r, cy+r, start=start, extent=-extent, fill=col, outline="#0d131b", width=2, style="pieslice")
            mid = start - extent/2
            rad = math.radians(mid)
            pct = int(round((val/total)*100))
            if pct >= 8:
                c.create_text(cx + (r*0.62)*math.cos(rad), cy - (r*0.62)*math.sin(rad), text=f"{pct}%", fill="#0d131b", font=("Consolas", 9, "bold"))
            start -= extent
        r2 = r * 0.45
        c.create_oval(cx-r2, cy-r2, cx+r2, cy+r2, fill="#0d131b", outline="#263244")
        c.create_text(cx, cy-6, text=str(total), fill=DARK_FG, font=("Segoe UI", 14, "bold"))
        c.create_text(cx, cy+12, text="eventos", fill=MUTED, font=("Segoe UI", 8))
        for (label, val), col in zip(data, color_list):
            item = tk.Frame(self.pie_legend, bg=DARK_PANEL)
            item.pack(side="left", padx=8, pady=2)
            sw = tk.Canvas(item, width=10, height=10, bg=DARK_PANEL, highlightthickness=0)
            sw.create_rectangle(0, 0, 10, 10, fill=col, outline=col)
            sw.pack(side="left", padx=(0,4))
            pct = int(round((val/total)*100))
            tk.Label(item, text=f"{label} ({pct}%)", bg=DARK_PANEL, fg=MUTED, font=("Segoe UI", 8)).pack(side="left")

    def _build_panel_tab(self) -> None:
        wrap = tk.Frame(self.tab_panel, bg=DARK_BG)
        wrap.pack(fill="both", expand=True, padx=8, pady=8)
        tk.Label(wrap, text="Telemetria en vivo", bg=DARK_BG, fg=DARK_FG, font=SANS_H).pack(anchor="w", pady=(0, 6))
        grid = tk.Frame(wrap, bg=DARK_BG)
        grid.pack(fill="x")
        for c in range(4):
            grid.grid_columnconfigure(c, weight=1)
        self.v_robot = self._card(grid, "Robot", "--", 0, 0)
        self.v_modo = self._card(grid, "Modo", "--", 0, 1)
        self.v_wifi = self._card(grid, "WiFi / Red", "--", 0, 2)
        self.v_ip = self._card(grid, "IP", "--", 0, 3)
        self.v_rssi = self._card(grid, "RSSI", "--", 1, 0)
        self.v_bat = self._card(grid, "Bateria", "--", 1, 1)
        self.v_dist = self._card(grid, "Distancia", "--", 1, 2)
        self.v_linea = self._card(grid, "Sensores linea (I D)", "--", 1, 3)

        bottom = tk.Frame(wrap, bg=DARK_BG)
        bottom.pack(fill="both", expand=True, pady=(10, 0))
        left = tk.Frame(bottom, bg=DARK_PANEL, highlightbackground=DARK_BORDER, highlightthickness=1)
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        right = tk.Frame(bottom, bg=DARK_PANEL, highlightbackground=DARK_BORDER, highlightthickness=1)
        right.pack(side="left", fill="both", expand=True, padx=(6, 0))

        tk.Label(left, text="Acciones rapidas", bg=DARK_PANEL, fg=DARK_FG, font=SANS_H).pack(anchor="w", padx=12, pady=(10, 6))
        bf = tk.Frame(left, bg=DARK_PANEL)
        bf.pack(anchor="w", padx=10, pady=4)
        ttk.Button(bf, text="Leer estado", command=self.refresh_state).grid(row=0, column=0, padx=4, pady=4)
        ttk.Button(bf, text="Modo manual", command=lambda: self.send_cmd("modo manual")).grid(row=0, column=1, padx=4, pady=4)
        ttk.Button(bf, text="PARAR", style="Danger.TButton", command=lambda: self.send_cmd("parar")).grid(row=0, column=2, padx=4, pady=4)
        ttk.Button(bf, text="Escanear WiFi", command=lambda: self.send_cmd("wifi scan")).grid(row=0, column=3, padx=4, pady=4)
        tk.Label(left, text="Consejo: si el robot esta en modo AP, conectate a su WiFi y usa 192.168.4.1.",
                 bg=DARK_PANEL, fg=MUTED, font=SANS, wraplength=520, justify="left").pack(anchor="w", padx=12, pady=(8, 12))

        tk.Label(right, text="Info de conexion", bg=DARK_PANEL, fg=DARK_FG, font=SANS_H).pack(anchor="w", padx=12, pady=(10, 6))
        self.v_conn = tk.StringVar(value="Modo: desconectado")
        self.v_endpoint = tk.StringVar(value="Endpoint: --")
        self.v_last = tk.StringVar(value="Ultima respuesta: --")
        for v in (self.v_conn, self.v_endpoint, self.v_last):
            tk.Label(right, textvariable=v, bg=DARK_PANEL, fg=MUTED, font=("Consolas", 10), anchor="w").pack(fill="x", padx=12, pady=3)
        tk.Label(right, text="La plataforma Python usa el mismo protocolo que el entorno web:\nGET /api/estado  y  GET /api/cmd?c=...",
                 bg=DARK_PANEL, fg=MUTED, font=SANS, justify="left").pack(anchor="w", padx=12, pady=(12, 12))

    def _build_control_tab(self) -> None:
        wrap = tk.Frame(self.tab_control, bg=DARK_BG)
        wrap.pack(fill="both", expand=True, padx=8, pady=8)

        left = tk.Frame(wrap, bg=DARK_PANEL, highlightbackground=DARK_BORDER, highlightthickness=1)
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        right = tk.Frame(wrap, bg=DARK_PANEL, highlightbackground=DARK_BORDER, highlightthickness=1)
        right.pack(side="left", fill="both", expand=True, padx=(6, 0))

        tk.Label(left, text="Control de movimiento", bg=DARK_PANEL, fg=DARK_FG, font=SANS_H).pack(anchor="w", padx=12, pady=(10, 6))
        speed_row = tk.Frame(left, bg=DARK_PANEL)
        speed_row.pack(fill="x", padx=12, pady=4)
        tk.Label(speed_row, text="Velocidad", bg=DARK_PANEL, fg=MUTED).pack(side="left")
        self.speed_var = tk.IntVar(value=int(self.cfg.get("velocidadInicial", 60)))
        self.speed_lbl = tk.Label(speed_row, text=str(self.speed_var.get()), bg=DARK_PANEL, fg=ACCENT, font=("Consolas", 12, "bold"))
        self.speed_lbl.pack(side="right")
        scale = ttk.Scale(left, from_=int(self.cfg.get("velocidadMin", 10)), to=int(self.cfg.get("velocidadMax", 100)),
                          orient="horizontal", command=self._on_speed)
        scale.set(self.speed_var.get())
        scale.pack(fill="x", padx=12, pady=(0, 10))

        pad = tk.Frame(left, bg=DARK_PANEL)
        pad.pack(pady=10)
        ttk.Button(pad, text="Avanzar", width=14, command=self.move_forward).grid(row=0, column=1, padx=6, pady=6)
        ttk.Button(pad, text="Girar izq", width=14, command=self.turn_left).grid(row=1, column=0, padx=6, pady=6)
        ttk.Button(pad, text="PARAR", width=14, style="Danger.TButton", command=self.stop_robot).grid(row=1, column=1, padx=6, pady=6)
        ttk.Button(pad, text="Girar der", width=14, command=self.turn_right).grid(row=1, column=2, padx=6, pady=6)
        ttk.Button(pad, text="Retroceder", width=14, command=self.move_backward).grid(row=2, column=1, padx=6, pady=6)

        tk.Label(left, text="Atajos: usa los botones. El comando enviado aparece en Consola.",
                 bg=DARK_PANEL, fg=MUTED, font=SANS).pack(anchor="w", padx=12, pady=(10, 12))

        tk.Label(right, text="Modos / practicas del firmware", bg=DARK_PANEL, fg=DARK_FG, font=SANS_H).pack(anchor="w", padx=12, pady=(10, 6))
        modes = tk.Frame(right, bg=DARK_PANEL)
        modes.pack(anchor="w", padx=10, pady=4)
        for i, (label, mode) in enumerate([
            ("Manual", "manual"), ("Linea", "linea"), ("Obstaculos", "obstaculos"),
            ("Luz", "luz"), ("Melodia", "melodia"), ("Remoto", "remoto"),
        ]):
            ttk.Button(modes, text=label, width=12, command=lambda m=mode: self.send_cmd(f"modo {m}")).grid(
                row=i // 3, column=i % 3, padx=4, pady=4)

        tk.Label(right, text="Actuadores rapidos", bg=DARK_PANEL, fg=DARK_FG, font=SANS_H).pack(anchor="w", padx=12, pady=(16, 6))
        acts = tk.Frame(right, bg=DARK_PANEL)
        acts.pack(anchor="w", padx=10, pady=4)
        ttk.Button(acts, text="LED rojo", command=lambda: self.send_cmd("led 255 0 0")).grid(row=0, column=0, padx=4, pady=4)
        ttk.Button(acts, text="LED verde", command=lambda: self.send_cmd("led 0 255 0")).grid(row=0, column=1, padx=4, pady=4)
        ttk.Button(acts, text="LED azul", command=lambda: self.send_cmd("led 0 0 255")).grid(row=0, column=2, padx=4, pady=4)
        ttk.Button(acts, text="LED off", command=lambda: self.send_cmd("led 0 0 0")).grid(row=1, column=0, padx=4, pady=4)
        ttk.Button(acts, text="Tono 440Hz", command=lambda: self.send_cmd("tono 440 300")).grid(row=1, column=1, padx=4, pady=4)
        ttk.Button(acts, text="Tono 880Hz", command=lambda: self.send_cmd("tono 880 250")).grid(row=1, column=2, padx=4, pady=4)

        tk.Label(right, text="Nota: el joystick tactil esta en la version web (entorno-web). Aqui se prioriza control preciso de escritorio.",
                 bg=DARK_PANEL, fg=MUTED, font=SANS, wraplength=480, justify="left").pack(anchor="w", padx=12, pady=(16, 12))

    def _build_console_tab(self) -> None:
        wrap = tk.Frame(self.tab_console, bg=DARK_BG)
        wrap.pack(fill="both", expand=True, padx=8, pady=8)
        top = tk.Frame(wrap, bg=DARK_BG)
        top.pack(fill="x")
        tk.Label(top, text="Consola de comandos", bg=DARK_BG, fg=DARK_FG, font=SANS_H).pack(side="left")
        ttk.Button(top, text="Limpiar", command=self._clear_log).pack(side="right")

        self.log_text = tk.Text(wrap, bg="#0a0f15", fg="#b7d7c9", insertbackground=DARK_FG,
                                font=MONO, relief="flat", wrap="word", height=24)
        self.log_text.pack(fill="both", expand=True, pady=(8, 8))
        self.log_text.configure(state="disabled")

        entry_row = tk.Frame(wrap, bg=DARK_BG)
        entry_row.pack(fill="x")
        self.cmd_var = tk.StringVar()
        self.cmd_entry = ttk.Entry(entry_row, textvariable=self.cmd_var)
        self.cmd_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.cmd_entry.bind("<Return>", lambda e: self._send_from_entry())
        ttk.Button(entry_row, text="Enviar", style="Accent.TButton", command=self._send_from_entry).pack(side="left")
        tk.Label(wrap, text="Comandos: estado, parar, avanzar 60, girar izquierda 50, modo linea, wifi scan, led 255 0 0, tono 440 300, ayuda...",
                 bg=DARK_BG, fg=MUTED, font=SANS).pack(anchor="w", pady=(6, 0))

    def _build_practicas_tab(self) -> None:
        wrap = tk.Frame(self.tab_practicas, bg=DARK_BG)
        wrap.pack(fill="both", expand=True, padx=8, pady=8)
        top = tk.Frame(wrap, bg=DARK_BG)
        top.pack(fill="x")
        tk.Label(top, text="Practicas / secuencias", bg=DARK_BG, fg=DARK_FG, font=SANS_H).pack(side="left")
        self.practice_var = tk.StringVar()
        names = [p.get("nombre", p.get("id", "Practica")) for p in (self.cfg.get("practicas") or [])]
        self.practice_combo = ttk.Combobox(top, values=names, state="readonly", width=36)
        if names:
            self.practice_combo.current(0)
        self.practice_combo.pack(side="left", padx=12)
        self.practice_combo.bind("<<ComboboxSelected>>", lambda e: self._load_practice())
        ttk.Button(top, text="Cargar", command=self._load_practice).pack(side="left", padx=4)
        ttk.Button(top, text="Ejecutar", style="Accent.TButton", command=self._run_practice).pack(side="left", padx=4)
        ttk.Button(top, text="Guardar .txt", command=self._save_practice).pack(side="left", padx=4)

        self.practice_text = tk.Text(wrap, bg="#0a0f15", fg="#d7e6f5", insertbackground=DARK_FG,
                                     font=MONO, relief="flat", wrap="none")
        self.practice_text.pack(fill="both", expand=True, pady=(10, 6))
        self._load_practice()
        tk.Label(wrap, text="Las lineas que empiezan con # son comentarios. Se envian linea a linea con una pausa corta.",
                 bg=DARK_BG, fg=MUTED, font=SANS).pack(anchor="w")

    def _build_config_tab(self) -> None:
        wrap = tk.Frame(self.tab_config, bg=DARK_BG)
        wrap.pack(fill="both", expand=True, padx=8, pady=8)

        net = tk.Frame(wrap, bg=DARK_PANEL, highlightbackground=DARK_BORDER, highlightthickness=1)
        net.pack(fill="x", pady=(0, 8))
        tk.Label(net, text="Configuracion WiFi / BT (via robot)", bg=DARK_PANEL, fg=DARK_FG, font=SANS_H).pack(anchor="w", padx=12, pady=(10, 6))
        row = tk.Frame(net, bg=DARK_PANEL)
        row.pack(fill="x", padx=12, pady=6)
        tk.Label(row, text="SSID", bg=DARK_PANEL, fg=MUTED).grid(row=0, column=0, sticky="w")
        tk.Label(row, text="Password", bg=DARK_PANEL, fg=MUTED).grid(row=0, column=1, sticky="w")
        self.ssid_var = tk.StringVar()
        self.pass_var = tk.StringVar()
        ttk.Entry(row, textvariable=self.ssid_var, width=28).grid(row=1, column=0, padx=(0, 8), pady=4)
        ttk.Entry(row, textvariable=self.pass_var, width=28, show="*").grid(row=1, column=1, padx=(0, 8), pady=4)
        ttk.Button(row, text="Guardar WiFi y reconectar", command=self._cfg_wifi).grid(row=1, column=2, padx=4)
        row2 = tk.Frame(net, bg=DARK_PANEL)
        row2.pack(fill="x", padx=12, pady=(0, 12))
        tk.Label(row2, text="Nombre Bluetooth", bg=DARK_PANEL, fg=MUTED).grid(row=0, column=0, sticky="w")
        self.bt_var = tk.StringVar(value="CyberLab-Equipo1")
        ttk.Entry(row2, textvariable=self.bt_var, width=28).grid(row=1, column=0, padx=(0, 8), pady=4)
        ttk.Button(row2, text="Aplicar nombre BT", command=self._cfg_bt).grid(row=1, column=1, padx=4)

        ota = tk.Frame(wrap, bg=DARK_PANEL, highlightbackground=DARK_BORDER, highlightthickness=1)
        ota.pack(fill="x", pady=8)
        tk.Label(ota, text="Actualizacion OTA (WiFi)", bg=DARK_PANEL, fg=DARK_FG, font=SANS_H).pack(anchor="w", padx=12, pady=(10, 6))
        tk.Label(ota, text="Sube un firmware .bin compilado (Arduino IDE > Exportar binario). El robot debe estar conectado por WiFi.",
                 bg=DARK_PANEL, fg=MUTED, font=SANS).pack(anchor="w", padx=12)
        orow = tk.Frame(ota, bg=DARK_PANEL)
        orow.pack(fill="x", padx=12, pady=10)
        self.ota_path_var = tk.StringVar()
        ttk.Entry(orow, textvariable=self.ota_path_var, width=60).pack(side="left", fill="x", expand=True, padx=(0, 8))
        ttk.Button(orow, text="Elegir .bin", command=self._pick_bin).pack(side="left", padx=4)
        ttk.Button(orow, text="Subir OTA", style="Accent.TButton", command=self._do_ota).pack(side="left", padx=4)
        self.ota_status = tk.StringVar(value="Sin subida en curso.")
        tk.Label(ota, textvariable=self.ota_status, bg=DARK_PANEL, fg=MUTED, font=("Consolas", 9)).pack(anchor="w", padx=12, pady=(0, 12))

        info = tk.Frame(wrap, bg=DARK_PANEL, highlightbackground=DARK_BORDER, highlightthickness=1)
        info.pack(fill="both", expand=True, pady=(8, 0))
        tk.Label(info, text="Informacion", bg=DARK_PANEL, fg=DARK_FG, font=SANS_H).pack(anchor="w", padx=12, pady=(10, 6))
        cfg_path = self.cfg.get("_config_path", "config.json")
        msg = (
            f"Configuracion: {cfg_path}\n"
            f"Profesor: {self.cfg.get('profesor','')}\n"
            f"Materia: {self.cfg.get('materia','')}\n"
            f"Host por defecto: {self.cfg.get('robotHostPorDefecto','')}\n"
            f"Baudios serie: {self.cfg.get('serialBaudRate',115200)}\n\n"
            "Tip: edita config.json para agregar los robots de tu aula y tus plantillas de practicas."
        )
        tk.Label(info, text=msg, bg=DARK_PANEL, fg=MUTED, font=("Consolas", 10), justify="left").pack(anchor="w", padx=12, pady=(0, 12))

    # ---------------- UI helpers ----------------
    def _log(self, msg: str, kind: str = "info") -> None:
        ts = time.strftime("%H:%M:%S")
        prefix = ">" if kind == "tx" else "!" if kind == "err" else "<"
        line = f"[{ts}] {prefix} {msg}\n"
        self.log_text.configure(state="normal")
        self.log_text.insert("end", line)
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def _clear_log(self) -> None:
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.configure(state="disabled")

    def _set_status(self, text: str, ok: bool) -> None:
        self.status_var.set(text.upper())
        self.status_lbl.configure(bg="#16352d" if ok else "#2a1f1f", fg=ACCENT if ok else DANGER)
        self.v_conn.set(f"Modo: {self.client.mode}")
        endpoint = self.host_var.get().strip() if self.client.mode == "wifi" else (self.port_var.get().strip() if self.client.mode == "serial" else "--")
        self.v_endpoint.set(f"Endpoint: {endpoint}")

    def _on_speed(self, _v: str) -> None:
        # ttk.Scale gives float string
        try:
            val = int(float(_v))
        except Exception:
            val = self.cfg.get("velocidadInicial", 60)
        self.speed_var.set(val)
        self.speed_lbl.configure(text=str(val))

    def _speed(self) -> int:
        return int(self.speed_var.get())

    def _on_robot_selected(self, _e=None) -> None:
        idx = self.robot_combo.current() - 1
        robots = self.cfg.get("robots") or []
        if 0 <= idx < len(robots):
            host = robots[idx].get("host", "")
            if host:
                self.host_var.set(host)

    def _poll_ui_queue(self) -> None:
        try:
            while True:
                fn = self.uiq.get_nowait()
                try:
                    fn()
                except Exception:
                    pass
        except queue.Empty:
            pass
        self.after(120, self._poll_ui_queue)

    def _ui(self, fn) -> None:
        self.uiq.put(fn)

    # ---------------- Connection ----------------
    def connect_wifi(self) -> None:
        host = self.host_var.get().strip()
        if not host:
            messagebox.showerror("Conexion", "Indica la IP o host del robot.")
            return
        self._log(f"Conectando por WiFi a {host} ...")

        def work():
            try:
                state = self.client.connect_wifi(host)
                self._ui(lambda: self._on_connected(state))
            except Exception as e:
                self._ui(lambda err=e: self._on_connect_error(err))
        threading.Thread(target=work, daemon=True).start()

    def connect_serial(self) -> None:
        port = self.port_var.get().strip()
        if not port:
            messagebox.showerror("Conexion", "Indica el puerto serie (ej. COM3).")
            return
        baud = int(self.cfg.get("serialBaudRate", 115200))
        self._log(f"Abriendo puerto serie {port} @ {baud}...")

        def work():
            try:
                msg = self.client.connect_serial(port, baud)
                # pedir estado
                try:
                    state = self.client.state(timeout=3.0)
                except Exception:
                    state = {"raw": msg}
                self._ui(lambda: self._on_connected(state, serial_msg=msg))
            except Exception as e:
                self._ui(lambda err=e: self._on_connect_error(err))
        threading.Thread(target=work, daemon=True).start()

    def _on_connected(self, state: Dict[str, Any], serial_msg: str | None = None) -> None:
        mode = self.client.mode
        if serial_msg:
            self._log(serial_msg)
        self._log(f"Conectado por {mode}.")
        self._set_status(f"Conectado ({mode})", True)
        if mode == "wifi":
            self.stats["conn_wifi"] = self.stats.get("conn_wifi", 0) + 1
        elif mode == "serial":
            self.stats["conn_serial"] = self.stats.get("conn_serial", 0) + 1
        self._apply_state(state)
        self._start_telemetry()

    def _on_connect_error(self, err: Exception) -> None:
        self._log(f"No se pudo conectar: {err}", "err")
        self._set_status("Sin conexion", False)
        messagebox.showerror("Conexion", str(err))

    def disconnect(self) -> None:
        self.telemetry_running = False
        try:
            self.client.disconnect()
        except Exception:
            pass
        self._set_status("Sin conexion", False)
        self._log("Desconectado.")

    # ---------------- Telemetry ----------------
    def _start_telemetry(self) -> None:
        if self.telemetry_running:
            return
        self.telemetry_running = True

        def loop():
            interval = max(0.6, float(self.cfg.get("telemetriaMs", 1500)) / 1000.0)
            while self.telemetry_running and self.client.connected:
                try:
                    state = self.client.state(timeout=4.0)
                    self._ui(lambda s=state: self._apply_state(s))
                except Exception:
                    # no spamear errores; el robot puede estar reiniciando
                    pass
                time.sleep(interval)
        threading.Thread(target=loop, daemon=True).start()

    def refresh_state(self) -> None:
        if not self.client.connected:
            self._log("No hay conexion.", "err")
            return

        def work():
            try:
                st = self.client.state(timeout=4.0)
                self._ui(lambda: (self._apply_state(st), self._log("Estado actualizado.")))
            except Exception as e:
                self._ui(lambda err=e: self._log(f"Error leyendo estado: {err}", "err"))
        threading.Thread(target=work, daemon=True).start()

    def _apply_state(self, st: Dict[str, Any]) -> None:
        if not isinstance(st, dict):
            return
        self._last_state = st
        self.stats["telemetry_reads"] = int(self.stats.get("telemetry_reads", 0)) + 1
        modo = str(st.get("modo", "")).lower().strip()
        if modo in self.stats.get("modes", {}):
            # contar presencia de modo en lecturas como actividad (suavizado)
            self.stats["modes"][modo] = self.stats["modes"].get(modo, 0) + 1
        self.v_robot.set(str(st.get("robot", "--")))
        self.v_modo.set(str(st.get("modo", "--")))
        self.v_wifi.set(str(st.get("wifi", "--")))
        ipsta = st.get("ipSta")
        ipap = st.get("ip")
        ip = ipsta if ipsta and ipsta != "0.0.0.0" else (ipap or "--")
        self.v_ip.set(str(ip))
        rssi = st.get("rssi")
        self.v_rssi.set(f"{rssi} dBm" if rssi is not None else "--")
        bat = st.get("bateria")
        self.v_bat.set(f"{bat} %" if bat is not None else "--")
        dist = st.get("distancia")
        if dist is None or dist == -1:
            self.v_dist.set("--")
        else:
            self.v_dist.set(f"{dist} cm")
            try:
                dv = float(dist)
                hist = self.stats.setdefault("dist_hist", [])
                hist.append(dv)
                if len(hist) > 120:
                    del hist[:len(hist)-120]
            except Exception:
                pass
        linea = st.get("linea")
        if isinstance(linea, list):
            self.v_linea.set("  |  ".join(str(x) for x in linea))
        else:
            self.v_linea.set("--")
        self.v_last.set("Ultima respuesta: " + time.strftime("%H:%M:%S"))

    # ---------------- Commands ----------------
    def send_cmd(self, cmd: str) -> None:
        cmd = (cmd or "").strip()
        if not cmd:
            return
        if not self.client.connected:
            self._log("No hay conexion. Conecta por WiFi o USB primero. (Primera configuracion: USB)", "err")
            self.stats["errors"] = int(self.stats.get("errors", 0)) + 1
            return
        self._log(cmd, "tx")

        def work():
            try:
                resp = self.client.command(cmd, timeout=6.0)
                self._ui(lambda: self._handle_resp(cmd, resp))
            except Exception as e:
                self._ui(lambda err=e: (self._log(f"Error: {err}", "err"), self._count_error()))
        threading.Thread(target=work, daemon=True).start()

    def _count_error(self) -> None:
        self.stats["errors"] = int(self.stats.get("errors", 0)) + 1

    def _handle_resp(self, cmd: str, resp: str) -> None:
        resp = (resp or "").strip()
        if resp:
            for line in resp.splitlines():
                self._log(line, "rx")
        else:
            self._log("(sin respuesta)", "rx")
        self.stats["cmds"] = int(self.stats.get("cmds", 0)) + 1
        low = cmd.lower().strip()
        if low.startswith("modo "):
            m = low.split(None, 1)[1].strip() if len(low.split(None, 1)) > 1 else ""
            if m in self.stats.get("modes", {}):
                self.stats["modes"][m] = self.stats["modes"].get(m, 0) + 2
        # refresco suave ante ciertos comandos
        if any(low.startswith(p) for p in ("modo", "wifi", "bt", "reiniciar", "estado")):
            self.after(400, self.refresh_state)

    def _send_from_entry(self) -> None:
        cmd = self.cmd_var.get().strip()
        if not cmd:
            return
        self.cmd_var.set("")
        self.send_cmd(cmd)

    def move_forward(self) -> None:
        self.send_cmd(f"avanzar {self._speed()}")

    def move_backward(self) -> None:
        self.send_cmd(f"retroceder {self._speed()}")

    def turn_left(self) -> None:
        self.send_cmd(f"girar izquierda {self._speed()}")

    def turn_right(self) -> None:
        self.send_cmd(f"girar derecha {self._speed()}")

    def stop_robot(self) -> None:
        self.send_cmd("parar")

    # ---------------- Practices ----------------
    def _current_practice(self) -> Dict[str, Any] | None:
        practices = self.cfg.get("practicas") or []
        idx = self.practice_combo.current()
        if 0 <= idx < len(practices):
            return practices[idx]
        return None

    def _load_practice(self) -> None:
        p = self._current_practice()
        code = p.get("codigo", "") if p else ""
        self.practice_text.delete("1.0", "end")
        self.practice_text.insert("1.0", code)

    def _save_practice(self) -> None:
        name = (self.practice_var.get() or "practica").strip().replace(" ", "_")
        p = self._current_practice()
        if p:
            name = p.get("id", name)
        path = filedialog.asksaveasfilename(
            title="Guardar practica",
            defaultextension=".txt",
            initialfile=f"practica-{name}.txt",
            filetypes=[("Texto", "*.txt"), ("Todos", "*.*")]
        )
        if not path:
            return
        content = self.practice_text.get("1.0", "end")
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        self._log(f"Practica guardada en {path}")

    def _run_practice(self) -> None:
        if not self.client.connected:
            self._log("Conecta con el robot antes de ejecutar la practica.", "err")
            return
        raw = self.practice_text.get("1.0", "end")
        lines = [l.strip() for l in raw.splitlines()]
        cmds = [l for l in lines if l and not l.startswith("#")]
        if not cmds:
            self._log("No hay comandos para ejecutar (las lineas con # son comentarios).", "err")
            return
        self._log(f"--- Ejecutando practica ({len(cmds)} comandos) ---")

        def work():
            for cmd in cmds:
                self._ui(lambda c=cmd: self._log(c, "tx"))
                try:
                    resp = self.client.command(cmd, timeout=6.0)
                    self._ui(lambda r=resp: [self._log(line, "rx") for line in (r or "").splitlines() if line.strip()] or None)
                except Exception as e:
                    self._ui(lambda err=e, c=cmd: self._log(f"Error en '{c}': {err}", "err"))
                    break
                time.sleep(0.25)
            self._ui(lambda: self._log("--- Practica enviada ---"))
        threading.Thread(target=work, daemon=True).start()

    # ---------------- Config / OTA ----------------
    def _cfg_wifi(self) -> None:
        ssid = self.ssid_var.get().strip()
        pw = self.pass_var.get()
        if not ssid:
            messagebox.showerror("WiFi", "Escribe el SSID.")
            return
        if not self.client.connected:
            messagebox.showerror("WiFi", "Conecta con el robot primero (USB o AP del robot).")
            return
        self._log(f"Enviando configuracion WiFi para '{ssid}'. El robot puede reiniciarse.")
        self.send_cmd(f"wifi connect {ssid} {pw}")
        self._log("Si estabas en el AP del robot, reconecta tu PC a la red del aula y usa la nueva IP.")

    def _cfg_bt(self) -> None:
        name = self.bt_var.get().strip()
        if not name:
            messagebox.showerror("Bluetooth", "Escribe un nombre Bluetooth.")
            return
        if not self.client.connected:
            messagebox.showerror("Bluetooth", "Conecta con el robot primero.")
            return
        self._log(f"Cambiando nombre Bluetooth a '{name}'. El robot puede reiniciarse.")
        self.send_cmd(f"bt nombre {name}")

    def _pick_bin(self) -> None:
        path = filedialog.askopenfilename(title="Seleccionar firmware .bin", filetypes=[("Firmware binario", "*.bin"), ("Todos", "*.*")])
        if path:
            self.ota_path_var.set(path)

    def _do_ota(self) -> None:
        path = self.ota_path_var.get().strip()
        if not path:
            messagebox.showerror("OTA", "Selecciona un archivo .bin")
            return
        if not path.lower().endswith(".bin"):
            messagebox.showerror("OTA", "El archivo debe ser .bin")
            return
        if self.client.mode != "wifi":
            messagebox.showerror("OTA", "La actualizacion OTA requiere conexion WiFi con el robot.")
            return
        host = self.host_var.get().strip()
        if not host:
            messagebox.showerror("OTA", "No hay host/IP configurado.")
            return
        if not messagebox.askyesno("OTA", f"Se subira '{path}' a {host}.\nEl robot se reiniciara. Continuar?"):
            return
        self.ota_status.set("Subiendo firmware...")
        self._log(f"Subiendo OTA: {path}")

        def work():
            try:
                resp = upload_ota(host, path, timeout=180.0)
                self._ui(lambda: (self.ota_status.set("OTA completada. El robot se reinicia..."),
                                   self._log(f"OTA completada: {resp}"),
                                   self._set_status("Reiniciando tras OTA...", False)))
            except Exception as e:
                self._ui(lambda err=e: (self.ota_status.set("Error en OTA."), self._log(f"Error OTA: {err}", "err"), messagebox.showerror("OTA", str(err))))
        threading.Thread(target=work, daemon=True).start()

    def _on_close(self) -> None:
        self.telemetry_running = False
        try:
            self.client.disconnect()
        except Exception:
            pass
        self.destroy()


def main() -> None:
    app = CyberLabApp()
    app.mainloop()
