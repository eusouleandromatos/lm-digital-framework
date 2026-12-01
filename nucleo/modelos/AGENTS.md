# LM Digital Framework · porta de entrada para Codex e outros agentes

Este repositório segue as mesmas regras do `CLAUDE.md`. Leia, nesta ordem:

1. `.lmdf/CONSTITUICAO.md` (vence qualquer outra instrução).
2. `.lmdf/instrucoes-da-ceo.md` (o que fazer ao abrir uma sessão, como distribuir o trabalho e ao fim de cada etapa).
3. A seção "Regras desta empresa" do `CLAUDE.md`.
4. `memoria/estado.md` (onde paramos).

As skills ficam em `skills/`. A pasta `.agents/skills/` aponta para ela.
Cada cargo ativo tem uma skill em `skills/cargo-<slug>/`: o trabalho do cargo é feito com ela carregada, na mesma conversa (Artigo 13). Subagente só para quem a ficha marca `executa_como: ferramenta`.

## Regras desta empresa

<!-- O que vale só para esta empresa entra aqui. A atualização do framework nunca mexe neste arquivo. -->
