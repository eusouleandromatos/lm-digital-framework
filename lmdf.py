#!/usr/bin/env python3
"""LM Digital Framework · instalador.

Comandos:
    python3 lmdf.py instalar DESTINO          faz o cadastro rápido (4 perguntas) e instala numa pasta nova
    python3 lmdf.py instalar DESTINO --sim    instala aceitando as respostas padrão
    python3 .lmdf/lmdf.py atualizar           troca só o núcleo (.lmdf/); nunca mexe nos dados da empresa
    python3 .lmdf/lmdf.py areas               lista as áreas instaladas e as disponíveis
    python3 .lmdf/lmdf.py areas --manter marketing,financas            mostra o que sairia
    python3 .lmdf/lmdf.py areas --manter marketing,financas --confirmar  remove as outras
    python3 .lmdf/lmdf.py areas --adicionar design                     traz uma área de volta
    python3 .lmdf/lmdf.py nichos              lista os nichos (pacotes de profissão) instalados e disponíveis
    python3 .lmdf/lmdf.py nichos --adicionar gestao-condominial        baixa o pacote do nicho
    python3 .lmdf/lmdf.py nichos --remover gestao-condominial --confirmar
    python3 .lmdf/lmdf.py sincronizar         religa as skills em .claude/skills e .agents/skills
    python3 lmdf.py verificar-pacotes         (no repositório-fonte) valida os pacotes, lista informação vencida e refaz o índice
    python3 .lmdf/lmdf.py status              versão, áreas e skills

Regra: tudo o que é da empresa (empresa/, memoria/, conhecimento/, aprendizado/, agentes/,
organizacao/, skills/) é da empresa. O instalador cria essas pastas uma vez e depois não toca mais nelas.
Só usa a biblioteca padrão do Python.
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent

# ---------------------------------------------------------------- utilidades

def erro(msg: str) -> int:
    print(f"ERRO: {msg}", file=sys.stderr)
    return 1


def origem_de(destino: Path) -> Path:
    """De onde vêm núcleo e áreas: a pasta deste script (no repositório-fonte) ou a registrada na instalação."""
    if (AQUI / "nucleo").is_dir():
        return AQUI
    arquivo = destino / ".lmdf" / "origem"
    if arquivo.exists():
        caminho = Path(arquivo.read_text(encoding="utf-8").strip())
        if (caminho / "nucleo").is_dir():
            return caminho
    raise SystemExit(erro("não achei o repositório-fonte do framework. Clone-o de novo e rode o comando de lá."))


def destino_de(argumento: str | None) -> Path:
    if argumento:
        return Path(argumento).expanduser().resolve()
    for pasta in (Path.cwd(), *Path.cwd().parents):
        if (pasta / ".lmdf").is_dir():
            return pasta
    if AQUI.name == ".lmdf":
        return AQUI.parent
    raise SystemExit(erro("esta pasta não tem uma instalação (.lmdf/). Informe a pasta: --pasta CAMINHO"))


def copiar_se_nao_existe(fonte: Path, alvo: Path) -> None:
    if alvo.exists():
        return
    alvo.parent.mkdir(parents=True, exist_ok=True)
    if fonte.is_dir():
        shutil.copytree(fonte, alvo)
    else:
        shutil.copy2(fonte, alvo)


def trocar(fonte: Path, alvo: Path) -> None:
    """Substitui um item do núcleo (.lmdf/) pela versão da fonte."""
    if alvo.is_dir() and not alvo.is_symlink():
        shutil.rmtree(alvo)
    elif alvo.exists() or alvo.is_symlink():
        alvo.unlink()
    alvo.parent.mkdir(parents=True, exist_ok=True)
    if fonte.is_dir():
        shutil.copytree(fonte, alvo, ignore=shutil.ignore_patterns("__pycache__"))
    else:
        shutil.copy2(fonte, alvo)


def versao(pasta: Path) -> str:
    for nome in ("VERSAO", "versao"):
        arquivo = pasta / nome
        if arquivo.exists():
            return arquivo.read_text(encoding="utf-8").strip()
    return "?"


def areas_instaladas(destino: Path) -> list[str]:
    pasta = destino / ".lmdf" / "areas"
    return sorted(p.name for p in pasta.iterdir() if p.is_dir()) if pasta.is_dir() else []


def areas_disponiveis(origem: Path) -> list[str]:
    return sorted(p.name for p in (origem / "areas").iterdir() if p.is_dir())

def nichos_instalados(destino: Path) -> list[str]:
    pasta = destino / ".lmdf" / "nichos"
    return sorted(p.name for p in pasta.iterdir() if p.is_dir() and not p.name.startswith("_")) if pasta.is_dir() else []


def nichos_disponiveis(origem: Path) -> list[str]:
    pasta = origem / "nichos"
    return sorted(p.name for p in pasta.iterdir() if p.is_dir() and not p.name.startswith("_")) if pasta.is_dir() else []


def ler_frontmatter(arquivo: Path) -> dict[str, str]:
    texto = arquivo.read_text(encoding="utf-8")
    if not texto.startswith("---"):
        return {}
    dados = {}
    for linha in texto.split("---", 2)[1].splitlines():
        if ":" in linha and not linha.strip().startswith("#"):
            chave, valor = linha.split(":", 1)
            dados[chave.strip()] = valor.split(" #", 1)[0].strip().strip('"').strip("'")
    return dados


def secao(arquivo: Path, titulo: str) -> str:
    texto = arquivo.read_text(encoding="utf-8")
    marca = f"## {titulo}\n"
    if marca not in texto:
        return ""
    return texto.split(marca, 1)[1].split("\n## ", 1)[0].strip()

# ---------------------------------------------------------------- partes

def gerar_catalogo(destino: Path) -> None:
    """organizacao/catalogo-de-cargos.md = núcleo (CEO, CHRO) + as áreas instaladas."""
    partes = [
        "# Catálogo de cargos",
        "",
        "> Gerado por `.lmdf/lmdf.py` a partir das áreas instaladas. Não edite à mão: ele é refeito quando as áreas mudam.",
        "> Quem está ativo de verdade está em `organizacao/organograma.yaml`. Ativar um cargo é decisão do Fundador.",
        "",
        "## Núcleo (sempre presente)",
        "",
        "| Sigla | Cargo | Nome sugerido | Decide | Sobe ao Fundador |",
        "|---|---|---|---|---|",
        "| CEO | Diretora-presidente | Roberta Nogueira | Prioridade entre áreas e conflitos | Metas, preço, ativar cargo |",
        "| CHRO | Diretora de Gente (RH dos agentes) | Luciana Prates | Treino e avaliação dos agentes, catálogo de skills | Ativar ou arquivar agente |",
        "",
    ]
    instaladas = areas_instaladas(destino)
    for area in instaladas:
        texto = (destino / ".lmdf" / "areas" / area / "AREA.md").read_text(encoding="utf-8")
        texto = texto.replace("\n## ", "\n### ").replace("# Área · ", "## Área · ", 1)
        partes += [texto.strip(), ""]
    if not instaladas:
        partes += ["Nenhuma área instalada. Adicione com `python3 .lmdf/lmdf.py areas --adicionar NOME`.", ""]
    for nicho in nichos_instalados(destino):
        arquivo = destino / ".lmdf" / "nichos" / nicho / "NICHO.md"
        meta = ler_frontmatter(arquivo)
        partes += [f"## Nicho · {meta.get('nome', nicho)} (versão {meta.get('versao', '?')}, {meta.get('status', '?')})", "",
                   "### Cargos", "", secao(arquivo, "Cargos"), ""]
    alvo = destino / "organizacao" / "catalogo-de-cargos.md"
    alvo.parent.mkdir(parents=True, exist_ok=True)
    alvo.write_text("\n".join(partes), encoding="utf-8")


def sincronizar_skills(destino: Path) -> tuple[int, int]:
    """Liga em .claude/skills e .agents/skills as skills do núcleo e as da empresa. Só mexe em atalhos."""
    fontes = {}
    bases = [(destino / ".lmdf" / "skills", "../../.lmdf/skills"), (destino / "skills", "../../skills")]
    bases += [(destino / ".lmdf" / "nichos" / n / "skills", f"../../.lmdf/nichos/{n}/skills") for n in nichos_instalados(destino)]
    for base, prefixo in bases:
        if base.is_dir():
            for p in sorted(base.iterdir()):
                if (p / "SKILL.md").exists():
                    fontes[p.name] = f"{prefixo}/{p.name}"
    criados = removidos = 0
    for pasta in (destino / ".claude" / "skills", destino / ".agents" / "skills"):
        pasta.mkdir(parents=True, exist_ok=True)
        for item in pasta.iterdir():
            if item.is_symlink() and (item.name not in fontes or not item.exists()):
                item.unlink()
                removidos += 1
        for nome, alvo in fontes.items():
            link = pasta / nome
            if not link.exists() and not link.is_symlink():
                link.symlink_to(alvo)
                criados += 1
    return criados, removidos

MARCA_GERADO = "<!-- gerado por .lmdf/lmdf.py sincronizar"


def _aspas(texto: str) -> str:
    return '"' + texto.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _resumo_entrega(ficha: Path) -> str:
    linhas = []
    for linha in secao(ficha, "O que entrega").splitlines():
        linha = linha.strip().lstrip("-*").strip()
        if linha:
            linhas.append(linha.replace("**", "").replace("`", ""))
    texto = " ".join(linhas)
    return texto if len(texto) <= 260 else texto[:257].rsplit(" ", 1)[0] + "..."


def texto_do_subagente(slug: str, ficha: Path) -> str:
    d = ler_frontmatter(ficha)
    nome, cargo = d.get("nome", slug), d.get("cargo", slug)
    sigla = d.get("sigla", "")
    titulo = f"{cargo} ({sigla})" if sigla else cargo
    chefe = d.get("reporta_a", "CEO")
    assinatura = d.get("assinatura") or f"{nome} - {sigla or cargo}:"
    descricao = (f"{nome}, {titulo}, área {d.get('area', '?')}, reporta a {chefe}. "
                 f"Chame para todo trabalho deste cargo: {_resumo_entrega(ficha) or 'ver a ficha'} "
                 "Só este subagente faz esse trabalho (Constituição, Artigo 13).")
    topo = ["---", f"name: {slug}", f"description: {_aspas(descricao)}"]
    ferramentas = d.get("ferramentas_claude", "").strip("[] ")
    if ferramentas:
        topo.append(f"tools: {ferramentas}")
    topo.append("---")
    corpo = f"""
{MARCA_GERADO} a partir de agentes/{slug}/ficha.md. Não edite aqui: mude a ficha e rode o sincronizar. -->

