#!/usr/bin/env python3
"""Grava memórias do LM Digital Framework com a data de hoje, na seção certa.

Uso (na raiz do repositório):
    registrar.py decisao        --texto T --por QUEM --porque MOTIVO
    registrar.py correcao       --agente PASTA --texto T --regra R
    registrar.py licao          --agente PASTA --texto T --regra R
    registrar.py preferencia    --agente PASTA --texto T --onde ONDE
    registrar.py regra-de-skill --skill NOME --texto T --regra R
    registrar.py substituir     --arquivo CAMINHO --antigo TRECHO --novo TEXTO
    registrar.py diario         [--feito T] [--decidido T] [--pendente T]

Só usa a biblioteca padrão. Nunca apaga linhas: `substituir` risca a antiga e aponta para a nova.
"""
from __future__ import annotations

import argparse
import datetime as dt
import sys
from pathlib import Path

def achar_raiz() -> Path:
    """Raiz da instalação: a pasta (ou a mais próxima acima) que tem .lmdf/ ou CONSTITUICAO.md.
    Procura a partir da pasta atual e, se não achar, a partir do próprio script."""
    for inicio in (Path.cwd(), Path(__file__).resolve().parent):
        for pasta in (inicio, *inicio.parents):
            if (pasta / ".lmdf").is_dir() or (pasta / "CONSTITUICAO.md").exists():
                return pasta
    return Path.cwd()


RAIZ = achar_raiz()
HOJE = dt.date.today().isoformat()

SECOES_DO_AGENTE = {
    "correcao": "## Correções do Fundador",
    "licao": "## Lições aprendidas",
    "preferencia": "## Preferências registradas",
}


def erro(mensagem: str) -> int:
    print(f"ERRO: {mensagem}", file=sys.stderr)
    return 1


def inserir_na_secao(arquivo: Path, titulo: str, linha: str) -> None:
    """Insere `linha` no fim da seção `titulo` (antes do próximo '## ' ou do fim do arquivo)."""
    linhas = arquivo.read_text(encoding="utf-8").splitlines()
    try:
        inicio = next(i for i, l in enumerate(linhas) if l.strip() == titulo)
    except StopIteration:
        linhas += ["", titulo]
        inicio = len(linhas) - 1
    fim = next((i for i in range(inicio + 1, len(linhas)) if linhas[i].startswith("## ")), len(linhas))
    while fim > inicio + 1 and not linhas[fim - 1].strip():
        fim -= 1
    linhas.insert(fim, linha)
    arquivo.write_text("\n".join(linhas) + "\n", encoding="utf-8")


def cmd_decisao(a) -> int:
    arquivo = RAIZ / "memoria" / "decisoes.md"
    linhas = arquivo.read_text(encoding="utf-8").splitlines()
    linhas = [l for l in linhas if not l.startswith("Nenhuma decisão")]
    while linhas and not linhas[-1].strip():
        linhas.pop()
    linhas += ["", f"- {HOJE} · {a.texto} · {a.por} · {a.porque}"]
    arquivo.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"Decisão gravada em {arquivo.relative_to(RAIZ)}")
    return 0


def cmd_agente(a, tipo: str, extra: str) -> int:
    arquivo = RAIZ / "agentes" / a.agente / "memoria.md"
    if not arquivo.exists():
        return erro(f"agente '{a.agente}' não tem memoria.md em agentes/{a.agente}/")
    inserir_na_secao(arquivo, SECOES_DO_AGENTE[tipo], f"- {HOJE} · {a.texto} · {extra}")
    print(f"{tipo.capitalize()} gravada em {arquivo.relative_to(RAIZ)}")
    return 0


