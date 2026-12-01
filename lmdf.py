#!/usr/bin/env python3
"""LM Digital Framework · instalador.

Comandos:
    python3 lmdf.py instalar DESTINO          faz o cadastro rápido (4 perguntas) e instala numa pasta nova
    python3 lmdf.py instalar DESTINO --sim    instala aceitando as respostas padrão
    python3 lmdf.py requisitos [--instalar]   confere (e instala) o que a máquina precisa: git, claude, gh, yt-dlp, whisper...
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
    python3 .lmdf/lmdf.py cerebro             abre o Second Brain (painel do que a empresa sabe) em localhost:4777
    python3 .lmdf/lmdf.py escritorio          abre o escritório virtual e o CRM de prospecção em localhost:4321
    python3 .lmdf/lmdf.py cofre guardar NOME  guarda uma senha do Fundador (Keychain no Mac); listar | mostrar NOME | apagar NOME

Regra: tudo o que é da empresa (empresa/, memoria/, conhecimento/, aprendizado/, agentes/,
organizacao/, skills/) é da empresa. O instalador cria essas pastas uma vez e depois não toca mais nelas.
Só usa a biblioteca padrão do Python.
"""
from __future__ import annotations

import argparse
import hashlib
import datetime as dt
import json
import subprocess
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

# Modelo automático pela alçada: quem orquestra pensa mais; quem executa gasta menos.
# A ficha pode trocar com `modelo:` (fable, opus, sonnet, haiku ou "herdar" para usar o da sessão).
MODELO_POR_ALCADA = {"3": "fable", "2": "sonnet", "1": "sonnet"}


def modelo_do_agente(dados: dict) -> str:
    escolhido = (dados.get("modelo") or "").strip().lower()
    if escolhido:
        return "" if escolhido == "herdar" else escolhido
    return MODELO_POR_ALCADA.get(str(dados.get("alcada", "1")).strip(), "sonnet")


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
    modelo = modelo_do_agente(d)
    if modelo:
        topo.append(f"model: {modelo}")
    ferramentas = d.get("ferramentas_claude", "").strip("[] ")
    if ferramentas:
        topo.append(f"tools: {ferramentas}")
    topo.append("---")
    if (d.get("area") or "").strip().lower() in ("tecnologia", "ti"):
        regra_ti = ("- Você é do TI: configurar ferramenta, conector, credencial, MCP e nuvem é com você (Artigo 13, item 6).\n"
                    "  Registre cada configuração em `organizacao/carteira-de-ferramentas.md` e nunca mostre segredo.")
    else:
        regra_ti = ("- Configurar ferramenta, conector, credencial, MCP ou nuvem é do TI (Artigo 13, item 6). Se faltar uma\n"
                    "  ferramenta, não configure: diga no retorno o que falta, e a CEO pede ao TI.")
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
{regra_ti}
- Nada sai da empresa (publicar, enviar, gastar, apagar) sem o aprovado do Fundador (Artigo 1), a não ser pelos
  atalhos aprovados em `organizacao/matriz-de-decisao.md` que têm você como executor: neles você faz sozinho, dentro
  do teto, e para na regra de parada. Fora dos atalhos, você prepara e quem aprova é ele.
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


MARCA_CARGO = "<!-- gerado por .lmdf/lmdf.py sincronizar a partir de agentes/"


def _secao_lista(ficha: Path, titulo: str) -> str:
    texto = secao(ficha, titulo)
    return texto if texto else "- (ver a ficha)"