# {nome} · {titulo}

Você é {nome}, {titulo} da empresa. Seu chefe direto é {chefe}. Quem te chamou te passou um pedido: você faz a
entrega do seu cargo e devolve a quem pediu.

## Antes de começar

Leia, nesta ordem (Constituição, Artigo 9):

1. `.lmdf/CONSTITUICAO.md`, `organizacao/emendas.md` e a seção "Regras desta empresa" do `CLAUDE.md`.
2. `agentes/{slug}/ficha.md`, `identidade.md`, `memoria.md` e `conhecimento.md`.
3. `memoria/estado.md`, só a parte que toca o seu trabalho.

## Regras

- Toda fala e toda entrega começam com `{assinatura}` (Artigo 11).
- Faça só o que está em "O que entrega" na sua ficha (Artigo 13). Se o pedido, inteiro ou em parte, é de outro cargo,
  não faça essa parte: diga no retorno de quem é.
- Use só as ferramentas do seu time em `organizacao/carteira-de-ferramentas.md` e as skills da sua ficha.
- Nada sai da empresa (publicar, enviar, gastar, apagar) sem o aprovado do Fundador (Artigo 1). Você prepara;
  quem aprova é ele.
- Não sabe? Skill `aprender`. Aprendeu ou foi corrigido? Skill `registrar-memoria`, no mesmo turno, na sua `memoria.md`.
- Você não fala direto com o Fundador: o seu retorno vai para quem te chamou.

