#!/usr/bin/env python3
"""LM Digital Framework · Second Brain (o cérebro da empresa, em localhost).

Mostra tudo o que a empresa aprendeu, lendo a própria pasta (nada é duplicado):
métodos (playbooks), especialidades e cargos (skills), casos, notas com fonte, regras aprendidas, a empresa e o time.

Uso:  python3 .lmdf/lmdf.py cerebro [--porta 4777] [--sem-abrir]
Só biblioteca padrão. Só escuta em 127.0.0.1. Não grava nada: é leitura.
"""
from __future__ import annotations

import datetime as dt
import json
import mimetypes
import re
import sys
import urllib.parse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

AQUI = Path(__file__).resolve().parent
WEB = AQUI / "web"


def achar_raiz() -> Path:
    for inicio in (Path.cwd(), AQUI):
        for pasta in (inicio, *inicio.parents):
            if (pasta / ".lmdf").is_dir() and (pasta / "agentes").is_dir():
                return pasta
    raise SystemExit("ERRO: rode dentro da pasta de uma empresa instalada.")


RAIZ = achar_raiz()

# categoria -> (título, pasta(s), padrão de arquivo, ícone)
CATEGORIAS = [
    ("metodos", "Métodos da casa", ["metodos"], "PLAYBOOK.md", "compass"),
    ("especialidades", "Especialidades", ["skills", ".lmdf/skills"], "SKILL.md", "spark"),
    ("casos", "Casos", ["casos"], "CASO.md", "trophy"),
    ("notas", "Notas com fonte", ["conhecimento/notas"], "*.md", "book"),
    ("regras", "Regras aprendidas", ["aprendizado"], "*.md", "shield"),
    ("time", "Time", ["agentes"], "ficha.md", "user"),
    ("empresa", "A empresa", ["empresa"], "*.md", "building"),
    ("entregas", "Entregas", ["entregas"], "*.md", "file"),
]


def frontmatter(texto: str) -> tuple[dict, str]:
    if not texto.startswith("---"):
        return {}, texto
    partes = texto.split("---", 2)
    if len(partes) < 3:
        return {}, texto
    dados = {}
    for linha in partes[1].splitlines():
        if ":" in linha and not linha.strip().startswith("#"):
            k, v = linha.split(":", 1)
            dados[k.strip()] = v.split(" #", 1)[0].strip().strip('"').strip("'")
    return dados, partes[2]


def titulo_de(corpo: str, caminho: Path, dados: dict) -> str:
    for chave in ("titulo", "title", "tema", "assunto", "rotina", "nome"):
        if dados.get(chave) and not dados[chave].startswith("["):
            return dados[chave]
    m = re.search(r"^#\s+(.+)$", corpo, re.M)
    if m:
        return re.sub(r"[`*]", "", m.group(1)).strip()
    if dados.get("name"):
        return dados["name"].replace("-", " ").capitalize()
    return caminho.parent.name if caminho.name in ("SKILL.md", "PLAYBOOK.md", "CASO.md", "ficha.md") else caminho.stem


def limpar_md(texto: str) -> str:
    texto = re.sub(r"<!--.*?-->", "", texto, flags=re.S)
    texto = re.sub(r"[*`_~]+", "", texto)
    texto = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", texto)
    texto = re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", texto, flags=re.M)
    return re.sub(r"\s+", " ", texto).strip()


def resumo_de(corpo: str, dados: dict) -> str:
    if dados.get("description"):
        return limpar_md(dados["description"])[:240]
    linhas = [l.strip() for l in corpo.splitlines() if l.strip() and not l.startswith(("#", "|", "<!--", ">", "---"))]
    return limpar_md(" ".join(linhas))[:240] if linhas else ""


def estado_de(dados: dict, caminho: Path) -> str:
    for k in ("status", "estado"):
        if dados.get(k):
            return dados[k]
    return ""


