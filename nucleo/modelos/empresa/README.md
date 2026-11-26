# A empresa em 5 camadas

> Preenchida pela skill `entrevista-inicial`. Enquanto `0-identidade.md` não existir, a empresa ainda não foi entrevistada.

| Camada | Arquivo | O que guarda | Revisar a cada |
|---|---|---|---|
| 0 · Identidade | `0-identidade.md` | Nome, o que faz, fundador, onde atua, idioma | 12 meses |
| 1 · Estratégia | `1-estrategia.md` | Meta de 90 dias, gargalo, o que a empresa não faz | 90 dias |
| 2 · Marca e regras | `2-marca-e-regras.md` | Tom de voz, logo, cores, fontes, travas extras | 60 dias |
| 3 · Produtos | `3-produtos.md` | O que vende, preço, cliente ideal, canais, entrega | 30 dias |
| 4 · Operação | `4-operacao.md` | Ferramentas, pessoas, rotina, o que toma tempo | 7 dias |

## Regra de precedência
A camada de número menor vence a de número maior. Se `3-produtos.md` contradiz `0-identidade.md`,
vale a identidade, e a CEO pergunta ao Fundador qual das duas está desatualizada.

## Cabeçalho de toda camada
```markdown
---
camada: 0
atualizado_em: AAAA-MM-DD
revisar_em: AAAA-MM-DD
fonte: entrevista inicial | pesquisa (ver conhecimento/notas/...) | decisão do Fundador
---
```

## Lacunas
Toda camada termina com uma seção "Lacunas": o que ainda não se sabe. Lacuna não é preenchida com chute (Artigo 4).
