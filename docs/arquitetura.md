# Arquitetura

> Como o LM Digital Framework é montado e por quê. Versão 2.0.0.

## Produto e instalação

| Onde | O que fica | Quem muda |
|---|---|---|
| **Repositório** (GitHub) | `lmdf.py`, `nucleo/`, `areas/`, `nichos/`, `ferramentas/`, `docs/` | Só a LM Digital Makers |
| **Instalação** · `.lmdf/` | Cópia do núcleo (Constituição, instruções da CEO, skills, modelos de agente), das áreas que a empresa manteve, do índice de nichos e do nicho dela | A atualização troca a pasta inteira |
| **Instalação** · resto da pasta | `empresa/`, `memoria/`, `conhecimento/`, `aprendizado/`, `agentes/`, `organizacao/`, `skills/` | A empresa. A atualização nunca mexe |

```
~/minha-empresa/
├── .lmdf/                 núcleo instalado (CONSTITUICAO.md, skills/, areas/, lmdf.py, versao, origem)
├── .claude/               settings.json (hook de início de sessão) e skills/ (atalhos)
├── .agents/skills/        atalhos para o Codex e outras ferramentas
├── CLAUDE.md · AGENTS.md  porta de entrada
├── empresa/               cadastro do instalador + 5 camadas da entrevista
├── organizacao/           organograma, alçadas, matriz, carteira, rituais, emendas, catálogos
├── agentes/               CEO, CHRO e os cargos ativados
├── skills/                especialistas que a empresa criou
├── aprendizado/           regras aprendidas com as skills do núcleo
├── conhecimento/          o que o time pesquisou, com fonte
└── memoria/               estado, decisões e diário
```

## Ciclo de vida

```
instalar (cadastro rápido de 4 perguntas)
   ↓
/entrevista-inicial (a CEO conhece o negócio)
   ↓
escolher áreas → remover as que não servem (com o aprovado do Fundador)
   ↓
ativar os primeiros cargos → trabalhar → aprender (skills novas, regras, conhecimento)
   ↓
atualizar o núcleo quando sair versão nova (os dados ficam intactos)
```

## Os cinco pilares

| Pilar | O que é | Onde mora |
|---|---|---|
| **Leis** | Uma Constituição curta que vence qualquer outro arquivo, com as emendas da empresa por cima | `.lmdf/CONSTITUICAO.md` + `organizacao/emendas.md` |
| **Empresa em camadas** | A empresa descrita em 5 camadas, da identidade à operação, cada uma com prazo de revisão | `empresa/` |
| **Agentes em quatro arquivos** | Ficha, identidade, memória e conhecimento. Cada agente ativo vira uma **skill de cargo** gerada da ficha, que a CEO carrega na mesma conversa (o chapéu); subagente só para quem executa como ferramenta (Artigo 13, v2.0) | `agentes/<cargo>/` + `skills/cargo-*/` |
| **Conhecimento com fonte** | Notas com fonte, data, confiança e prazo de revisão, listadas num índice | `conhecimento/` |
| **Memória escrita** | Estado, decisões, diário e regras aprendidas, escritos no mesmo turno e nunca apagados | `memoria/` + `aprendizado/` |

## Decisões técnicas

| Decisão | Por quê | Alternativa descartada |
|---|---|---|
| Separar núcleo (`.lmdf/`) e dados | A atualização não pode apagar o que a empresa aprendeu | Tudo misturado (a primeira atualização apagaria o aprendizado) |
| Regras aprendidas das skills do núcleo em `aprendizado/` | A skill é trocada na atualização; a regra é da empresa | Regras dentro da `SKILL.md` do núcleo |
| Áreas (horizontais) separadas de nichos (verticais) | Toda empresa tem marketing e finanças; só o síndico precisa de assembleia e rateio | Um pacote por profissão com tudo junto (repetiria marketing em cada um) |
| Pacotes de área removíveis | Skill instalada ocupa a atenção da IA em toda sessão; o que não serve atrapalha | Instalar todas as áreas e deixá-las paradas |
| Cadastro rápido no instalador, entrevista na IA | Dados simples no terminal; o que exige inteligência (resumir, pesquisar, propor) fica com a CEO | Entrevista inteira no terminal |
| Instalador em Python, só biblioteca padrão | Funciona sem instalar nada além do Python | `npx` (fica para quando houver distribuição paga) |
| Tudo em Markdown e YAML | O Fundador lê e corrige sem programar | Banco de dados |