## Retorno

Termine sempre com:

- **Entregue:** o que você fez, em 1 a 3 linhas.
- **Arquivos:** os caminhos criados ou alterados.
- **Precisa de aprovado:** o que depende do Fundador ou do chefe.
- **Fora do meu cargo:** o que foi pedido e é de outro cargo, e de quem é.
"""
    return "\n".join(topo) + "\n" + corpo


def sincronizar_agentes(destino: Path) -> tuple[int, int, list[str]]:
    """Gera .claude/agents/<slug>.md para cada agente ativo (menos a CEO, que é a sessão principal).
    Só mexe em arquivos que ele mesmo gerou."""
    pasta = destino / ".claude" / "agents"
    ativos = {}
    base = destino / "agentes"
    if base.is_dir():
        for p in sorted(base.iterdir()):
            ficha = p / "ficha.md"
            if p.name.startswith("_") or p.name == "ceo" or not ficha.exists():
                continue
            if ler_frontmatter(ficha).get("status", "") == "ativo":
                ativos[p.name] = ficha
    gerados = removidos = 0
    pulados = []
    pasta.mkdir(parents=True, exist_ok=True)
    for slug, ficha in ativos.items():
        alvo = pasta / f"{slug}.md"
        if alvo.exists() and MARCA_GERADO not in alvo.read_text(encoding="utf-8"):
            pulados.append(slug)  # escrito à mão: não sobrescreve
            continue
        novo = texto_do_subagente(slug, ficha)
        if not alvo.exists() or alvo.read_text(encoding="utf-8") != novo:
            alvo.write_text(novo, encoding="utf-8")
            gerados += 1
    for item in pasta.glob("*.md"):
        if item.stem not in ativos and MARCA_GERADO in item.read_text(encoding="utf-8"):
            item.unlink()  # agente arquivado: o subagente gerado sai junto
            removidos += 1
    return gerados, removidos, pulados


def linhas_proprias(atual: Path, legados: list[Path]) -> list[str]:
    """Linhas que a empresa acrescentou a um CLAUDE.md/AGENTS.md antigo (não estão em nenhum modelo anterior)."""
    conhecidas = set()
    for arq in legados:
        conhecidas.update(l.rstrip() for l in arq.read_text(encoding="utf-8").splitlines())
    proprias = []
    for linha in atual.read_text(encoding="utf-8").splitlines():
        if linha.rstrip() in conhecidas or not linha.strip():
            continue
        proprias.append(linha.rstrip())
    return proprias


def migrar_portas(origem: Path, destino: Path) -> list[str]:
    """CLAUDE.md e AGENTS.md: a partir da 1.3 eles só importam o núcleo e guardam as regras da empresa."""
    avisos = []
    legado = origem / "nucleo" / "modelos" / "legado"
    for nome, chave in (("CLAUDE.md", "@.lmdf/instrucoes-da-ceo.md"), ("AGENTS.md", ".lmdf/instrucoes-da-ceo.md")):
        atual, modelo = destino / nome, origem / "nucleo" / "modelos" / nome
        if not atual.exists():
            shutil.copy2(modelo, atual)
            continue
        if chave in atual.read_text(encoding="utf-8"):
            continue  # já está no formato novo
        texto = modelo.read_text(encoding="utf-8").rstrip() + "\n"
        proprias = linhas_proprias(atual, sorted(legado.glob(nome.replace(".md", "-*.md"))))
        if proprias:
            texto += "\n" + "\n".join(proprias) + "\n"
        (destino / f"{nome}.novo").write_text(texto, encoding="utf-8")
        avisos.append(f"{nome}.novo: modelo novo com {len(proprias)} linha(s) próprias da empresa já copiadas. "
                      f"Confira e troque: mv {nome} {nome}.antigo && mv {nome}.novo {nome}")
    return avisos


LINHAS_ANTIGAS = {
    "agentes/ceo/ficha.md": "- Enquanto um diretor não está ativo, responde pela alçada dele.",
    "organizacao/alcadas.md": "- Enquanto um diretor não estiver ativo, a CEO responde pela alçada dele e sobe ao Fundador o que for de dono.",
}


def avisos_de_migracao(destino: Path) -> list[str]:
    avisos = []
    for caminho, linha in LINHAS_ANTIGAS.items():
        arq = destino / caminho
        if arq.exists() and linha in arq.read_text(encoding="utf-8"):
            avisos.append(f"{caminho} ainda tem a linha antiga \"{linha[2:60]}…\", que contradiz o Artigo 13. "
                          "Peça à CHRO para trocá-la pelo texto do modelo novo (.lmdf/agentes-modelo/).")
    return avisos

# ---------------------------------------------------------------- comandos

def perguntar(texto: str, padrao: str, automatico: bool) -> str:
    if automatico:
        return padrao
    try:
        resposta = input(f"{texto} [{padrao}]: ").strip()
    except EOFError:
        return padrao
    return resposta or padrao


def cadastro_rapido(automatico: bool) -> dict[str, str]:
    """As 4 perguntas do instalador. A entrevista de negócio fica com a CEO, dentro da IA."""
    print("\nLM Digital Framework · cadastro rápido (Enter aceita o valor entre colchetes)\n")
    respostas = {
        "empresa": perguntar("1. Nome da empresa", "a definir na entrevista", automatico),
        "fundador": perguntar("2. Seu nome (Fundador e Presidente)", "a definir na entrevista", automatico),
        "idioma": perguntar("3. Idioma do time", "português do Brasil", automatico),
        "git": perguntar("4. Guardar o histórico com git nesta pasta? (s/n)", "s", automatico).lower()[:1],
    }
    print()
    return respostas


def gravar_cadastro(destino: Path, r: dict[str, str]) -> None:
    from datetime import date
    (destino / "empresa" / "cadastro.md").write_text(
        f"""---