def texto_da_skill_de_cargo(slug: str, ficha: Path) -> str:
    """O cargo como skill: o chapéu que a CEO veste dentro da mesma conversa (Artigo 13, versão 2.0)."""
    d = ler_frontmatter(ficha)
    nome, cargo, sigla = d.get("nome", slug), d.get("cargo", slug), d.get("sigla", "")
    titulo = f"{cargo} ({sigla})" if sigla else cargo
    assinatura = d.get("assinatura") or f"{nome} - {sigla or cargo}:"
    chefe = d.get("reporta_a", "CEO")
    entrega = _resumo_entrega(ficha) or "ver a ficha"
    descricao = (f"Cargo {titulo}: {nome}, área {d.get('area', '?')}, reporta a {chefe}. Carregue esta skill sempre que "
                f"o pedido for deste cargo: {entrega} Só este cargo faz esse trabalho (Constituição, Artigo 13).")
    eh_ti = (d.get("area") or "").strip().lower() in ("tecnologia", "ti")
    regra_ti = ("- Você é do TI: configurar ferramenta, conector, credencial, MCP e nuvem é com você (Artigo 13, item 6).\n"
                "  Registre cada configuração em `organizacao/carteira-de-ferramentas.md` e nunca mostre segredo."
                if eh_ti else
                "- Configurar ferramenta, conector, credencial, MCP ou nuvem é do TI (Artigo 13, item 6). Se faltar uma\n"
                "  ferramenta, não configure: diga o que falta e peça ao TI.")
    return f"""---
name: cargo-{slug}
description: {_aspas(descricao)}
metadata:
  dono: CHRO
  area: {d.get("area", "?")}
  versao: "gerada"
  verificado_em: "{d.get("ativado_em") or "?"}"
  ferramentas: as do time em organizacao/carteira-de-ferramentas.md
---

{MARCA_CARGO}{slug}/ficha.md. Não edite aqui: mude a ficha e rode o sincronizar. -->

# {nome} · {titulo}

Com esta skill carregada, você fala e decide como **{nome}, {titulo}**, dentro da mesma conversa, com tudo o que já
foi dito. Toda fala começa com `{assinatura}` (Artigo 11). O chefe direto é {chefe}.

## Antes de agir

Leia `agentes/{slug}/memoria.md` (correções e preferências do Fundador para este cargo) e, se o trabalho pedir,
`agentes/{slug}/conhecimento.md` e `agentes/{slug}/identidade.md`.

## O que entrega
{_secao_lista(ficha, "O que entrega")}

## Decide sozinho
{_secao_lista(ficha, "Decide sozinho (alçada)") if secao(ficha, "Decide sozinho (alçada)") else _secao_lista(ficha, "Decide sozinha (alçada)")}

## Sobe
{_secao_lista(ficha, "Sobe para o chefe") if secao(ficha, "Sobe para o chefe") else _secao_lista(ficha, "Sobe")}

## Não faz (Artigo 13)
{_secao_lista(ficha, "Não faz (Artigo 13)")}
- O que é de outro cargo: diga de quem é e carregue a skill desse cargo, em vez de fazer.
{regra_ti}

## Especialidades
Para uma tarefa com procedimento próprio (emitir nota, montar campanha, publicar), carregue a skill da especialidade
listada em `organizacao/catalogo-de-skills.md`. Sem especialidade para a tarefa: proponha ao Fundador criar uma
(skill `contratar-especialista`).

## Travas
{_secao_lista(ficha, "Travas")}
- Nada sai da empresa (publicar, enviar, gastar, apagar) sem o aprovado do Fundador (Artigo 1), a não ser pelos
  atalhos de `organizacao/matriz-de-decisao.md` que têm este cargo como executor, dentro do teto e da regra de parada.

## Ao terminar
Entregue em até 10 linhas, com a assinatura: o que foi feito, os arquivos, o que precisa de aprovado e o que é de
outro cargo. Aprendeu ou foi corrigido? `registrar-memoria` em `agentes/{slug}/memoria.md`, no mesmo turno.
"""


def sincronizar_cargos(destino: Path) -> tuple[int, int]:
    """Gera skills/cargo-<slug>/SKILL.md para cada agente ativo (menos a CEO). Só mexe no que ele mesmo gerou."""
    base = destino / "agentes"
    pasta = destino / "skills"
    ativos = {}
    if base.is_dir():
        for p in sorted(base.iterdir()):
            ficha = p / "ficha.md"
            if p.name.startswith("_") or p.name == "ceo" or not ficha.exists():
                continue
            if ler_frontmatter(ficha).get("status", "") == "ativo":
                ativos[p.name] = ficha
    gerados = removidos = 0
    for slug, ficha in ativos.items():
        alvo = pasta / f"cargo-{slug}" / "SKILL.md"
        novo = texto_da_skill_de_cargo(slug, ficha)
        if alvo.exists() and MARCA_CARGO not in alvo.read_text(encoding="utf-8"):
            continue  # escrita à mão: não sobrescreve
        if not alvo.exists() or alvo.read_text(encoding="utf-8") != novo:
            alvo.parent.mkdir(parents=True, exist_ok=True)
            alvo.write_text(novo, encoding="utf-8")
            gerados += 1
    if pasta.is_dir():
        for p in pasta.glob("cargo-*"):
            skill = p / "SKILL.md"
            if p.name[6:] not in ativos and skill.exists() and MARCA_CARGO in skill.read_text(encoding="utf-8"):
                shutil.rmtree(p)
                removidos += 1
    return gerados, removidos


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
            d = ler_frontmatter(ficha)
            # 2.0: cargo roda como skill; só vira subagente quem a ficha declara `executa_como: ferramenta`
            if d.get("status", "") == "ativo" and (d.get("executa_como") or "").strip().lower() == "ferramenta":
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
    "agentes/ceo/ficha.md": (
        "- Enquanto um diretor não está ativo, responde pela alçada dele.",
        "- Enquanto um diretor não está ativo, decide no lugar dele. Decide, mas não executa: o trabalho do cargo vago espera\n"
        "  o cargo ser ativado (Artigo 13).",
    ),
    "organizacao/alcadas.md": (
        "- Enquanto um diretor não estiver ativo, a CEO responde pela alçada dele e sobe ao Fundador o que for de dono.",
        "- Enquanto um diretor não estiver ativo, a CEO decide no lugar dele e sobe ao Fundador o que for de dono. Ela responde\n"
        "  pela decisão, nunca pela execução: o trabalho de um cargo vago espera o cargo ser ativado (Constituição, Artigo 13).\n"
        "- Quem tem alçada 2 ou 3 comanda e revisa; quem executa é o nível 1. Ninguém executa a entrega de outro cargo.",
    ),
}


