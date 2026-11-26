# Arquitetura

> Como o LM Digital Framework é montado e por quê.

## Os cinco pilares

| Pilar | O que é | Onde mora |
|---|---|---|
| **Leis** | Uma Constituição curta que vence qualquer outro arquivo | `CONSTITUICAO.md` |
| **Empresa em camadas** | A empresa descrita em 5 camadas, da identidade à operação, cada uma com prazo de revisão. A camada mais estável vence a mais volátil | `empresa/` |
| **Agentes em quatro arquivos** | Cada agente tem ficha (o que faz), identidade (como é), memória (o que aprendeu) e conhecimento (o que lê), ativados sempre na mesma ordem | `agentes/<cargo>/` |
| **Conhecimento com fonte** | Tudo o que é aprendido vira uma nota com fonte, data, confiança e prazo de revisão, listada num índice | `conhecimento/` |
| **Memória escrita** | Estado atual, decisões e diário, escritos no mesmo turno e nunca apagados | `memoria/` |

## Como as peças conversam

```
Fundador ──pede──▶ CEO ──lê──▶ memoria/estado.md + empresa/
                    │
                    ├──distribui──▶ diretor ──usa──▶ skills/ (especialistas)
                    │                          └──consulta──▶ conhecimento/
                    │
                    ├──não sabe──▶ skill aprender ──escreve──▶ conhecimento/notas/
                    └──decidiu ou foi corrigida──▶ skill registrar-memoria ──escreve──▶ memoria/ + agentes/*/memoria.md
```

## Decisões técnicas

| Decisão | Por quê | Alternativa descartada |
|---|---|---|
| Tudo em Markdown e YAML | O Fundador lê e corrige qualquer arquivo sem programar; funciona no Claude Code, no Codex e no Antigravity | Banco de dados (ninguém lê sem ferramenta) |
| Skills na pasta `skills/`, com atalhos em `.claude/skills` e `.agents/skills` | Um lugar só para editar, lido por várias ferramentas | Uma cópia por ferramenta (divergem com o tempo) |
| Hook de início de sessão mostra `memoria/estado.md` | A CEO sempre começa sabendo onde parou, mesmo que alguém esqueça de pedir | Confiar que o agente vai lembrar de ler |
| Só CEO e CHRO ativas na instalação | Começa do zero; cada cargo entra quando houver trabalho real | Ativar os 27 cargos de uma vez (custo e confusão) |

## Próximas etapas previstas

1. Entrevista inicial da LM Digital Makers e primeira diretoria.
2. Diretores como subagentes do Claude Code, cada um com a lista fechada das ferramentas da carteira.
3. Placar por cargo.
4. Busca no conhecimento quando as notas passarem de algumas dezenas.