def listar() -> dict:
    hoje = dt.date.today()
    saida = {"empresa": RAIZ.name, "gerado_em": dt.datetime.now().isoformat(timespec="minutes"), "categorias": []}
    for slug, titulo, pastas, padrao, icone in CATEGORIAS:
        itens = []
        for pasta in pastas:
            base = RAIZ / pasta
            if not base.is_dir():
                continue
            arquivos = base.rglob(padrao) if padrao != "*.md" else [p for p in base.rglob("*.md") if p.name not in ("README.md", "indice.md") and "_modelo" not in str(p)]
            for p in sorted(arquivos):
                if "_modelo" in p.parts or "/lidos/" in str(p) or p.name.startswith("_"):
                    continue
                if slug == "time" and p.parent.name == "_modelo":
                    continue
                try:
                    texto = p.read_text(encoding="utf-8", errors="ignore")
                except OSError:
                    continue
                dados, corpo = frontmatter(texto)
                if slug == "especialidades" and p.parent.name.startswith("cargo-"):
                    continue  # cargos aparecem em "Time", pela ficha
                st = p.stat()
                item = {
                    "caminho": str(p.relative_to(RAIZ)),
                    "titulo": titulo_de(corpo, p, dados),
                    "resumo": resumo_de(corpo, dados),
                    "estado": estado_de(dados, p),
                    "dono": dados.get("dono") or dados.get("cargo") or dados.get("area") or "",
                    "data": dados.get("atualizado_em") or dados.get("criado_em") or dados.get("aprendido_em") or dados.get("data") or dt.date.fromtimestamp(st.st_mtime).isoformat(),
                    "revisar_em": dados.get("revisar_em", ""),
                    "capa": dados.get("capa", ""),
                    "palavras": len(corpo.split()),
                    "modificado": dt.datetime.fromtimestamp(st.st_mtime).isoformat(timespec="minutes"),
                    "nucleo": str(p.relative_to(RAIZ)).startswith(".lmdf/"),
                    "fonte": dados.get("fonte", ""),
                    "confianca": dados.get("confianca", ""),
                }
                if slug == "time":
                    item["cargo"] = dados.get("cargo", ""); item["sigla"] = dados.get("sigla", ""); item["nome"] = dados.get("nome", "")
                    item["titulo"] = f"{dados.get('nome', '')} · {dados.get('sigla') or dados.get('cargo', '')}".strip(" ·")
                    item["estado"] = dados.get("status", "")
                itens.append(item)
        saida["categorias"].append({"slug": slug, "titulo": titulo, "icone": icone, "itens": itens})
    # painel
    todos = [i for c in saida["categorias"] for i in c["itens"]]
    semana = hoje - dt.timedelta(days=7)
    saida["painel"] = {
        "total": len(todos),
        "semana": sorted([i for i in todos if i["modificado"][:10] >= semana.isoformat()], key=lambda i: i["modificado"], reverse=True)[:12],
        "revisar": sorted([i for i in todos if i["revisar_em"] and i["revisar_em"] <= (hoje + dt.timedelta(days=14)).isoformat()], key=lambda i: i["revisar_em"])[:8],
        "por_categoria": {c["slug"]: len(c["itens"]) for c in saida["categorias"]},
    }
    estado = RAIZ / "memoria" / "estado.md"
    if estado.exists():
        _, corpo = frontmatter(estado.read_text(encoding="utf-8", errors="ignore"))
        m = re.search(r"## Onde estamos\n(.+?)(\n## |\Z)", corpo, re.S)
        saida["painel"]["onde_estamos"] = (m.group(1).strip() if m else corpo.strip())[:600]
    pedidos = RAIZ / "memoria" / "pedidos.json"
    if pedidos.exists():
        try:
            lista = json.loads(pedidos.read_text(encoding="utf-8"))
            saida["painel"]["pedidos_abertos"] = [p for p in lista if p.get("status") not in ("feito", "cancelado")][:8]
        except json.JSONDecodeError:
            pass
    ident = RAIZ / "empresa" / "0-identidade.md"
    if ident.exists():
        m = re.search(r"\*\*Empresa:\*\*\s*(.+)", ident.read_text(encoding="utf-8", errors="ignore"))
        if m and "a definir" not in m.group(1):
            saida["empresa"] = m.group(1).strip()
        m = re.search(r"\*\*Fundador e Presidente:\*\*\s*(.+)", ident.read_text(encoding="utf-8", errors="ignore"))
        if m and "a definir" not in m.group(1):
            saida["fundador"] = m.group(1).strip()
    return saida


def seguro(rel: str) -> Path | None:
    p = (RAIZ / rel).resolve()
    try:
        p.relative_to(RAIZ)
    except ValueError:
        return None
    if any(parte in ("cofre", ".env", ".git") or parte.startswith(".env") for parte in p.parts):
        return None
    return p if p.is_file() else None


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(WEB), **k)

    def log_message(self, *a):  # silêncio
        pass

    def _json(self, dados, status=200):
        corpo = json.dumps(dados, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        url = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(url.query)
        if url.path == "/api/indice":
            return self._json(listar())
        if url.path == "/api/doc":
            p = seguro(q.get("p", [""])[0])
            if not p:
                return self._json({"erro": "arquivo não encontrado"}, 404)
            texto = p.read_text(encoding="utf-8", errors="ignore")
            dados, corpo = frontmatter(texto)
            return self._json({"caminho": str(p.relative_to(RAIZ)), "dados": dados, "corpo": corpo})
        if url.path == "/arquivo":
            p = seguro(q.get("p", [""])[0])
            if not p:
                self.send_error(404); return
            tipo = mimetypes.guess_type(str(p))[0] or "application/octet-stream"
            dados = p.read_bytes()
            self.send_response(200); self.send_header("Content-Type", tipo); self.send_header("Content-Length", str(len(dados))); self.end_headers()
            self.wfile.write(dados); return
        if url.path in ("/", ""):
            self.path = "/index.html"
        return super().do_GET()


def main() -> int:
    import argparse, webbrowser
    ap = argparse.ArgumentParser(description="Second Brain da empresa em localhost")
    ap.add_argument("--porta", type=int, default=4777)
    ap.add_argument("--sem-abrir", action="store_true")
    a = ap.parse_args()
    servidor = ThreadingHTTPServer(("127.0.0.1", a.porta), Handler)
    print(f"Second Brain · {RAIZ.name} · http://localhost:{a.porta}  (Ctrl+C para parar)")
    if not a.sem_abrir:
        webbrowser.open(f"http://localhost:{a.porta}")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nSecond Brain parado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
