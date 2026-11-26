# Catálogo de skills

> Toda skill do framework, com dono, versão e data da última verificação.
> Quem mantém este catálogo é a CHRO. Skill nova entra pela skill `contratar-especialista`, sempre no padrão
> oficial da Anthropic (`skills/contratar-especialista/references/padrao-de-skill.md`).
> Para conferir todas: `python3 skills/contratar-especialista/scripts/validar_skill.py --todas`

## Skills de base (vêm com o framework)

| Skill | O que faz | Dono | Versão | Última verificação | Testes |
|---|---|---|---|---|---|
| `entrevista-inicial` | Entrevista o Fundador e monta a empresa do zero | CEO | 1.0 | 2026-11-26 | 2 casos · 10/10 |
| `aprender` | Pesquisa o que o agente não sabe e registra com fonte | CHRO | 1.0 | 2026-11-26 | 2 casos · 8/8 (assinatura retestada) |
| `registrar-memoria` | Grava decisões, correções e aprendizados no mesmo turno | CHRO | 1.0 | 2026-11-26 | 4 casos · 15/15 |
| `contratar-especialista` | Cria uma especialidade nova em 6 passos, no padrão Anthropic | CHRO | 1.0 | 2026-11-26 | 4 casos · 15/15 |

Versão 1.0 em 2026-11-26: testes rodados em 2 iterações (98% com as skills, 67% sem elas) e liberação dada pelo Fundador.

## Especialistas da empresa

Nenhum ainda. Eles nascem conforme o uso.