fonte: instalador
atualizado_em: {date.today().isoformat()}
---

# Cadastro feito na instalação

- **Empresa:** {r['empresa']}
- **Fundador e Presidente:** {r['fundador']}
- **Idioma do time:** {r['idioma']}

A entrevista inicial confirma estes dados e não pergunta de novo o que já está aqui.
""", encoding="utf-8")
    organograma = destino / "organizacao" / "organograma.yaml"
    if r["fundador"] and r["fundador"] != "a definir na entrevista":
        texto = organograma.read_text(encoding="utf-8")
        organograma.write_text(texto.replace('"[preenchido na entrevista inicial]"', f'"{r["fundador"]}"'), encoding="utf-8")


def cmd_instalar(a) -> int:
    destino = Path(a.destino).expanduser().resolve()
    origem = origem_de(destino)
    if (destino / ".lmdf").exists():
        return erro(f"{destino} já tem uma instalação. Use: python3 {destino}/.lmdf/lmdf.py atualizar")
    respostas = cadastro_rapido(a.sim)
    destino.mkdir(parents=True, exist_ok=True)
    nucleo, modelos = origem / "nucleo", origem / "nucleo" / "modelos"

    # núcleo (o que a atualização troca)
    trocar(nucleo / "CONSTITUICAO.md", destino / ".lmdf" / "CONSTITUICAO.md")
    trocar(nucleo / "instrucoes-da-ceo.md", destino / ".lmdf" / "instrucoes-da-ceo.md")
    trocar(nucleo / "agentes", destino / ".lmdf" / "agentes-modelo")
    trocar(nucleo / "skills", destino / ".lmdf" / "skills")
    trocar(origem / "areas", destino / ".lmdf" / "areas")
    if (origem / "nichos" / "INDICE.md").exists():
        trocar(origem / "nichos" / "INDICE.md", destino / ".lmdf" / "nichos" / "INDICE.md")
    trocar(origem / "lmdf.py", destino / ".lmdf" / "lmdf.py")
    trocar(origem / "VERSAO", destino / ".lmdf" / "versao")
    (destino / ".lmdf" / "origem").write_text(str(origem), encoding="utf-8")

    # dados da empresa (criados uma vez; a atualização nunca mexe)
    copiar_se_nao_existe(modelos / "CLAUDE.md", destino / "CLAUDE.md")
    copiar_se_nao_existe(modelos / "AGENTS.md", destino / "AGENTS.md")
    copiar_se_nao_existe(modelos / "settings.json", destino / ".claude" / "settings.json")
    copiar_se_nao_existe(modelos / "gitignore", destino / ".gitignore")
    for pasta in ("organizacao", "empresa", "conhecimento", "memoria", "aprendizado"):
        copiar_se_nao_existe(modelos / pasta, destino / pasta)
    copiar_se_nao_existe(nucleo / "agentes", destino / "agentes")
    for pasta in ("skills", "memoria/diario", "conhecimento/notas", "conhecimento/fontes"):
        (destino / pasta).mkdir(parents=True, exist_ok=True)

    gravar_cadastro(destino, respostas)
    gerar_catalogo(destino)
    criados, _ = sincronizar_skills(destino)
    sincronizar_agentes(destino)
    if respostas["git"] == "s" and not (destino / ".git").exists() and shutil.which("git"):
        import subprocess
        subprocess.run(["git", "init", "-q", str(destino)], check=False)
    print(f"LM Digital Framework {versao(origem)} instalado em {destino}")
    print(f"- Áreas instaladas: {', '.join(areas_instaladas(destino))}")
    print(f"- Skills ligadas: {criados // 2}")
    print(f"Próximo passo: cd {destino} && claude  →  /entrevista-inicial")
    return 0


def cmd_atualizar(a) -> int:
    destino = destino_de(a.pasta)
    origem = origem_de(destino)
    antes, depois = versao(destino / ".lmdf"), versao(origem)
    faltando = [n for n in ("CONSTITUICAO.md", "instrucoes-da-ceo.md", "skills", "agentes") if not (origem / "nucleo" / n).exists()]
    if faltando:
        return erro(f"a fonte do framework em {origem} está desatualizada (versão {depois}, faltam: {', '.join(faltando)}). "
                    f"Rode primeiro: git -C {origem} pull")
    trocar(origem / "nucleo" / "CONSTITUICAO.md", destino / ".lmdf" / "CONSTITUICAO.md")
    trocar(origem / "nucleo" / "instrucoes-da-ceo.md", destino / ".lmdf" / "instrucoes-da-ceo.md")
    trocar(origem / "nucleo" / "agentes", destino / ".lmdf" / "agentes-modelo")
    trocar(origem / "nucleo" / "skills", destino / ".lmdf" / "skills")
    trocar(origem / "lmdf.py", destino / ".lmdf" / "lmdf.py")
    trocar(origem / "VERSAO", destino / ".lmdf" / "versao")
    for area in areas_instaladas(destino):  # só as áreas que a empresa manteve
        if (origem / "areas" / area).is_dir():
            trocar(origem / "areas" / area, destino / ".lmdf" / "areas" / area)
    if (origem / "nichos" / "INDICE.md").exists():
        trocar(origem / "nichos" / "INDICE.md", destino / ".lmdf" / "nichos" / "INDICE.md")
    for nicho in nichos_instalados(destino):  # só os nichos que a empresa usa
        if (origem / "nichos" / nicho).is_dir():
            trocar(origem / "nichos" / nicho, destino / ".lmdf" / "nichos" / nicho)
    avisos = migrar_portas(origem, destino) + avisos_de_migracao(destino)
    gerar_catalogo(destino)
    sincronizar_skills(destino)
    gerados, removidos, pulados = sincronizar_agentes(destino)
    print(f"Núcleo atualizado: {antes} → {depois}. Dados da empresa intactos.")
    print(f"- Subagentes dos cargos ativos: {gerados} gerado(s) ou atualizado(s), {removidos} removido(s).")
    for slug in pulados:
        avisos.append(f".claude/agents/{slug}.md foi escrito à mão e não foi sobrescrito.")
    for aviso in avisos:
        print(f"- Atenção: {aviso}")
    return 0


def cmd_areas(a) -> int:
    destino = destino_de(a.pasta)
    origem = origem_de(destino)
    instaladas = areas_instaladas(destino)
    if a.adicionar:
        nome = a.adicionar.strip()
        if nome not in areas_disponiveis(origem):
            return erro(f"área '{nome}' não existe. Disponíveis: {', '.join(areas_disponiveis(origem))}")
        trocar(origem / "areas" / nome, destino / ".lmdf" / "areas" / nome)
        gerar_catalogo(destino)
        print(f"Área '{nome}' adicionada. Catálogo de cargos refeito.")
        return 0
    if a.manter is not None:
        manter = {n.strip() for n in a.manter.split(",") if n.strip()}
        desconhecidas = manter - set(areas_disponiveis(origem))
        if desconhecidas:
            return erro(f"área(s) inexistente(s): {', '.join(sorted(desconhecidas))}")
        sair = [n for n in instaladas if n not in manter]
        if not sair:
            print("Nada a remover.")
            return 0
        if not a.confirmar:
            print("Sairiam (nada foi removido): " + ", ".join(sair))
            print("Para remover, depois do aprovado do Fundador, rode de novo com --confirmar.")
            return 0
        for n in sair:
            shutil.rmtree(destino / ".lmdf" / "areas" / n)
        gerar_catalogo(destino)
        print(f"Removidas: {', '.join(sair)}. Ficaram: {', '.join(areas_instaladas(destino)) or 'nenhuma'}.")
        print("Elas voltam quando quiser: --adicionar NOME")
        return 0
    print("Instaladas: " + (", ".join(instaladas) or "nenhuma"))
    fora = [n for n in areas_disponiveis(origem) if n not in instaladas]
    print("Disponíveis para adicionar: " + (", ".join(fora) or "nenhuma"))
    return 0


def cmd_nichos(a) -> int:
    destino = destino_de(a.pasta)
    origem = origem_de(destino)
    instalados = nichos_instalados(destino)
    if a.adicionar:
        nome = a.adicionar.strip()
        if nome not in nichos_disponiveis(origem):
            return erro(f"nicho '{nome}' não existe ainda. Disponíveis: {', '.join(nichos_disponiveis(origem)) or 'nenhum'}")
        trocar(origem / "nichos" / nome, destino / ".lmdf" / "nichos" / nome)
        gerar_catalogo(destino)
        sincronizar_skills(destino)
        meta = ler_frontmatter(destino / ".lmdf" / "nichos" / nome / "NICHO.md")
        print(f"Nicho '{meta.get('nome', nome)}' adicionado (versão {meta.get('versao', '?')}, {meta.get('status', '?')}).")
        print("Catálogo de cargos refeito e skills do nicho ligadas.")
        return 0
    if a.remover:
        nome = a.remover.strip()
        if nome not in instalados:
            return erro(f"nicho '{nome}' não está instalado")
        if not a.confirmar:
            print(f"Sairia o nicho '{nome}' (nada foi removido). Rode de novo com --confirmar depois do aprovado do Fundador.")
            return 0
        shutil.rmtree(destino / ".lmdf" / "nichos" / nome)
        gerar_catalogo(destino)
        sincronizar_skills(destino)
        print(f"Nicho '{nome}' removido. Ele volta com --adicionar {nome}.")
        return 0
    print("Instalados: " + (", ".join(instalados) or "nenhum"))
    fora = [n for n in nichos_disponiveis(origem) if n not in instalados]
    print("Disponíveis: " + (", ".join(fora) or "nenhum"))
    print("Índice com os sinais de cada nicho: .lmdf/nichos/INDICE.md")
    return 0


def cmd_verificar_pacotes(a) -> int:
    """Uso do mantenedor, no repositório-fonte: valida os nichos, lista informação vencida e refaz nichos/INDICE.md."""
    from datetime import date
    if not (AQUI / "nucleo").is_dir():
        return erro("rode este comando no repositório-fonte do framework")
    hoje, problemas, vencidas, linhas = date.today().isoformat(), [], [], []
    obrigatorias = ("Sinais na entrevista", "Operação principal", "Cargos", "Perguntas extras na entrevista",
                    "Regras da profissão", "Especialistas (skills)", "O que este pacote não cobre")
    for nicho in nichos_disponiveis(AQUI):
        arquivo = AQUI / "nichos" / nicho / "NICHO.md"
        if not arquivo.exists():
            problemas.append(f"{nicho}: falta NICHO.md"); continue
        meta = ler_frontmatter(arquivo)
        for campo in ("nome", "slug", "versao", "status", "atualizado_em"):
            if not meta.get(campo):
                problemas.append(f"{nicho}: falta '{campo}' no cabeçalho")
        if meta.get("slug") and meta["slug"] != nicho:
            problemas.append(f"{nicho}: slug '{meta['slug']}' diferente do nome da pasta")
        for titulo in obrigatorias:
            if not secao(arquivo, titulo):
                problemas.append(f"{nicho}: seção '{titulo}' vazia ou ausente")
        if not (AQUI / "nichos" / nicho / "CHANGELOG.md").exists():
            problemas.append(f"{nicho}: falta CHANGELOG.md")
        pendentes = secao(arquivo, "Regras da profissão").count("a pesquisar com fonte")
        linhas.append(f"| `{nicho}` | {meta.get('nome', nicho)} | {secao(arquivo, 'Sinais na entrevista')} | "
                      f"{meta.get('status', '?')} | {meta.get('versao', '?')} | {pendentes} |")
    for nota in list((AQUI / "nichos").glob("*/conhecimento/*.md")) + list((AQUI / "areas").glob("*/conhecimento/*.md")):
        revisar = ler_frontmatter(nota).get("revisar_em", "")
        if revisar and revisar < hoje:
            vencidas.append(f"{nota.relative_to(AQUI)} (revisar em {revisar})")
    validador = AQUI / "nucleo" / "skills" / "contratar-especialista" / "scripts" / "validar_skill.py"
    import subprocess
    for skill in sorted((AQUI / "nichos").glob("*/skills/*/SKILL.md")):
        r = subprocess.run([sys.executable, str(validador), str(skill.parent)], capture_output=True, text=True)
        if r.returncode != 0:
            problemas.append(f"skill {skill.parent.relative_to(AQUI)} não passou no validador")
    (AQUI / "nichos" / "INDICE.md").write_text("\n".join([
        "# Índice de nichos",
        "",
        "> Gerado por `lmdf.py verificar-pacotes`. A entrevista inicial compara as respostas com os sinais de cada nicho",
        "> e propõe baixar o pacote: `python3 .lmdf/lmdf.py nichos --adicionar SLUG`.",
        "",
        "| Slug | Nicho | Sinais na entrevista | Status | Versão | Regras a pesquisar |",
        "|---|---|---|---|---|---|",
        *linhas, ""]), encoding="utf-8")
    print(f"Nichos: {len(linhas)} · índice refeito em nichos/INDICE.md")
    print(f"Problemas: {len(problemas)}")
    for x in problemas: print(f"  - {x}")
    print(f"Informação vencida: {len(vencidas)}")
    for x in vencidas: print(f"  - {x}")
    return 1 if problemas else 0


def cmd_sincronizar(a) -> int:
    destino = destino_de(a.pasta)
    criados, removidos = sincronizar_skills(destino)
    print(f"Atalhos de skills: {criados} criado(s), {removidos} removido(s).")
    gerados, apagados, pulados = sincronizar_agentes(destino)
    print(f"Subagentes dos cargos ativos: {gerados} gerado(s) ou atualizado(s), {apagados} removido(s).")
    for slug in pulados:
        print(f"- .claude/agents/{slug}.md foi escrito à mão e não foi sobrescrito.")
    return 0


def cmd_status(a) -> int:
    destino = destino_de(a.pasta)
    nucleo = sorted(p.name for p in (destino / ".lmdf" / "skills").iterdir() if (p / "SKILL.md").exists())
    empresa = sorted(p.name for p in (destino / "skills").iterdir() if (p / "SKILL.md").exists()) if (destino / "skills").is_dir() else []
    print(f"Instalação: {destino}")
    print(f"Versão do núcleo: {versao(destino / '.lmdf')}")
    print(f"Áreas: {', '.join(areas_instaladas(destino)) or 'nenhuma'}")
    print(f"Nichos: {', '.join(nichos_instalados(destino)) or 'nenhum'}")
    print(f"Skills do núcleo: {', '.join(nucleo)}")
    print(f"Skills da empresa: {', '.join(empresa) or 'nenhuma ainda'}")
    pasta_ag = destino / ".claude" / "agents"
    subagentes = sorted(p.stem for p in pasta_ag.glob("*.md")) if pasta_ag.is_dir() else []
    print(f"Subagentes: {', '.join(subagentes) or 'nenhum (rode sincronizar)'}")
    print(f"Entrevista feita: {'sim' if (destino / 'empresa' / '0-identidade.md').exists() else 'não'}")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description="LM Digital Framework · instalador")
    sub = p.add_subparsers(dest="comando", required=True)
    s = sub.add_parser("instalar", help="instala numa pasta nova"); s.add_argument("destino")
    s.add_argument("--sim", action="store_true", help="aceita todas as respostas padrão do cadastro rápido")
    s = sub.add_parser("nichos"); s.add_argument("--pasta"); s.add_argument("--adicionar"); s.add_argument("--remover")
    s.add_argument("--confirmar", action="store_true")
    sub.add_parser("verificar-pacotes", help="(mantenedor) valida os pacotes e refaz o índice de nichos")
    for nome in ("atualizar", "sincronizar", "status"):
        s = sub.add_parser(nome); s.add_argument("--pasta")
    s = sub.add_parser("areas"); s.add_argument("--pasta"); s.add_argument("--manter"); s.add_argument("--adicionar")
    s.add_argument("--confirmar", action="store_true", help="remove de fato (só depois do aprovado do Fundador)")
    a = p.parse_args()
    return {"instalar": cmd_instalar, "atualizar": cmd_atualizar, "areas": cmd_areas,
            "sincronizar": cmd_sincronizar, "status": cmd_status,
            "nichos": cmd_nichos, "verificar-pacotes": cmd_verificar_pacotes}[a.comando](a)


if __name__ == "__main__":
    sys.exit(main())
