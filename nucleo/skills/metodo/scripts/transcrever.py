#!/usr/bin/env python3
"""Traz o texto de uma fonte para a camada privada, para o subagente estudar.

Uso (na raiz da empresa):
    transcrever.py <url do YouTube> --tema canal-dark        legenda (pt/en, inclusive automática); sem legenda, whisper local
    transcrever.py <arquivo.pdf|.txt|.md> --tema canal-dark  copia o texto

Grava conhecimento/fontes/<tema>/<id>.transcricao.txt e imprime o caminho e o tamanho em palavras.
A transcrição é material de terceiro: fica só até a ficha de fonte ser escrita, e depois é apagada (regras-de-extracao.md).
"""
from __future__ import annotations

import argparse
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


def limpar_vtt(texto: str) -> str:
    """Tira os tempos e as repetições da legenda, mantendo só as falas."""
    linhas, vistas = [], set()
    for l in texto.splitlines():
        l = re.sub(r"<[^>]+>", "", l).strip()
        if not l or l.startswith(("WEBVTT", "Kind:", "Language:", "NOTE")) or re.match(r"^\d+$", l) or "-->" in l:
            continue
        if l != (linhas[-1] if linhas else None) and l not in vistas:
            linhas.append(l); vistas.add(l)
    return "\n".join(linhas)


def youtube(url: str, destino: Path) -> tuple[Path, str]:
    if not shutil.which("yt-dlp"):
        raise SystemExit("ERRO: yt-dlp não está instalado (brew install yt-dlp).")
    meta = subprocess.run(["yt-dlp", url, "--dump-json", "--skip-download", "--no-warnings"], capture_output=True, text=True)
    d = json.loads(meta.stdout.splitlines()[-1]) if meta.stdout.strip() else {}
    vid = d.get("id") or re.sub(r"\W+", "", url)[-11:]
    base = destino / f"yt-{vid}"
    subprocess.run(["yt-dlp", url, "--skip-download", "--write-subs", "--write-auto-subs", "--sub-langs", "pt.*,en.*",
                    "--sub-format", "vtt", "--no-warnings", "-o", str(base)], capture_output=True, text=True)
    vtts = sorted(destino.glob(f"yt-{vid}*.vtt"), key=lambda p: (".pt" not in p.name, p.name))
    saida = destino / f"yt-{vid}.transcricao.txt"
    cabecalho = (f"# {d.get('title')}\n# canal: {d.get('channel') or d.get('uploader')} · publicado: {d.get('upload_date')} · "
                 f"{int((d.get('duration') or 0) / 60)} min · views: {d.get('view_count')} · curtidas: {d.get('like_count')}\n# {url}\n\n")
    if vtts:
        texto = limpar_vtt(vtts[0].read_text(encoding="utf-8", errors="ignore"))
        for v in vtts:
            v.unlink()
        saida.write_text(cabecalho + texto, encoding="utf-8")
        return saida, "legenda"
    if not shutil.which("whisper"):
        raise SystemExit("ERRO: o vídeo não tem legenda e o whisper não está instalado. Instale o whisper ou escolha outra fonte.")
    audio = destino / f"yt-{vid}.m4a"
    subprocess.run(["yt-dlp", url, "-f", "bestaudio[ext=m4a]/bestaudio", "-o", str(audio), "--no-warnings"], capture_output=True)
    subprocess.run(["whisper", str(audio), "--model", "small", "--output_format", "txt", "--output_dir", str(destino),
                    "--language", "pt" if (d.get("language") or "").startswith("pt") else "en"], capture_output=True)
    txt = destino / f"yt-{vid}.txt"
    saida.write_text(cabecalho + (txt.read_text(encoding="utf-8") if txt.exists() else ""), encoding="utf-8")
    for f in (audio, txt):
        if f.exists():
            f.unlink()
    return saida, "whisper"


def arquivo(caminho: Path, destino: Path) -> tuple[Path, str]:
    saida = destino / f"{caminho.stem}.transcricao.txt"
    if caminho.suffix.lower() == ".pdf":
        r = subprocess.run(["pdftotext", "-layout", str(caminho), "-"], capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit("ERRO: para PDF é preciso o pdftotext (brew install poppler).")
        saida.write_text(r.stdout, encoding="utf-8")
    else:
        saida.write_text(caminho.read_text(encoding="utf-8", errors="ignore"), encoding="utf-8")
    return saida, "arquivo"


def main() -> int:
    p = argparse.ArgumentParser(description="Traz o texto de uma fonte para a camada privada.")
    p.add_argument("fonte", help="url do YouTube ou caminho de arquivo")
    p.add_argument("--tema", required=True, help="slug da pasta em conhecimento/fontes/")
    a = p.parse_args()
    destino = RAIZ / "conhecimento" / "fontes" / a.tema
    destino.mkdir(parents=True, exist_ok=True)
    if re.match(r"https?://", a.fonte):
        saida, como = youtube(a.fonte, destino)
    else:
        saida, como = arquivo(Path(a.fonte).expanduser(), destino)
    palavras = len(saida.read_text(encoding="utf-8").split())
    print(f"{saida.relative_to(RAIZ)} · {palavras:,} palavras · via {como}")
    print("Lembrete: escreva a ficha de fonte e apague esta transcrição (regras-de-extracao.md).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
