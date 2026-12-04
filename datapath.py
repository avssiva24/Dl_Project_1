"""Finds the dataset folder so you never have to type it again.

Order: POTHOLE_DATASET env var -> saved path (~/.pothole_lab.json, outside the project,
so re-extracting the project never erases it) -> automatic search of Downloads/Desktop/Documents
-> ./dataset
"""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HOME_CFG = Path.home() / ".pothole_lab.json"
LEGACY_CFG = ROOT / "config.json"
EXTS = {".jpg", ".jpeg", ".jfif", ".png", ".bmp", ".webp", ".tif", ".tiff"}
SKIP = {"venv", ".venv", "site-packages", "node_modules", "__pycache__", "outputs", "appdata"}


def _read(cfg):
    try:
        return json.loads(cfg.read_text(encoding="utf-8")).get("dataset_path", "").strip().strip('"')
    except Exception:
        return ""


def saved_path():
    for cfg in (HOME_CFG, LEGACY_CFG):
        value = _read(cfg)
        if value and Path(value).is_dir():
            return value
    return ""


def save_path(value):
    HOME_CFG.write_text(json.dumps({"dataset_path": str(value)}), encoding="utf-8")


def count_images(folder):
    return sum(1 for f in Path(folder).rglob("*") if f.suffix.lower() in EXTS)


def _has_images(folder):
    return any(f.suffix.lower() in EXTS for f in Path(folder).rglob("*"))


def auto_detect():
    """Look for a folder named 'dataset' or containing 'pothole' that holds images."""
    home = Path.home()
    for base in (home / "Downloads", home / "Desktop", home / "Documents", home):
        if not base.is_dir():
            continue
        base_depth = len(base.parts)
        for dirpath, dirs, _ in os.walk(base):
            here = Path(dirpath)
            dirs[:] = [d for d in dirs if d.lower() not in SKIP and not d.startswith(".")
                       and (here / d).resolve() != ROOT]
            if len(here.parts) - base_depth >= 3:
                dirs[:] = []
            name = here.name.lower()
            if here != base and ("pothole" in name or name == "dataset") and _has_images(here):
                return str(here)
    return ""


def get_dataset_dir():
    env = os.environ.get("POTHOLE_DATASET", "").strip().strip('"')
    if env:
        return Path(env)
    saved = saved_path()
    if saved:
        return Path(saved)
    found = auto_detect()
    if found:
        save_path(found)
        return Path(found)
    return ROOT / "dataset"
