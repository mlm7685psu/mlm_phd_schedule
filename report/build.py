#!/usr/bin/env python3
"""Build this project's one-page reporting PDF."""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def output_pdf_path() -> Path:
    meta_path = ROOT / "project.json"
    if meta_path.exists():
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        wbs = meta.get("wbs_id", "unknown")
        key = meta.get("short_key", "unknown")
        return ROOT / f"MLM_Project_{wbs}_{key}.pdf"
    return ROOT / "MLM_Project_unknown.pdf"


def find_tectonic() -> str:
    found = shutil.which("tectonic")
    if found:
        return found
    local = Path.home() / "AppData" / "Local" / "Programs" / "tectonic" / "tectonic.exe"
    if local.is_file():
        return str(local)
    raise RuntimeError("tectonic not found on PATH")


def build(*, open_pdf: bool = False) -> Path:
    tectonic = find_tectonic()
    result = subprocess.run([tectonic, "main.tex"], cwd=ROOT, check=False)
    if result.returncode != 0:
        raise RuntimeError("tectonic failed")
    built = ROOT / "main.pdf"
    if not built.exists():
        raise FileNotFoundError(f"Expected PDF at {built}")
    pdf = output_pdf_path()
    if pdf.exists():
        pdf.unlink()
    built.rename(pdf)
    easy = ROOT / "report.pdf"
    shutil.copy2(pdf, easy)
    if open_pdf and pdf.exists():
        if sys.platform == "win32":
            subprocess.run(["start", "", str(pdf)], shell=True, check=False)
        elif sys.platform == "darwin":
            subprocess.run(["open", str(pdf)], check=False)
        else:
            subprocess.run(["xdg-open", str(pdf)], check=False)
    print(f"Built {pdf}")
    print(f"Built {easy}")
    return easy


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--open", action="store_true")
    build(open_pdf=p.parse_args().open)
