# LM Digital Framework

> A empresa de um homem só, comandada por um time de agentes.

O LM Digital Framework transforma o Claude Code (ou o Codex, ou o Antigravity) numa empresa com hierarquia:
um **Fundador e Presidente** humano, uma **CEO** de IA, uma diretoria que cresce conforme a necessidade
e especialistas que aprendem e não esquecem.

## Como começar

1. Abra esta pasta no Claude Code.
2. Digite `/entrevista-inicial`. A CEO vai entrevistar você para conhecer a empresa.
3. Com as respostas, ela monta a empresa do zero e propõe os primeiros cargos. Você aprova.

Nada é presumido sobre a sua empresa. Tudo vem da entrevista ou de uma fonte pesquisada.

## Como a pasta está organizada

```
lm-digital-framework/
├── CONSTITUICAO.md        as leis do framework (valem para todo agente)
├── CLAUDE.md / AGENTS.md  porta de entrada para Claude Code e Codex
├── organizacao/           organograma, alçadas, matriz de decisão, ferramentas, rituais e catálogos
├── agentes/               um agente por pasta: ficha, identidade, memória e conhecimento
├── skills/                as especialidades, no padrão oficial de skills da Anthropic
├── empresa/               a sua empresa em 5 camadas, preenchida pela entrevista
├── conhecimento/          o que o time pesquisou e aprendeu, sempre com fonte
├── memoria/               estado atual, decisões e diário (é assim que o time nunca esquece)
└── docs/                  histórico e decisões do próprio framework
```

## Os dois tipos de conteúdo

| Tipo | Pastas | Vai junto se o framework for vendido? |
|---|---|---|
| **Framework** | `CONSTITUICAO.md`, `organizacao/` (modelos), `agentes/_modelo`, `skills/` (sem as memórias e regras da empresa), `docs/` | Sim |
| **Dados da sua empresa** | `empresa/`, `conhecimento/`, `memoria/`, memórias dos agentes | Não, nunca |

## Origem

Escrito do zero pela LM Digital Makers em 26/11/2026. As ideias gerais (agentes com cargo,
memória escrita, camadas da empresa) são práticas comuns de mercado. Nenhum arquivo de outro framework foi copiado.
