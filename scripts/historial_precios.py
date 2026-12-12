"""Apunta en el historial los precios que han cambiado en prices.json y avisa por Telegram si alguno ha bajado.

Lo ejecuta .github/workflows/historial-precios.yml cada vez que se sube un prices.json nuevo a main.
Compara con la versión anterior del archivo (git show <ANTES>:prices.json):

- a cada producto cuyo precio ha cambiado le añade [fecha, precio] a «historial» y, si no lo has
  puesto tú, copia el precio viejo en «precio_anterior»;
- manda por Telegram las bajadas (🔻) y, más breve, las subidas (🔺).

Variables de entorno: ANTES (commit anterior; por defecto HEAD~1), TELEGRAM_TOKEN y TELEGRAM_CHAT_ID
(si faltan, solo imprime el aviso), APP_URL (opcional).

Uso: python scripts/historial_precios.py
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import subprocess
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRICES = ROOT / "prices.json"


def eur(x: float) -> str:
    return f"{x:,.2f} €".replace(",", "X").replace(".", ",").replace("X", ".")


def clave(o: dict) -> str:
    return o.get("id") or o.get("url") or o.get("producto", "")


def productos(data: dict) -> dict[str, dict]:
    return {clave(o): o for ofertas in data.get("productos", {}).values() for o in ofertas}


def guardar(data: dict) -> None:
    """Escribe prices.json con el mismo formato, pero cada punto del historial en una línea."""
    txt = json.dumps(data, ensure_ascii=False, indent=2)
    txt = re.sub(r'\[\s+("[^"]*"|null),\s+(-?[\d.]+)\s+\]', r"[\1, \2]", txt)
    PRICES.write_text(txt + "\n", encoding="utf-8")


def anterior() -> dict | None:
    ref = os.environ.get("ANTES") or "HEAD~1"
    if set(ref) == {"0"}:  # primera subida de la rama
        return None
    try:
        out = subprocess.run(["git", "show", f"{ref}:prices.json"], cwd=ROOT, capture_output=True, check=True)
        return json.loads(out.stdout)
    except (subprocess.CalledProcessError, json.JSONDecodeError):
        return None


def apuntar(viejo: dict, nuevo: dict, hoy: dt.date) -> list[tuple[dict, float, float]]:
    """Añade al historial los precios cambiados. Devuelve [(producto, precio viejo, precio nuevo)]."""
    antes = productos(viejo)
    cambios = []
    for k, o in productos(nuevo).items():
        v = antes.get(k)
        if not v or abs(float(v["precio"]) - float(o["precio"])) < 0.005:
            continue
        fecha = o.get("comprobado") or hoy.isoformat()
        hist = o.get("historial") if isinstance(o.get("historial"), list) else []
        if not hist:
            hist = [[v.get("comprobado"), v["precio"]]]
        if abs(float(hist[-1][1]) - float(o["precio"])) >= 0.005:
            hist.append([fecha, o["precio"]])
        o["historial"] = hist
        if o.get("precio_anterior") in (None, v.get("precio_anterior")):
            o["precio_anterior"] = v["precio"]
        cambios.append((o, float(v["precio"]), float(o["precio"])))
    return cambios


def mensaje(cambios: list[tuple[dict, float, float]]) -> str:
    def linea(o, a, b):
        pc = round(100 * (b - a) / a) if a else 0
        enlace = f'<a href="{escape(o["url"], quote=True)}">{escape(o["tienda"])} · {escape(o["producto"])}</a>' if o.get("url") else escape(o["producto"])
        return f"• {enlace}: {eur(a)} → <b>{eur(b)}</b> ({pc:+d} %)"

    bajan = [c for c in cambios if c[2] < c[1]]
    suben = [c for c in cambios if c[2] > c[1]]
    partes = []
    if bajan:
        partes += ["<b>🔻 Han bajado de precio</b>", *[linea(*c) for c in bajan]]
    if suben:
        partes += ["", "🔺 Han subido:", *[linea(*c) for c in suben]]
    if app := os.environ.get("APP_URL"):
        partes += ["", f'<a href="{escape(app, quote=True)}">Abrir la app</a>']
    return "\n".join(partes).strip()


def telegram(text: str) -> None:
    token, chat = os.environ.get("TELEGRAM_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    print("---- aviso ----\n" + text)
    if not token or not chat:
        print("::warning::Faltan los secretos TELEGRAM_TOKEN/TELEGRAM_CHAT_ID: no se envía el aviso.")
        return
    import requests

    r = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={"chat_id": chat, "text": text, "parse_mode": "HTML", "disable_web_page_preview": True},
        timeout=30,
    )
    if r.status_code != 200:
        raise SystemExit(f"Telegram respondió {r.status_code}: {r.text[:200]}")


def main() -> None:
    nuevo = json.loads(PRICES.read_text(encoding="utf-8"))
    viejo = anterior()
    if viejo is None:
        print("No hay versión anterior de prices.json con la que comparar.")
        return
    cambios = apuntar(viejo, nuevo, dt.date.today())
    if not cambios:
        print("Ningún precio ha cambiado.")
        return
    guardar(nuevo)
    print(f"{len(cambios)} precio(s) apuntados en el historial.")
    if any(b < a for _, a, b in cambios) or os.environ.get("AVISAR_SUBIDAS"):
        telegram(mensaje(cambios))
    else:
        print(mensaje(cambios))


if __name__ == "__main__":
    main()
