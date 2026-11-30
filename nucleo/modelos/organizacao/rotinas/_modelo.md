---
rotina: "[Nome da rotina]"
dono: "[Nome Sobrenome - CARGO]"
aprovada_por: "Fundador, em AAAA-MM-DD"
executor: "[agendador: Claude, Antigravity, cron]"
horarios: "[dias e horários]"
teto: "[o máximo por execução e por dia, se a rotina manda algo para fora]"
para_quando: "[o que faz a rotina parar sozinha, ex.: aviso de limite da plataforma]"
revisar_em: AAAA-MM-DD
orca_agenda: ""       # opcional: cron para rodar no Orca, ex.: "0 8 * * 1-5" (ver .lmdf/integracoes/orca.py)
orca_agente: ""       # opcional: slug de quem roda a rotina (padrão: ceo)
orca_precheck: ""     # opcional: comando que precisa sair com 0 para a rotina rodar
orca_sessao: ""       # opcional: "continua" = roda sempre na mesma conversa (o modelo é o da sessão)
---

# Rotina · [Nome]

## Objetivo
[Uma frase: o que esta rotina garante.]

## Passo a passo
1. [passo, com o comando quando houver]

## O que entrega
[O registro que fica: CRM, diário, pedido, relatório.]

## Nunca
- [o que esta rotina não faz, mesmo que pareça ajudar]
