# Rotinas agendadas

> Rotina é um trabalho que roda sozinho, num horário fixo, disparado por um agendador (Claude, Antigravity, cron).
> Cada rotina é um arquivo desta pasta, no formato de `_modelo.md`. O agendador só aponta para o arquivo: para
> melhorar a rotina, edite o arquivo, e a próxima execução já usa a versão nova.
> Criar, mudar horário ou desligar uma rotina é decisão do Fundador.

## Agenda

| Quando | Rotina | Quem | Arquivo |
|---|---|---|---|

Nenhuma ainda.

## Regras que valem para todas

1. Antes de começar: ler `.lmdf/CONSTITUICAO.md`, `organizacao/emendas.md`, `memoria/estado.md` e `memoria/pedidos.md`,
   e ativar o agente pelo Artigo 9.
2. Cada rotina é de um cargo e roda no subagente dele (Artigo 13).
3. Nada sai para fora sem o "aprovado" do Fundador, a não ser pelo atalho aprovado em `organizacao/matriz-de-decisao.md`,
   dentro do teto e da regra de parada dele.
4. Nunca dinheiro, exclusão ou senha (Artigo 1).
5. Travou (login, aviso da plataforma, ferramenta fora do ar): parar, registrar o motivo e não insistir.
6. Terminou: registrar o que fez (skill `registrar-memoria`) e atualizar os pedidos que andaram.
7. Ponto: começar com `python3 .lmdf/escritorio/ponto.py entrar <agente> "..."` e terminar com `sair` (o escritório virtual mostra quem está trabalhando). Prospecção e follow-up passam pelo `.lmdf/escritorio/crm.py`.
