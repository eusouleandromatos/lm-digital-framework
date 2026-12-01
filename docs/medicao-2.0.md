# Medição · cargos como subagentes (1.8) x cargos como skills (2.0)

Feita em 01/12/2026 em duas cópias da mesma empresa (AgentIA), com o mesmo pedido, só leitura, modelo Sonnet nas duas:
"A Priscila respondeu no Direct: 'quanto custa?'. Responde pra ela."

| | 1.8 · subagente por cargo | 2.0 · skill de cargo |
|---|---|---|
| Contextos abertos | 2 (CEO + subagente do CRO) | 1 |
| Palavras lidas (soma, com repetição entre contextos) | 14.525 (+2,3 mil lidas por engano ao escolher o cargo; +3,8 mil se o subagente lesse `decisoes.md` inteiro, como a ficha manda) | 12.641 |
| Lido duas vezes | Constituição, emendas, CLAUDE.md, estado.md (3,3 mil palavras) | nada |
| Regra "sem preço no Direct" | Respeitada | Respeitada |
| Onde a regra chegou ao texto | Só porque o subagente leu a ficha, a memória e a rotina do cargo; a CEO sozinha não a tinha | A skill do cargo traz ficha, travas e memória para a mesma conversa |
| Quem viu a conversa inteira | Só a CEO; o subagente recebeu um resumo | A mesma conversa |

## Leitura

- Num pedido simples e de um cargo só, a economia foi de 13 % em leitura e de um contexto inteiro. O ganho cresce com
  pedidos de vários cargos (cada subagente a mais relia 3,3 mil palavras de base) e com conversas longas, em que o
  subagente não vê o que já foi dito. Foi esse último ponto que fez o CRO configurar o Google em 30/11.
- A regra de negócio ficou protegida nas duas versões porque está escrita em cinco lugares. Na 2.0 ela também está na
  ferramenta: o gancho `travas.py` barra publicar e enviar sem `LMDF_APROVADO=1`.
- Hipótese ainda aberta: o custo em tokens de verdade (não só palavras lidas) e a qualidade em pedidos compostos. A
  medir nas duas primeiras semanas de uso real, com o placar da revisão semanal.

## Regra que fica

Subagente só quando a ficha diz `executa_como: ferramenta`: leitura pesada (prospecção pelo navegador, estudo de
fontes) ou trabalho paralelo. O resto é skill de cargo.
