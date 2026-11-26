#!/usr/bin/env python3
"""Valida uma skill contra o padrão do LM Digital Framework (references/padrao-de-skill.md).

Uso:
    python3 skills/contratar-especialista/scripts/validar_skill.py skills/<nome>
    python3 skills/contratar-especialista/scripts/validar_skill.py --todas

Erros impedem a skill de entrar no catálogo. Avisos são recomendações.
Só usa a biblioteca padrão do Python.
"""
from __future__ import annotations

import re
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
CAMPOS_ACEITOS = {"name", "description", "license", "allowed-tools", "metadata", "compatibility"}
METADATA_OBRIGATORIO = ("dono", "area", "versao", "verificado_em")
BLOCO_DO_GRADER = "---\ntype:"


def ler_cabecalho(texto: str) -> tuple[dict, dict] | None:
    """Lê o cabeçalho YAML simples (chaves de 1º nível e o bloco metadata de 2º nível)."""
    m = re.match(r"^---\n(.*?)\n---", texto, re.DOTALL)
    if not m:
        return None
    topo, meta, dentro_de_metadata = {}, {}, False
    for linha in m.group(1).splitlines():
        if not linha.strip() or linha.lstrip().startswith("#"):
            continue
        recuada = linha.startswith((" ", "\t"))
        chave, _, valor = linha.strip().partition(":")
        valor = valor.strip().strip('"').strip("'")
        if recuada and dentro_de_metadata:
            meta[chave.strip()] = valor
        else:
            topo[chave.strip()] = valor
            dentro_de_metadata = chave.strip() == "metadata"
    return topo, meta


def validar(pasta: Path) -> tuple[list[str], list[str]]:
    erros, avisos = [], []
    skill = pasta / "SKILL.md"
    if not skill.exists():
        return [f"{pasta.name}: falta SKILL.md"], []

    extras = [p for p in pasta.rglob("SKILL.md") if p != skill and "evals" not in p.relative_to(pasta).parts[:1]]
    if extras:
        erros.append(f"mais de um SKILL.md: {', '.join(str(p.relative_to(pasta)) for p in extras)}")

    texto = skill.read_text(encoding="utf-8")
    lido = ler_cabecalho(texto)
    if not lido:
        return erros + ["cabeçalho (frontmatter) ausente ou mal formatado"], avisos
    topo, meta = lido

    for chave in sorted(set(topo) - CAMPOS_ACEITOS):
        erros.append(f"campo não aceito no cabeçalho: '{chave}' (use metadata)")

    nome = topo.get("name", "")
    if not nome:
        erros.append("falta 'name'")
    else:
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", nome):
            erros.append(f"name '{nome}' fora do padrão: minúsculas, números e hífen simples")
        if len(nome) > 64:
            erros.append("name com mais de 64 caracteres")
        if nome != pasta.name:
            erros.append(f"name '{nome}' diferente do nome da pasta '{pasta.name}'")

    desc = topo.get("description", "")
    if not desc:
        erros.append("falta 'description'")
    else:
        if len(desc) > 1024:
            erros.append(f"description com {len(desc)} caracteres (máximo 1024)")
        if "<" in desc or ">" in desc:
            erros.append("description não pode ter os sinais de menor e maior")
        if len(desc) < 120:
            avisos.append("description curta: diga o que faz e em que situações usar")
        if "use" not in desc.lower():
            avisos.append("description não diz quando usar (ex.: 'Use sempre que...')")

    for campo in METADATA_OBRIGATORIO:
        if not meta.get(campo):
            erros.append(f"falta metadata.{campo}")
    if meta.get("verificado_em") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", meta["verificado_em"]):
        erros.append("metadata.verificado_em deve estar no formato AAAA-MM-DD")

    linhas = texto.count("\n")
    if linhas > 500:
        avisos.append(f"SKILL.md com {linhas} linhas: mova conteúdo para references/")
    if "## Regras aprendidas" not in texto:
        erros.append("falta a seção '## Regras aprendidas'")

    for ref in re.findall(r"`((?:references|assets|scripts)/[^`\s]+)`", texto):
        if "[" in ref:
            continue
        if not (pasta / ref).exists():
            erros.append(f"o corpo cita '{ref}', que não existe")

    casos = [c for c in (pasta / "evals").glob("*") if c.is_dir()] if (pasta / "evals").exists() else []
    if len(casos) < 2:
        erros.append(f"{len(casos)} caso(s) de teste em evals/ (mínimo 2)")
    for caso in casos:
        for arquivo in ("prompt.md", "case.yaml"):
            if not (caso / arquivo).exists():
                erros.append(f"evals/{caso.name}: falta {arquivo}")
        graders = list((caso / "graders").glob("*.md")) if (caso / "graders").exists() else []
        if not graders:
            erros.append(f"evals/{caso.name}: falta pelo menos um arquivo em graders/")
        for g in graders:
            if not g.read_text(encoding="utf-8").startswith(BLOCO_DO_GRADER):
                erros.append(f"evals/{caso.name}/graders/{g.name}: falta o bloco 'type: llm' no topo")
        yaml = (caso / "case.yaml").read_text(encoding="utf-8") if (caso / "case.yaml").exists() else ""
        if yaml and f"name: {caso.name}" not in yaml:
            erros.append(f"evals/{caso.name}: o name do case.yaml deve ser igual ao nome da pasta")
        if yaml and 'schema_version: "1.1"' not in yaml:
            erros.append(f"evals/{caso.name}: case.yaml precisa de schema_version: \"1.1\" entre aspas")
    return erros, avisos


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 1
    if sys.argv[1] == "--todas":
        pastas = sorted(
            p
            for base in (RAIZ / "skills", RAIZ / ".lmdf" / "skills", RAIZ / "nucleo" / "skills")
            if base.is_dir()
            for p in base.iterdir()
            if p.is_dir() and (p / "SKILL.md").exists()
        )
    else:
        pastas = [Path(sys.argv[1]).resolve()]
    falhou = False
    for pasta in pastas:
        erros, avisos = validar(pasta)
        estado = "OK" if not erros else "FALHOU"
        print(f"[{estado}] {pasta.name}")
        for e in erros:
            print(f"   erro:  {e}")
        for a in avisos:
            print(f"   aviso: {a}")
        falhou = falhou or bool(erros)
    return 1 if falhou else 0


if __name__ == "__main__":
    sys.exit(main())
