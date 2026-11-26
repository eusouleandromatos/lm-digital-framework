#!/usr/bin/env python3
"""Refaz conhecimento/indice.md a partir do cabeçalho de cada nota em conhecimento/notas/.

Uso (na raiz do repositório):
    python3 skills/aprender/scripts/indexar.py

Só usa a biblioteca padrão do Python. Notas sem cabeçalho válido entram numa
lista de avisos no fim do índice, para ninguém perder uma nota mal formatada.
"""
from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

CAMPOS = ("assunto", "pergunta", "area", "aprendido_em", "revisar_em", "confianca")


def achar_raiz() -> Path:
    """Raiz da instalação: a pasta (ou a mais próxima acima) que tem .lmdf/ ou CONSTITUICAO.md.
    Procura a partir da pasta atual e, se não achar, a partir do próprio script."""
    for inicio in (Path.cwd(), Path(__file__).resolve().parent):
        for pasta in (inicio, *inicio.parents):
            if (pasta / ".lmdf").is_dir() or (pasta / "CONSTITUICAO.md").exists():
                return pasta
    return Path.cwd()


def ler_cabecalho(texto: str) -> dict[str, str] | None:
    if not texto.startswith("---"):
        return None
    partes = texto.split("---", 2)
    if len(partes) < 3:
        return None
    dados: dict[str, str] = {}
    for linha in partes[1].splitlines():
        if ":" not in linha or linha.strip().startswith("#"):
            continue
        chave, valor = linha.split(":", 1)
        valor = valor.split(" #", 1)[0].strip().strip('"').strip("'")
        dados[chave.strip()] = valor
    return dados


def celula(valor: str) -> str:
    return valor.replace("|", "/").strip() or "-"


def main() -> int:
    raiz = achar_raiz()
    (raiz / "conhecimento" / "notas").mkdir(parents=True, exist_ok=True)
    pasta = raiz / "conhecimento" / "notas"
    indice = raiz / "conhecimento" / "indice.md"
    hoje = dt.date.today().isoformat()

    linhas, avisos = [], []
    for nota in sorted(pasta.glob("*.md")):
        dados = ler_cabecalho(nota.read_text(encoding="utf-8"))
        if not dados or not all(dados.get(c) for c in ("assunto", "pergunta")):
            avisos.append(f"- `{nota.name}`: cabeçalho ausente ou sem assunto e pergunta")
            continue
        vencida = dados.get("revisar_em", "9999") < hoje
        marca = " ⚠️ revisar" if vencida else ""
        linhas.append(
            f"| {celula(dados.get('assunto', ''))} | {celula(dados.get('pergunta', ''))} "
            f"| [{nota.stem}](notas/{nota.name}) | {celula(dados.get('area', ''))} "
            f"| {celula(dados.get('aprendido_em', ''))} | {celula(dados.get('revisar_em', ''))}{marca} "
            f"| {celula(dados.get('confianca', ''))} |"
        )

    corpo = [
        "# Índice do conhecimento",
        "",
        f"> Gerado por `skills/aprender/scripts/indexar.py` em {hoje}. Não edite à mão: rode o script.",
        "",
        "| Assunto | Pergunta | Nota | Área | Aprendido em | Revisar em | Confiança |",
        "|---|---|---|---|---|---|---|",
    ]
    corpo += linhas or ["| - | - | - | - | - | - | - |", "", "Nenhuma nota ainda."]
    if avisos:
        corpo += ["", "## Notas com problema", *avisos]
    indice.write_text("\n".join(corpo) + "\n", encoding="utf-8")
    print(f"Índice refeito: {len(linhas)} nota(s), {len(avisos)} aviso(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
