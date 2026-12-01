# LM Digital Framework

> A empresa de um homem só, comandada por um time de agentes.

Instale numa pasta e o Claude Code (ou o Codex) vira uma empresa com hierarquia: um **Fundador e Presidente** humano,
uma **CEO** de IA, uma diretoria que se forma conforme o seu negócio e especialistas que aprendem e não esquecem.
Serve para qualquer área: contador, clínica, loja física, infoprodutor, agência, prestador de serviço.

## Acesso

O framework é distribuído **só por convite**. Quem recebeu o convite no GitHub segue o passo a passo de
`docs/acesso-por-convite.md`.

## Instalar

Precisa de: Python 3, o Claude Code (ou o Codex) e a ferramenta `gh` do GitHub, com login feito na conta convidada.

```bash
gh repo clone eusouleandromatos/lm-digital-framework ~/.lmdf-fonte
python3 ~/.lmdf-fonte/lmdf.py instalar ~/minha-empresa
```

O instalador faz um cadastro rápido com 4 perguntas (nome da empresa, seu nome, idioma e git) e monta a pasta.
Depois:

```bash
cd ~/minha-empresa && claude
```

e digite `/entrevista-inicial`. A CEO entrevista você sobre o negócio, escolhe as áreas que fazem sentido, remove as que
não servem (com o seu aprovado) e propõe os primeiros cargos. A partir daí o time aprende o negócio com o uso.

## Comandos (dentro da pasta instalada)

| Comando | O que faz |
|---|---|
| `python3 .lmdf/lmdf.py status` | Versão, áreas e skills instaladas |
| `python3 .lmdf/lmdf.py areas` | Áreas instaladas e disponíveis |
| `python3 .lmdf/lmdf.py areas --manter a,b --confirmar` | Remove as áreas que o negócio não usa |
| `python3 .lmdf/lmdf.py areas --adicionar NOME` | Traz uma área de volta |
| `python3 .lmdf/lmdf.py nichos` | Nichos instalados e disponíveis |
| `python3 .lmdf/lmdf.py nichos --adicionar SLUG` | Baixa o pacote de um nicho (ex.: `gestao-condominial`) |
| `python3 .lmdf/skills/metodo/scripts/buscar_fontes.py "tema"` | Mapeia fontes do YouTube com filtro de alcance para um playbook (skill `metodo`) |
| `python3 .lmdf/lmdf.py requisitos --instalar` | Confere e instala o que a máquina precisa (git, claude, gh, yt-dlp, ffmpeg, whisper, pdftotext) |
| `python3 .lmdf/lmdf.py pedidos` | Pedidos abertos (`novo`, `mudar`, `--todos`) |
| `python3 .lmdf/lmdf.py salvar -m "..."` | Guarda a empresa no git (um commit por etapa) |
| `python3 .lmdf/integracoes/orca.py preparar` | Gera as almas dos bots do Orca e o plano das automações (`integracoes/orca/`) |
| `python3 .lmdf/integracoes/orca.py automacoes --criar` | Cria no Orca, desligadas, as automações das rotinas com `orca_agenda` |
| `python3 .lmdf/lmdf.py sincronizar` | Liga as skills novas e gera os subagentes dos cargos ativos (`.claude/agents/`) |
| `python3 .lmdf/lmdf.py atualizar` | Atualiza o framework sem tocar nos dados da empresa (rode `git pull` em `~/.lmdf-fonte` antes) |

## Para o mantenedor: criar e atualizar nichos

No repositório-fonte, use a skill `criar-pacote` e confira com `python3 lmdf.py verificar-pacotes`: ele valida os
pacotes, lista as informações vencidas e refaz `nichos/INDICE.md`. Depois de publicar no GitHub, as instalações
recebem a versão nova com `atualizar`.

## O que tem neste repositório

```
lm-digital-framework/
├── lmdf.py        o instalador
├── VERSAO
├── nucleo/        Constituição, agentes de base (CEO e CHRO), skills de base e os modelos das pastas da empresa
├── areas/         pacotes de área: marketing, comercial, produto digital, tecnologia, operações, finanças, jurídico
├── nichos/        pacotes de profissão (gestão condominial, advocacia trabalhista…), atualizados sempre
├── ferramentas/   o que o mantenedor usa para criar e manter pacotes (skill criar-pacote)
└── docs/          arquitetura, histórico e análises
```

Este repositório é só o produto. Os dados de cada empresa ficam na pasta onde o framework foi instalado e nunca voltam para cá.

## Origem

Escrito do zero pela LM Digital Makers em 2026. As skills seguem o padrão público de skills da Anthropic.
Nenhum arquivo de outro framework foi copiado.