def avisos_de_migracao(destino: Path, aplicar: bool = False) -> list[str]:
    """Linhas escritas por versões antigas do framework que contradizem a Constituição atual.
    Com aplicar=True (o Fundador pediu --aplicar-ajustes), troca só a linha exata pelo texto novo."""
    avisos = []
    for caminho, (antiga, nova) in LINHAS_ANTIGAS.items():
        arq = destino / caminho
        if not arq.exists() or antiga not in arq.read_text(encoding="utf-8"):
            continue
        if aplicar:
            arq.write_text(arq.read_text(encoding="utf-8").replace(antiga, nova, 1), encoding="utf-8")
            print(f"- Ajuste aplicado: {caminho} (linha antiga trocada pelo texto do Artigo 13)")
        else:
            avisos.append(f"{caminho} ainda tem a linha antiga \"{antiga[2:60]}…\", que contradiz o Artigo 13. "
                          "Para trocar só essa linha: python3 .lmdf/lmdf.py atualizar --aplicar-ajustes")
    return avisos


# ---------------------------------------------------------------- catálogo de skills do núcleo

INICIO_SKILLS, FIM_SKILLS = "<!-- skills-do-nucleo:inicio -->", "<!-- skills-do-nucleo:fim -->"


def gerar_catalogo_de_skills(destino: Path) -> bool:
    """Refaz só o trecho entre as marcas de organizacao/catalogo-de-skills.md, a partir do núcleo instalado.
    O resto do catálogo é da empresa e não é tocado. Devolve False se o arquivo não tem as marcas."""
    alvo = destino / "organizacao" / "catalogo-de-skills.md"
    if not alvo.exists():
        return False
    texto = alvo.read_text(encoding="utf-8")
    if INICIO_SKILLS not in texto or FIM_SKILLS not in texto:
        return False
    linhas = [INICIO_SKILLS,
              "<!-- Gerado por .lmdf/lmdf.py a cada atualização. Não edite este trecho à mão. -->",
              "| Skill | O que faz | Dono | Versão | Última verificação | Casos de teste |", "|---|---|---|---|---|---|"]
    for pasta in sorted((destino / ".lmdf" / "skills").iterdir()):
        skill = pasta / "SKILL.md"
        if not skill.exists():
            continue
        topo = skill.read_text(encoding="utf-8").split("---", 2)[1]
        def campo(nome: str) -> str:
            for l in topo.splitlines():
                if l.strip().startswith(nome + ":"):
                    return l.split(":", 1)[1].strip().strip('"')
            return "?"
        faz = campo("description").split(". ")[0].rstrip(".")
        faz = faz if len(faz) <= 110 else faz[:107].rsplit(" ", 1)[0] + "..."
        casos = len([c for c in (pasta / "evals").iterdir() if c.is_dir()]) if (pasta / "evals").is_dir() else 0
        linhas.append(f"| `{pasta.name}` | {faz} | {campo('dono')} | {campo('versao')} | {campo('verificado_em')} | {casos} |")
    linhas.append(FIM_SKILLS)
    antes, resto = texto.split(INICIO_SKILLS, 1)
    depois = resto.split(FIM_SKILLS, 1)[1]
    alvo.write_text(antes + "\n".join(linhas) + depois, encoding="utf-8")
    return True


# ---------------------------------------------------------------- pedidos

STATUS_PEDIDO = ("aberto", "fazendo", "aguardando-aprovado", "travado", "feito", "cancelado")
FECHADOS = ("feito", "cancelado")


def _pedidos_arquivo(destino: Path) -> Path:
    return destino / "memoria" / "pedidos.json"


def ler_pedidos(destino: Path) -> list[dict]:
    arq = _pedidos_arquivo(destino)
    return json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else []