def cmd_regra_de_skill(a) -> int:
    """Skill da empresa (skills/): grava na própria SKILL.md.
    Skill do núcleo (.lmdf/skills/): grava em aprendizado/<skill>.md, que a atualização nunca apaga."""
    da_empresa = RAIZ / "skills" / a.skill / "SKILL.md"
    do_nucleo = RAIZ / ".lmdf" / "skills" / a.skill / "SKILL.md"
    linha = f"- {HOJE} · {a.texto} · {a.regra}"
    if da_empresa.exists():
        inserir_na_secao(da_empresa, "## Regras aprendidas", linha)
        print(f"Regra gravada em {da_empresa.relative_to(RAIZ)}")
        return 0
    if do_nucleo.exists():
        arquivo = RAIZ / "aprendizado" / f"{a.skill}.md"
        if not arquivo.exists():
            arquivo.parent.mkdir(parents=True, exist_ok=True)
            arquivo.write_text(f"# Regras aprendidas · {a.skill}\n\n## Regras aprendidas\n", encoding="utf-8")
        inserir_na_secao(arquivo, "## Regras aprendidas", linha)
        print(f"Regra gravada em {arquivo.relative_to(RAIZ)} (skill do núcleo)")
        return 0
    return erro(f"skill '{a.skill}' não encontrada em skills/ nem em .lmdf/skills/")


def cmd_substituir(a) -> int:
    arquivo = (RAIZ / a.arquivo).resolve()
    if RAIZ not in arquivo.parents or not arquivo.exists():
        return erro("arquivo inexistente ou fora do repositório")
    linhas = arquivo.read_text(encoding="utf-8").splitlines()
    achadas = [i for i, l in enumerate(linhas) if a.antigo in l and not l.lstrip().startswith("- ~~")]
    if len(achadas) != 1:
        return erro(f"o trecho aparece em {len(achadas)} linha(s); use um trecho que apareça em exatamente 1")
    i = achadas[0]
    original = linhas[i].lstrip("- ").rstrip()
    linhas[i] = f"- ~~{original}~~ → substituída por {HOJE} · {a.novo}"
    arquivo.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"Regra substituída em {arquivo.relative_to(RAIZ)} (a antiga continua riscada)")
    return 0


def cmd_diario(a) -> int:
    arquivo = RAIZ / "memoria" / "diario" / f"{HOJE}.md"
    if not arquivo.exists():
        modelo = Path(__file__).resolve().parents[1] / "assets" / "diario.md"
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_text(modelo.read_text(encoding="utf-8").replace("AAAA-MM-DD", HOJE), encoding="utf-8")
    gravou = False
    for titulo, valor in (("## Feito", a.feito), ("## Decidido", a.decidido), ("## Pendente", a.pendente)):
        if valor:
            inserir_na_secao(arquivo, titulo, f"- {valor}")
            gravou = True
    if not gravou:
        return erro("informe pelo menos --feito, --decidido ou --pendente")
    print(f"Diário atualizado: {arquivo.relative_to(RAIZ)}")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description="Grava memórias com a data de hoje.")
    sub = p.add_subparsers(dest="comando", required=True)

    s = sub.add_parser("decisao"); s.add_argument("--texto", required=True); s.add_argument("--por", required=True); s.add_argument("--porque", required=True)
    for nome in ("correcao", "licao"):
        s = sub.add_parser(nome); s.add_argument("--agente", required=True); s.add_argument("--texto", required=True); s.add_argument("--regra", required=True)
    s = sub.add_parser("preferencia"); s.add_argument("--agente", required=True); s.add_argument("--texto", required=True); s.add_argument("--onde", required=True)
    s = sub.add_parser("regra-de-skill"); s.add_argument("--skill", required=True); s.add_argument("--texto", required=True); s.add_argument("--regra", required=True)
    s = sub.add_parser("substituir"); s.add_argument("--arquivo", required=True); s.add_argument("--antigo", required=True); s.add_argument("--novo", required=True)
    s = sub.add_parser("diario"); s.add_argument("--feito"); s.add_argument("--decidido"); s.add_argument("--pendente")

    a = p.parse_args()
    if a.comando == "decisao":
        return cmd_decisao(a)
    if a.comando in ("correcao", "licao"):
        return cmd_agente(a, a.comando, a.regra)
    if a.comando == "preferencia":
        return cmd_agente(a, "preferencia", a.onde)
    if a.comando == "regra-de-skill":
        return cmd_regra_de_skill(a)
    if a.comando == "substituir":
        return cmd_substituir(a)
    return cmd_diario(a)


if __name__ == "__main__":
    sys.exit(main())
