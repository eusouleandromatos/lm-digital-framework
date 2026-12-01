#!/usr/bin/env python3
"""Mapeia fontes do YouTube para um tema, com os filtros de references/criterios-de-fonte.md.

Uso (na raiz da empresa):
    buscar_fontes.py "faceless youtube channel with ai" --pt "canal dark com ia" [--tema canal-dark]
        [--quantos 40] [--min-views 50000] [--min-likes 1000] [--razao 0.02] [--meses 18] [--min-minutos 8]

Precisa do yt-dlp. Não baixa vídeo: só lê metadados (título, canal, data, duração, views, curtidas).
Grava metodos/<tema>/fontes.md (a lista para o Fundador aprovar) e metodos/<tema>/fontes.json.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path


def achar_raiz() -> Path:
    for inicio in (Path.cwd(), Path(__file__).resolve().parent):
        for pasta in (inicio, *inicio.parents):
            if (pasta / ".lmdf").is_dir() or (pasta / "CONSTITUICAO.md").exists():
                return pasta
    return Path.cwd()


RAIZ = achar_raiz()


def slug(texto: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", texto.lower().encode("ascii", "ignore").decode()).strip("-")
    return s[:50] or "tema"


def buscar(consulta: str, quantos: int, idioma: str) -> list[dict]:
    """Pede ao yt-dlp os metadados dos resultados da busca, sem baixar nada."""
    cmd = ["yt-dlp", f"ytsearch{quantos}:{consulta}", "--dump-json", "--flat-playlist", "--no-warnings",
           "--extractor-args", "youtubetab:approximate_date"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    itens = []
    for linha in r.stdout.splitlines():
        try:
            d = json.loads(linha)
        except json.JSONDecodeError:
            continue
        d["_idioma_busca"] = idioma
        itens.append(d)
    return itens


def detalhar(video_id: str) -> dict:
    """Metadados completos de um vídeo (curtidas, inscritos, data exata)."""
    r = subprocess.run(["yt-dlp", f"https://www.youtube.com/watch?v={video_id}", "--dump-json", "--no-warnings",
                        "--skip-download"], capture_output=True, text=True)
    try:
        return json.loads(r.stdout.splitlines()[-1]) if r.stdout.strip() else {}
    except json.JSONDecodeError:
        return {}


def data_de(d: dict) -> dt.date | None:
    v = d.get("upload_date") or ""
    if re.fullmatch(r"\d{8}", v):
        return dt.date(int(v[:4]), int(v[4:6]), int(v[6:]))
    ts = d.get("timestamp") or d.get("release_timestamp")
    return dt.datetime.fromtimestamp(ts).date() if ts else None


def passa(d: dict, a) -> tuple[bool, str]:
    views = d.get("view_count") or 0
    likes = d.get("like_count") or 0
    dur = (d.get("duration") or 0) / 60
    data = data_de(d)
    limite = dt.date.today() - dt.timedelta(days=30 * a.meses)
    if views < a.min_views:
        return False, f"views {views:,} < {a.min_views:,}"
    if dur < a.min_minutos:
        return False, f"duração {dur:.0f} min < {a.min_minutos}"
    if data and data < limite:
        return False, f"publicado em {data}, antes de {limite}"
    if likes and likes < a.min_likes:
        return False, f"curtidas {likes:,} < {a.min_likes:,}"
    if likes and views and likes / views < a.razao:
        return False, f"razão curtidas/views {likes / views:.1%} < {a.razao:.0%}"
    return True, ""


def pontos(d: dict) -> float:
    """Ordem da lista: alcance, aprovação, canal grande e sinais de resultado próprio no título."""
    views = d.get("view_count") or 0
    likes = d.get("like_count") or 0
    inscritos = d.get("channel_follower_count") or 0
    p = (views ** 0.5) + (likes / max(views, 1)) * 100000 + (20000 if inscritos > 100000 else 0)
    if re.search(r"\b(results?|case study|revenue|\$[\d,]+|how i|month|days)\b", (d.get("title") or "").lower()):
        p += 15000
    if d.get("_idioma_busca") == "en":
        p *= 1.15
    return p


def main() -> int:
    p = argparse.ArgumentParser(description="Mapeia fontes do YouTube para um tema.")
    p.add_argument("consulta_en", help="a busca em inglês")
    p.add_argument("--pt", help="a busca em português (segunda rodada)")
    p.add_argument("--tema", help="slug da pasta em metodos/ (padrão: da busca em inglês)")
    p.add_argument("--quantos", type=int, default=40)
    p.add_argument("--min-views", type=int, default=50000)
    p.add_argument("--min-likes", type=int, default=1000)
    p.add_argument("--razao", type=float, default=0.02)
    p.add_argument("--meses", type=int, default=18)
    p.add_argument("--min-minutos", type=int, default=8)
    a = p.parse_args()
    if not shutil.which("yt-dlp"):
        print("ERRO: yt-dlp não está instalado (brew install yt-dlp). O passo de YouTube foi pulado.", file=sys.stderr)
        return 1
    tema = a.tema or slug(a.consulta_en)
    pasta = RAIZ / "metodos" / tema
    pasta.mkdir(parents=True, exist_ok=True)

    brutos = buscar(a.consulta_en, a.quantos, "en")
    if a.pt:
        brutos += buscar(a.pt, a.quantos // 2, "pt")
    vistos, candidatos, cortados = set(), [], []
    for d in brutos:
        vid = d.get("id")
        if not vid or vid in vistos:
            continue
        vistos.add(vid)
        if (d.get("view_count") or 0) < a.min_views:  # corte barato antes de detalhar
            cortados.append((d.get("title"), f"views {d.get('view_count') or 0:,} < {a.min_views:,}"))
            continue
        det = detalhar(vid) or d
        det["_idioma_busca"] = d["_idioma_busca"]
        ok, motivo = passa(det, a)
        (candidatos if ok else cortados).append(det if ok else (det.get("title"), motivo))
    candidatos.sort(key=pontos, reverse=True)

    (pasta / "fontes.json").write_text(json.dumps(candidatos, ensure_ascii=False, indent=1), encoding="utf-8")
    hoje = dt.date.today().isoformat()
    linhas = [f"# Fontes · {tema}", "", f"> Mapeadas em {hoje} por `buscar_fontes.py`. Busca EN: \"{a.consulta_en}\""
              + (f" · PT: \"{a.pt}\"" if a.pt else "") + f". Filtros: views ≥ {a.min_views:,}, curtidas ≥ {a.min_likes:,}, "
              f"razão ≥ {a.razao:.0%}, até {a.meses} meses, ≥ {a.min_minutos} min.",
              "> **O Fundador aprova esta lista antes do estudo.** Marque [x] no que entra; risque o que sai; acrescente",
              "> documentação oficial, livros e artigos nas linhas em branco do fim.", "",
              "| Entra | # | Título | Canal | Data | Min | Views | Curtidas | Idioma | Link |", "|---|---|---|---|---|---|---|---|---|---|"]
    for i, d in enumerate(candidatos, 1):
        data = data_de(d)
        linhas.append(f"| [ ] | {i} | {(d.get('title') or '')[:70]} | {(d.get('channel') or d.get('uploader') or '')[:30]} | "
                      f"{data or '?'} | {int((d.get('duration') or 0) / 60)} | {d.get('view_count') or 0:,} | "
                      f"{d.get('like_count') or 0:,} | {d['_idioma_busca']} | https://youtu.be/{d.get('id')} |")
    linhas += ["", "## Fora de vídeo (acrescentar à mão)", "", "| Entra | Tipo | Título | Link | Por quê |", "|---|---|---|---|---|",
               "| [ ] | documentação oficial | | | |", "| [ ] | livro | | | |", "| [ ] | artigo | | | |", "",
               f"## Cortados pelos filtros ({len(cortados)})", ""]
    linhas += [f"- {t} · {m}" for t, m in cortados[:40]]
    (pasta / "fontes.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"{len(candidatos)} fonte(s) na lista, {len(cortados)} cortada(s). Lista para aprovar: metodos/{tema}/fontes.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