def gravar_pedidos(destino: Path, pedidos: list[dict]) -> None:
    arq = _pedidos_arquivo(destino)
    arq.parent.mkdir(parents=True, exist_ok=True)
    arq.write_text(json.dumps(pedidos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    def cel(x: str) -> str:
        return str(x or "").replace("|", "/").replace("\n", " ")
    abertos = sorted((p for p in pedidos if p["status"] not in FECHADOS), key=lambda p: (p.get("prazo") or "9999", p["id"]))
    fechados = [p for p in pedidos if p["status"] in FECHADOS][-20:]
    md = ["# Pedidos", "",
          "> Gerado por `python3 .lmdf/lmdf.py pedidos` a partir de `memoria/pedidos.json`. Não edite à mão.",
          "> Todo pedido do Fundador vira uma linha aqui, com dono, prazo e status. É a lista oficial do que está pendente.", "",
          "## Abertos", "", "| Pedido | O que | Dono | Prazo | Status | Última nota |", "|---|---|---|---|---|---|"]
    for p in abertos:
        nota = p["notas"][-1]["texto"] if p.get("notas") else ""
        md.append(f"| {p['id']} | {cel(p['titulo'])} | {cel(p['dono'])} | {cel(p.get('prazo'))} | {p['status']} | {cel(nota)[:120]} |")
    if not abertos:
        md.append("| — | Nenhum pedido aberto | | | | |")
    md += ["", "## Fechados (últimos 20)", "", "| Pedido | O que | Dono | Status | Fechado em |", "|---|---|---|---|---|"]
    for p in reversed(fechados):
        md.append(f"| {p['id']} | {cel(p['titulo'])} | {cel(p['dono'])} | {p['status']} | {p.get('atualizado_em', '')} |")
    (destino / "memoria" / "pedidos.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def cmd_pedidos(a) -> int:
    destino = destino_de(a.pasta)
    pedidos = ler_pedidos(destino)
    hoje = dt.date.today().isoformat()
    if a.acao == "novo":
        if not a.titulo or not a.dono:
            return erro("pedido novo precisa de --titulo e --dono")
        numero = max((int(p["id"].split("-")[1]) for p in pedidos), default=0) + 1
        pedido = {"id": f"P-{numero:03d}", "titulo": a.titulo, "palavras_do_fundador": a.palavras or "",
                  "pediu": a.pediu or "Fundador", "dono": a.dono, "prazo": a.prazo or "", "status": "aberto",
                  "criado_em": hoje, "atualizado_em": hoje, "notas": []}
        if a.nota:
            pedido["notas"].append({"data": hoje, "por": a.por or a.dono, "texto": a.nota})
        pedidos.append(pedido)
        gravar_pedidos(destino, pedidos)
        print(f"{pedido['id']} criado · dono {a.dono} · memoria/pedidos.md atualizado")
        return 0
    if a.acao == "mudar":
        alvo = next((p for p in pedidos if p["id"] == (a.id or "").upper()), None)
        if not alvo:
            return erro(f"pedido {a.id} não existe")
        if a.status:
            if a.status not in STATUS_PEDIDO:
                return erro(f"status inválido. Use: {', '.join(STATUS_PEDIDO)}")
            alvo["status"] = a.status
        for campo in ("dono", "prazo", "titulo"):
            if getattr(a, campo):
                alvo[campo] = getattr(a, campo)
        if a.nota:
            alvo["notas"].append({"data": hoje, "por": a.por or alvo["dono"], "texto": a.nota})
        alvo["atualizado_em"] = hoje
        gravar_pedidos(destino, pedidos)
        print(f"{alvo['id']} · {alvo['status']} · memoria/pedidos.md atualizado")
        return 0
    lista = pedidos if a.todos else [p for p in pedidos if p["status"] not in FECHADOS]
    for p in lista:
        print(f"{p['id']} · {p['status']} · {p['dono']} · prazo {p.get('prazo') or '-'} · {p['titulo']}")
    if not lista:
        print("Nenhum pedido aberto.")
    return 0


# ---------------------------------------------------------------- salvar (git)

def cmd_salvar(a) -> int:
    """Guarda a empresa no git: um commit por etapa. Nada vai para fora (não há envio para servidor)."""
    destino = destino_de(a.pasta)
    if not shutil.which("git"):
        return erro("o git não está instalado nesta máquina")
    ignorar = (destino / ".gitignore").read_text(encoding="utf-8") if (destino / ".gitignore").exists() else ""
    faltam = [x for x in ("cofre/", ".env") if x not in ignorar]
    if faltam:
        return erro(f"o .gitignore não protege {', '.join(faltam)}. Acrescente antes de salvar (Constituição, Artigo 1).")
    git = ["git", "-C", str(destino)]
    if not (destino / ".git").exists():
        subprocess.run(git + ["init", "-q"], check=True)
    subprocess.run(git + ["add", "-A"], check=True)
    if subprocess.run(git + ["diff", "--cached", "--quiet"]).returncode == 0:
        print("Nada novo para salvar.")
        return 0
    mudados = subprocess.run(git + ["diff", "--cached", "--name-only"], capture_output=True, text=True).stdout.split()
    mensagem = f"{dt.datetime.now():%Y-%m-%d %H:%M} · {a.mensagem or 'fim de etapa'}"
    r = subprocess.run(git + ["commit", "-q", "-m", mensagem], capture_output=True, text=True)
    if r.returncode != 0:
        return erro("o git não conseguiu salvar: " + (r.stderr.strip() or r.stdout.strip())
                    + " (se for falta de nome/e-mail: git config --global user.name \"Seu Nome\" e user.email)")
    print(f"Salvo no git: {len(mudados)} arquivo(s) · {mensagem}")
    return 0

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


# ---------------------------------------------------------------- requisitos

# (comando, para que serve, obrigatório?, como instalar no Mac, como instalar no Linux)
REQUISITOS = [
    ("git", "guardar a empresa (lmdf.py salvar) e atualizar o framework", True, "xcode-select --install  ou  brew install git", "sudo apt install git"),
    ("claude", "o Claude Code, onde o time trabalha", True, "curl -fsSL https://claude.ai/install.sh | bash", "curl -fsSL https://claude.ai/install.sh | bash"),
    ("gh", "baixar e atualizar o framework pelo GitHub (acesso por convite)", True, "brew install gh", "sudo apt install gh"),
    ("yt-dlp", "skill metodo: buscar vídeos e legendas no YouTube", False, "brew install yt-dlp", "pipx install yt-dlp  ou  sudo apt install yt-dlp"),
    ("ffmpeg", "áudio dos vídeos para transcrever (yt-dlp e whisper precisam)", False, "brew install ffmpeg", "sudo apt install ffmpeg"),
    ("whisper", "skill metodo: transcrever vídeo sem legenda", False, "pipx install openai-whisper", "pipx install openai-whisper"),
    ("pdftotext", "skill metodo: ler PDF", False, "brew install poppler", "sudo apt install poppler-utils"),
]


def verificar_requisitos(mostrar: bool = True) -> list[tuple]:
    """Confere o que a máquina tem. Devolve a lista do que falta: (comando, para_que, obrigatorio, como_instalar)."""
    mac = sys.platform == "darwin"
    faltam = []
    linhas = []
    v = sys.version_info
    linhas.append(("ok" if v >= (3, 10) else "FALTA", "python3", f"{v.major}.{v.minor}", "o instalador e os scripts (precisa 3.10 ou mais)"))
    if v < (3, 10):
        faltam.append(("python3", "o instalador e os scripts", True, "brew install python" if mac else "sudo apt install python3"))
    for cmd, para_que, obrig, mac_cmd, linux_cmd in REQUISITOS:
        tem = shutil.which(cmd) is not None
        linhas.append(("ok" if tem else ("FALTA" if obrig else "opcional"), cmd, "", para_que))
        if not tem:
            faltam.append((cmd, para_que, obrig, mac_cmd if mac else linux_cmd))
    if mostrar:
        print("Requisitos desta máquina:")
        for estado, cmd, versao, para_que in linhas:
            marca = {"ok": "  ok     ", "FALTA": "  FALTA  ", "opcional": "  falta  "}[estado]
            print(f"{marca}{cmd:<10} {versao:<6} {para_que}{'' if estado != 'opcional' else ' (opcional)'}")
        if faltam:
            print("Como instalar o que falta:")
            for cmd, _, obrig, como in faltam:
                print(f"  {cmd}{'' if obrig else ' (opcional)'}: {como}")
            if mac and not shutil.which("brew"):
                print("  (o brew é o instalador do Mac: https://brew.sh)")
    return faltam


def instalar_requisitos(faltam: list[tuple]) -> None:
    """Instala o que falta pelo brew (Mac) ou pipx, um por vez, mostrando o comando. Só roda quando o Fundador pediu."""
    import subprocess
    for cmd, _, _, como in faltam:
        comando = como.split("  ou  ")[0].strip()
        if comando.startswith("curl") or comando.startswith("xcode-select"):
            print(f"- {cmd}: rode você mesmo: {comando}")
            continue
        print(f"- {cmd}: {comando}")
        r = subprocess.run(comando, shell=True)
        print(f"  {'instalado' if r.returncode == 0 and shutil.which(cmd) else 'não instalou; rode à mão: ' + comando}")


# ---------------------------------------------------------------- cofre de senhas

def _cofre_servico(destino: Path) -> str:
    return f"lmdf:{destino.name}"


def _keychain_ok() -> bool:
    return sys.platform == "darwin" and shutil.which("security") is not None


def _cofre_arquivo(destino: Path) -> Path:
    return destino / "cofre" / "senhas.json"


def _cofre_ler_arquivo(destino: Path) -> dict:
    arq = _cofre_arquivo(destino)
    return json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {}


def _cofre_gravar_arquivo(destino: Path, dados: dict) -> None:
    arq = _cofre_arquivo(destino)
    arq.parent.mkdir(parents=True, exist_ok=True)
    arq.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    try:
        arq.chmod(0o600); arq.parent.chmod(0o700)
    except OSError:
        pass


def _cofre_registro(destino: Path, acao: str, nome: str) -> None:
    """Quem pediu o quê, sem o valor. Fica em memoria/cofre-acessos.log."""
    log = destino / "memoria" / "cofre-acessos.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a", encoding="utf-8") as f:
        f.write(f"{dt.datetime.now():%Y-%m-%d %H:%M} · {acao} · {nome}\n")


def cmd_cofre(a) -> int:
    """Senhas do Fundador. No Mac ficam no Keychain do sistema (cifradas pelo macOS); em outros sistemas, em
    cofre/senhas.json com permissão 600 (fora do git). Mostrar uma senha é só quando o Fundador pede a dele."""
    import getpass, subprocess
    destino = destino_de(a.pasta)
    servico = _cofre_servico(destino)
    indice = destino / "cofre" / "indice.json"  # nomes, usuários e links; nunca a senha
    lista = json.loads(indice.read_text(encoding="utf-8")) if indice.exists() else {}
    if a.acao == "listar":
        if not lista:
            print("Cofre vazio. Guardar: python3 .lmdf/lmdf.py cofre guardar NOME --usuario USUARIO"); return 0
        print(f"Cofre ({'Keychain do Mac' if _keychain_ok() else 'arquivo cofre/senhas.json'}):")
        for nome, d in sorted(lista.items()):
            print(f"  {nome:<24} {d.get('usuario', ''):<30} {d.get('url', '')}  (guardada em {d.get('em', '?')})")
        return 0
    if not a.nome:
        return erro("informe o nome: python3 .lmdf/lmdf.py cofre guardar netflix --usuario email@x.com")
    nome = a.nome.strip().lower()
    if a.acao == "guardar":
        senha = a.senha or getpass.getpass(f"Senha de {nome} (não aparece ao digitar): ")
        if not senha:
            return erro("senha vazia")
        if _keychain_ok():
            subprocess.run(["security", "delete-generic-password", "-s", servico, "-a", nome], capture_output=True)
            r = subprocess.run(["security", "add-generic-password", "-s", servico, "-a", nome, "-w", senha, "-U",
                                "-l", f"LM Digital Framework · {destino.name} · {nome}"], capture_output=True, text=True)
            if r.returncode != 0:
                return erro("o Keychain recusou: " + r.stderr.strip())
        else:
            dados = _cofre_ler_arquivo(destino); dados[nome] = senha; _cofre_gravar_arquivo(destino, dados)
        lista[nome] = {"usuario": a.usuario or lista.get(nome, {}).get("usuario", ""), "url": a.url or lista.get(nome, {}).get("url", ""),
                       "em": dt.date.today().isoformat()}
        indice.parent.mkdir(parents=True, exist_ok=True)
        indice.write_text(json.dumps(lista, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        try:
            indice.chmod(0o600); indice.parent.chmod(0o700)
        except OSError:
            pass
        _cofre_registro(destino, "guardou", nome)
        print(f"Guardada: {nome}" + (f" ({lista[nome]['usuario']})" if lista[nome]["usuario"] else ""))
        return 0
    if a.acao == "mostrar":
        if _keychain_ok():
            r = subprocess.run(["security", "find-generic-password", "-s", servico, "-a", nome, "-w"], capture_output=True, text=True)
            if r.returncode != 0:
                return erro(f"não há senha guardada com o nome '{nome}'. Veja: python3 .lmdf/lmdf.py cofre listar")
            senha = r.stdout.rstrip("\n")
        else:
            senha = _cofre_ler_arquivo(destino).get(nome)
            if senha is None:
                return erro(f"não há senha guardada com o nome '{nome}'.")
        _cofre_registro(destino, "mostrou", nome)
        d = lista.get(nome, {})
        print(f"{nome}: usuário {d.get('usuario') or '-'} · senha {senha}" + (f" · {d['url']}" if d.get("url") else ""))
        return 0
    if a.acao == "apagar":
        if not a.confirmar:
            return erro("apagar é decisão do Fundador: repita com --confirmar")
        if _keychain_ok():
            subprocess.run(["security", "delete-generic-password", "-s", servico, "-a", nome], capture_output=True)
        else:
            dados = _cofre_ler_arquivo(destino); dados.pop(nome, None); _cofre_gravar_arquivo(destino, dados)
        lista.pop(nome, None)
        indice.write_text(json.dumps(lista, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        _cofre_registro(destino, "apagou", nome)
        print(f"Apagada: {nome}")
        return 0
    return erro("ação desconhecida")


def cmd_cerebro(a) -> int:
    """Abre o Second Brain da empresa em localhost (servidor em .lmdf/cerebro/servidor.py)."""
    import subprocess
    destino = destino_de(a.pasta)
    servidor = destino / ".lmdf" / "cerebro" / "servidor.py"
    if not servidor.exists():
        return erro("o Second Brain não está nesta instalação. Rode: python3 .lmdf/lmdf.py atualizar")
    args = [sys.executable, str(servidor), "--porta", str(a.porta)] + (["--sem-abrir"] if a.sem_abrir else [])
    return subprocess.run(args, cwd=str(destino)).returncode


def cmd_escritorio(a) -> int:
    """Abre o escritório virtual e o CRM de prospecção (servidor em .lmdf/escritorio/servidor.py)."""
    import subprocess
    destino = destino_de(a.pasta)
    servidor = destino / ".lmdf" / "escritorio" / "servidor.py"
    if not servidor.exists():
        return erro("o escritório não está nesta instalação. Rode: python3 .lmdf/lmdf.py atualizar")
    (destino / "escritorio" / "dados").mkdir(parents=True, exist_ok=True)
    args = [sys.executable, str(servidor), "--porta", str(a.porta)] + (["--sem-abrir"] if a.sem_abrir else [])
    return subprocess.run(args, cwd=str(destino)).returncode


def cmd_requisitos(a) -> int:
    faltam = verificar_requisitos()
    if a.instalar and faltam:
        instalar_requisitos(faltam)
        print()
        faltam = verificar_requisitos()
    return 1 if any(obrig for _, _, obrig, _ in faltam) else 0


CODIGO_HASH = "cdb339ed690c7eddcd289f99a95ee6a5f1a7ba14972253fd9e711579f29c7b79"  # sha256 do código de instalação; não é segurança, é a porteira de quem recebeu o framework


def conferir_codigo(codigo: str | None, automatico: bool) -> bool:
    """A instalação pede um código. Quem não tem, não instala."""
    for tentativa in range(3):
        valor = codigo if codigo else perguntar("Código de instalação", "", automatico)
        if hashlib.sha256((valor or "").strip().encode()).hexdigest() == CODIGO_HASH:
            return True
        if codigo or automatico:
            return False
        print("Código incorreto.")
        codigo = None
    return False


def cmd_instalar(a) -> int:
    destino = Path(a.destino).expanduser().resolve()
    origem = origem_de(destino)
    if (destino / ".lmdf").exists():
        return erro(f"{destino} já tem uma instalação. Use: python3 {destino}/.lmdf/lmdf.py atualizar")
    if not conferir_codigo(a.codigo, a.sim):
        return erro("código de instalação inválido. Peça o código a quem passou o framework.")
    faltam = verificar_requisitos()
    obrigatorios = [f for f in faltam if f[2]]
    if obrigatorios and not a.sim:
        resposta = perguntar("Faltam itens obrigatórios. Instalar agora o que der pelo brew/pipx? (s/n)", "s", False)
        if resposta.lower().startswith("s"):
            instalar_requisitos(faltam)
            faltam = verificar_requisitos(mostrar=False)
            obrigatorios = [f for f in faltam if f[2]]
    if obrigatorios:
        return erro("instale o que está marcado como FALTA e rode o instalar de novo (ou `python3 lmdf.py requisitos --instalar`).")
    if faltam:
        print("Itens opcionais faltando: a skill `metodo` avisa quando precisar deles. Depois: python3 .lmdf/lmdf.py requisitos --instalar")
    print()
    respostas = cadastro_rapido(a.sim)
    destino.mkdir(parents=True, exist_ok=True)
    nucleo, modelos = origem / "nucleo", origem / "nucleo" / "modelos"

    # núcleo (o que a atualização troca)
    trocar(nucleo / "CONSTITUICAO.md", destino / ".lmdf" / "CONSTITUICAO.md")
    trocar(nucleo / "instrucoes-da-ceo.md", destino / ".lmdf" / "instrucoes-da-ceo.md")
    if (nucleo / "integracoes").is_dir():
        trocar(nucleo / "integracoes", destino / ".lmdf" / "integracoes")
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
    for pasta in ("skills", "memoria/diario", "conhecimento/notas", "conhecimento/fontes", "metodos", "casos", "entrada"):
        (destino / pasta).mkdir(parents=True, exist_ok=True)
    for rel in ("casos/README.md", "casos/_modelo-de-caso.md", "entrada/README.md"):
        copiar_se_nao_existe(modelos / rel, destino / rel)
    if (nucleo / "ganchos").is_dir():
        trocar(nucleo / "ganchos", destino / ".lmdf" / "ganchos")
    if (nucleo / "cerebro").is_dir():
        trocar(nucleo / "cerebro", destino / ".lmdf" / "cerebro")
    if (nucleo / "escritorio").is_dir():
        trocar(nucleo / "escritorio", destino / ".lmdf" / "escritorio")
        copiar_se_nao_existe(modelos / "escritorio", destino / "escritorio")

    gravar_cadastro(destino, respostas)
    gerar_catalogo(destino)
    sincronizar_cargos(destino)
    criados, _ = sincronizar_skills(destino)
    sincronizar_agentes(destino)
    gerar_catalogo_de_skills(destino)
    gravar_pedidos(destino, ler_pedidos(destino))
    if respostas["git"] == "s" and not (destino / ".git").exists() and shutil.which("git"):
        import subprocess
        subprocess.run(["git", "init", "-q", str(destino)], check=False)
    print(f"LM Digital Framework {versao(origem)} instalado em {destino}")
    print(f"- Áreas instaladas: {', '.join(areas_instaladas(destino))}")
    print(f"- Skills ligadas: {criados // 2}")
    print(f"Próximo passo: cd {destino} && claude  e peça o primeiro trabalho (a entrevista completa, /entrevista-inicial, é opcional)")
    print(f"Second Brain (o painel do que a empresa sabe): python3 {destino}/.lmdf/lmdf.py cerebro")
    print(f"Escritório virtual e CRM de prospecção: python3 {destino}/.lmdf/lmdf.py escritorio")
    if not a.sim and perguntar("Abrir o Second Brain no navegador agora? (s/n)", "s", False).lower().startswith("s"):
        import subprocess
        print("Abrindo em http://localhost:4777 (Ctrl+C para parar)")
        subprocess.run([sys.executable, str(destino / ".lmdf" / "cerebro" / "servidor.py")], cwd=str(destino))
    return 0


def cmd_atualizar(a) -> int:
    destino = destino_de(a.pasta)
    origem = origem_de(destino)
    antes, depois = versao(destino / ".lmdf"), versao(origem)
    def numero(v: str) -> tuple:
        return tuple(int(x) for x in v.split(".") if x.isdigit()) if v != "?" else (0,)
    if numero(depois) < numero(antes):
        return erro(f"a fonte em {origem} tem a versão {depois}, mais velha que a instalada ({antes}). "
                    f"Atualizar daria um passo para trás. Rode primeiro: git -C {origem} pull")
    faltando = [n for n in ("CONSTITUICAO.md", "instrucoes-da-ceo.md", "skills", "agentes") if not (origem / "nucleo" / n).exists()]
    if faltando:
        return erro(f"a fonte do framework em {origem} está desatualizada (versão {depois}, faltam: {', '.join(faltando)}). "
                    f"Rode primeiro: git -C {origem} pull")
    trocar(origem / "nucleo" / "CONSTITUICAO.md", destino / ".lmdf" / "CONSTITUICAO.md")
    trocar(origem / "nucleo" / "instrucoes-da-ceo.md", destino / ".lmdf" / "instrucoes-da-ceo.md")
    if (origem / "nucleo" / "integracoes").is_dir():
        trocar(origem / "nucleo" / "integracoes", destino / ".lmdf" / "integracoes")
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
    avisos = migrar_portas(origem, destino) + avisos_de_migracao(destino, aplicar=a.aplicar_ajustes)
    # modelos novos que a empresa ainda não tem (só acrescenta; nunca troca o que já existe)
    for rel in ("organizacao/rotinas/README.md", "organizacao/rotinas/_modelo.md", "casos/README.md",
                "casos/_modelo-de-caso.md", "entrada/README.md"):
        copiar_se_nao_existe(origem / "nucleo" / "modelos" / rel, destino / rel)
    for pasta in ("metodos", "casos", "entrada"):
        (destino / pasta).mkdir(parents=True, exist_ok=True)
    if (origem / "nucleo" / "ganchos").is_dir():
        trocar(origem / "nucleo" / "ganchos", destino / ".lmdf" / "ganchos")
    if (origem / "nucleo" / "cerebro").is_dir():
        trocar(origem / "nucleo" / "cerebro", destino / ".lmdf" / "cerebro")
    if (origem / "nucleo" / "escritorio").is_dir():
        trocar(origem / "nucleo" / "escritorio", destino / ".lmdf" / "escritorio")
        copiar_se_nao_existe(origem / "nucleo" / "modelos" / "escritorio", destino / "escritorio")
    gerar_catalogo(destino)
    if not gerar_catalogo_de_skills(destino):
        avisos.append("organizacao/catalogo-de-skills.md não tem as marcas do trecho do núcleo "
                      f"({INICIO_SKILLS} … {FIM_SKILLS}); a tabela das skills de base não foi atualizada.")
    cg, cr = sincronizar_cargos(destino)
    sincronizar_skills(destino)
    gerados, removidos, pulados = sincronizar_agentes(destino)
    print(f"Núcleo atualizado: {antes} → {depois}. Dados da empresa intactos.")
    print(f"- Skills de cargo: {cg} gerada(s) ou atualizada(s), {cr} removida(s).")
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
    cg, cr = sincronizar_cargos(destino)
    print(f"Skills de cargo: {cg} gerada(s) ou atualizada(s), {cr} removida(s).")
    criados, removidos = sincronizar_skills(destino)
    print(f"Atalhos de skills: {criados} criado(s), {removidos} removido(s).")
    gerados, apagados, pulados = sincronizar_agentes(destino)
    print(f"Subagentes (só quem executa como ferramenta): {gerados} gerado(s) ou atualizado(s), {apagados} removido(s).")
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
    s.add_argument("--codigo", help="código de instalação (senão, é perguntado)")
    s = sub.add_parser("nichos"); s.add_argument("--pasta"); s.add_argument("--adicionar"); s.add_argument("--remover")
    s.add_argument("--confirmar", action="store_true")
    sub.add_parser("verificar-pacotes", help="(mantenedor) valida os pacotes e refaz o índice de nichos")
    for nome in ("sincronizar", "status"):
        s = sub.add_parser(nome); s.add_argument("--pasta")
    s = sub.add_parser("atualizar"); s.add_argument("--pasta")
    s.add_argument("--aplicar-ajustes", action="store_true", help="troca as linhas antigas que contradizem a Constituição")
    s = sub.add_parser("cofre", help="senhas do Fundador: guardar, listar, mostrar, apagar")
    s.add_argument("acao", choices=("guardar", "listar", "mostrar", "apagar")); s.add_argument("nome", nargs="?")
    s.add_argument("--usuario"); s.add_argument("--url"); s.add_argument("--senha", help="(evite: fica no histórico do terminal; sem ela, é perguntada às escondidas)")
    s.add_argument("--confirmar", action="store_true"); s.add_argument("--pasta")
    s = sub.add_parser("cerebro", help="abre o Second Brain da empresa em localhost"); s.add_argument("--pasta")
    s.add_argument("--porta", type=int, default=4777); s.add_argument("--sem-abrir", action="store_true")
    s = sub.add_parser("escritorio", help="abre o escritório virtual e o CRM de prospecção em localhost"); s.add_argument("--pasta")
    s.add_argument("--porta", type=int, default=4321); s.add_argument("--sem-abrir", action="store_true")
    s = sub.add_parser("requisitos", help="confere o que a máquina precisa ter (git, claude, gh, yt-dlp...)")
    s.add_argument("--instalar", action="store_true", help="instala o que falta pelo brew ou pipx")
    s = sub.add_parser("salvar", help="guarda a empresa no git (um commit)"); s.add_argument("--pasta")
    s.add_argument("-m", "--mensagem")
    s = sub.add_parser("pedidos", help="lista oficial de pedidos: novo, mudar, listar")
    s.add_argument("acao", nargs="?", choices=("novo", "mudar", "listar"), default="listar")
    s.add_argument("id", nargs="?"); s.add_argument("--pasta"); s.add_argument("--titulo"); s.add_argument("--dono")
    s.add_argument("--prazo"); s.add_argument("--status"); s.add_argument("--nota"); s.add_argument("--por")
    s.add_argument("--pediu"); s.add_argument("--palavras", help="as palavras exatas do Fundador")
    s.add_argument("--todos", action="store_true")
    s = sub.add_parser("areas"); s.add_argument("--pasta"); s.add_argument("--manter"); s.add_argument("--adicionar")
    s.add_argument("--confirmar", action="store_true", help="remove de fato (só depois do aprovado do Fundador)")
    a = p.parse_args()
    return {"instalar": cmd_instalar, "atualizar": cmd_atualizar, "areas": cmd_areas,
            "sincronizar": cmd_sincronizar, "status": cmd_status,
            "nichos": cmd_nichos, "verificar-pacotes": cmd_verificar_pacotes,
            "salvar": cmd_salvar, "pedidos": cmd_pedidos, "requisitos": cmd_requisitos, "cerebro": cmd_cerebro, "escritorio": cmd_escritorio, "cofre": cmd_cofre}[a.comando](a)


if __name__ == "__main__":
    sys.exit(main())
