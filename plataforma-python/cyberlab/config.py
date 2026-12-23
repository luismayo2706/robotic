"""Carga de configuracion de CyberLab (JSON editable por el profesor/aula)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

DEFAULT_CONFIG: Dict[str, Any] = {
    "labNombre": "CyberLab MBot2 Pro",
    "labSubtitulo": "Plataforma Python profesional de control y telemetria",
    "profesor": "Prof. Jose Luis Mayo Galeana",
    "materia": "Tecnologias y Robotica",
    "centro": "",
    "robotHostPorDefecto": "192.168.4.1",
    "robotNombrePorDefecto": "CyberLab-MBot2",
    "telemetriaMs": 1500,
    "serialBaudRate": 115200,
    "velocidadInicial": 60,
    "velocidadMin": 10,
    "velocidadMax": 100,
    "robots": [],
    "practicas": [],
}


def _candidate_config_paths(explicit: str | Path | None) -> list[Path]:
    candidates: list[Path] = []
    if explicit:
        candidates.append(Path(explicit))
    # 1) junto al ejecutable (instalacion en escritorio / carpeta)
    try:
        import sys
        if getattr(sys, "frozen", False):
            candidates.append(Path(sys.executable).resolve().parent / "config.json")
    except Exception:
        pass
    # 2) directorio de trabajo actual
    candidates.append(Path.cwd() / "config.json")
    # 3) junto al proyecto (desarrollo)
    base = Path(__file__).resolve().parent.parent
    candidates.append(base / "config.json")
    # unico, preservando orden
    seen = set()
    out = []
    for p in candidates:
        k = str(p).lower()
        if k not in seen:
            seen.add(k)
            out.append(p)
    return out


def load_config(path: str | Path | None = None) -> Dict[str, Any]:
    """Carga config.json y mezcla con defaults.

    Orden de busqueda: ruta explicita > junto al .exe (frozen) > cwd > carpeta del proyecto.
    Esto permite que el usuario edite config.json junto al ejecutable en el escritorio.
    """
    data: Dict[str, Any] = dict(DEFAULT_CONFIG)
    chosen: Path | None = None
    for cfg_path in _candidate_config_paths(path):
        if cfg_path.exists():
            try:
                # utf-8-sig tolera BOM (comun en archivos creados en Windows/PowerShell)
                loaded = json.loads(cfg_path.read_text(encoding="utf-8-sig"))
                if isinstance(loaded, dict):
                    data.update(loaded)
                    chosen = cfg_path
                    break
            except Exception as e:
                # Config rota no debe impedir arrancar; se avisa y se usan defaults.
                print(f"[config] Aviso: no se pudo leer {cfg_path}: {e}")
    if chosen is None:
        # usar ruta por defecto (aunque no exista) para mostrarla
        base = Path(__file__).resolve().parent.parent
        chosen = Path(path) if path else base / "config.json"
    data["_config_path"] = str(chosen)
    return data
