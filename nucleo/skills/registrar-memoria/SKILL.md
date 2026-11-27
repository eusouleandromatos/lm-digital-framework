---
name: registrar-memoria
description: Grava no mesmo turno, no arquivo certo, toda decisão do Fundador, correção, preferência, lição aprendida e o estado do trabalho, para o time do LM Digital Framework nunca esquecer nada entre sessões. Use sempre que o Fundador decidir, aprovar, corrigir, reclamar ou disser prefiro, a partir de agora, não faça mais, lembra disso, e também ao fim de cada etapa de trabalho, mesmo que ninguém peça para registrar.
metadata:
  dono: CHRO
  area: Diretoria
  versao: "1.2"
  verificado_em: "2026-11-27"
  ferramentas: arquivos do repositório
---

# Registrar memória

A IA não guarda nada de uma conversa para a outra. O time só lembra do que está escrito (Artigo 5).
Por isso o registro acontece **no mesmo turno** em que a coisa acontece. "Registro depois" costuma
virar "nunca registrei", porque a sessão acaba ou o contexto se perde.

## Onde cada coisa vai

| Aconteceu | Arquivo | Comando |
|---|---|---|
| O Fundador decidiu ou aprovou algo | `memoria/decisoes.md` | `decisao` (com `--substitui` se ela troca uma decisão antiga) |
| O Fundador corrigiu um agente | `agentes/<agente>/memoria.md` · Correções | `correcao` |
| O agente aprendeu algo sozinho (erro, atalho) | `agentes/<agente>/memoria.md` · Lições | `licao` |
| O Fundador mostrou uma preferência | `agentes/<agente>/memoria.md` · Preferências | `preferencia` |
| A correção vale para uma especialidade inteira | `skills/<skill>/SKILL.md` · Regras aprendidas | `regra-de-skill` |
| Uma regra antiga mudou | O arquivo onde ela está | `substituir` |
| O que foi feito hoje | `memoria/diario/AAAA-MM-DD.md` | `diario` |
| Um trabalho que ficou pendente | `memoria/pedidos.md` | `python3 .lmdf/lmdf.py pedidos novo` ou `mudar` |
| Um fato novo sobre a empresa | A camada certa de `empresa/` | Edite a camada e atualize `atualizado_em` |
| Uma pesquisa | `conhecimento/notas/` | Skill `aprender` |
| Onde estamos agora | `memoria/estado.md` | Reescreva inteiro com `assets/estado.md` |

Use o script para tudo o que tem comando. Ele põe a data de hoje no formato certo e escreve na seção
certa, o que evita memória com data errada ou perdida no meio do arquivo:

```bash
python3 .lmdf/skills/registrar-memoria/scripts/registrar.py decisao --texto "Ficar como Fundador e Presidente" --por Fundador --porque "Falar com uma pessoa só"
python3 .lmdf/skills/registrar-memoria/scripts/registrar.py decisao --texto "Prospecção a cada 30 min, 2 perfis" --por Fundador --porque "Ritmo de funcionário" --substitui "a cada 4 horas"
python3 .lmdf/skills/registrar-memoria/scripts/registrar.py correcao --agente ceo --texto "Mandou 9 perguntas de uma vez" --regra "No máximo 4 perguntas por vez"
python3 .lmdf/skills/registrar-memoria/scripts/registrar.py preferencia --agente ceo --texto "Resumo da manhã em tópicos" --onde "Ritual diário"
python3 .lmdf/skills/registrar-memoria/scripts/registrar.py licao --agente chro --texto "Skill sem caso de teste quebrou no uso" --regra "Testar antes de catalogar"
python3 .lmdf/skills/registrar-memoria/scripts/registrar.py regra-de-skill --skill aprender --texto "Fórum desatualizado" --regra "Fonte 3 nunca sustenta regra sozinha"
python3 .lmdf/skills/registrar-memoria/scripts/registrar.py substituir --arquivo agentes/ceo/memoria.md --antigo "No máximo 4 perguntas" --novo "No máximo 3 perguntas por vez"
python3 .lmdf/skills/registrar-memoria/scripts/registrar.py diario --feito "Entrevista, blocos 1 e 2" --pendente "Blocos 3 a 5"
```

## Decisão nova que muda uma antiga

Duas decisões ativas sobre o mesmo assunto confundem o time: cada agente segue uma. Antes de gravar uma decisão,
procure em `memoria/decisoes.md` uma anterior sobre o mesmo assunto (horário, volume, preço, quem aprova, onde roda).
Se achar, grave com `--substitui "trecho da antiga"`: a antiga fica riscada e aponta para a nova. O script também lista
as decisões parecidas que encontrar; confira cada uma antes de seguir. A mesma regra vale para o que a decisão antiga
deixou escrito em rotinas, matriz e fichas: troque lá também, com `substituir`.

## Como confirmar ao Fundador

Em 1 ou 2 linhas, começando pela assinatura de quem registrou (`Nome Sobrenome - CARGO:`, Artigo 11;
sem ficha na pasta, a da CEO, `Roberta Nogueira - CEO:`):
o que ficou registrado e em que arquivo. O Fundador precisa ver que a memória foi gravada, e não só ouvir "anotado".

## Como escrever uma boa regra

A memória é lida por outro agente, semanas depois, sem o contexto da conversa. "Não fazer aquilo de novo"
não serve para nada. Escreva a regra para quem não estava lá. Exemplos e o teste das três perguntas estão em
`references/como-escrever-uma-regra.md`. Leia antes de registrar a primeira correção da sessão.

## Nunca apagar

Quando uma regra muda, a antiga continua no arquivo, riscada e apontando para a nova (comando `substituir`).
O histórico mostra por que o time mudou de ideia e evita voltar a um erro já corrigido.
Apagar memória só acontece quando o Fundador pede (Artigo 1, item 3).

## Fim de etapa

Ao terminar uma etapa de trabalho:
1. Rode `diario` com o que foi feito e decidido. Trabalho pendente vira pedido (`lmdf.py pedidos`), não linha
   solta no diário: o diário é o registro do dia e não é revisado depois.
2. Cada lição do dia vira regra na memória de quem aprendeu (`licao`) ou da skill (`regra-de-skill`). Uma lição que
   fica só no diário não chega ao próximo agente.
3. Reescreva `memoria/estado.md` inteiro a partir de `assets/estado.md`. Ele é a primeira coisa que a CEO lê
   na próxima sessão, então precisa estar sempre completo, e não remendado.
4. Salve no git: `python3 .lmdf/lmdf.py salvar -m "o que foi feito"`.

## Checklist

- O registro foi feito no mesmo turno do acontecimento.
- A regra se entende sem o contexto da conversa.
- `memoria/estado.md` reflete o que acabou de acontecer.
- Nenhuma decisão ativa contradiz outra; o pendente está em `memoria/pedidos.md`.

## Regras aprendidas

Ficam em `aprendizado/registrar-memoria.md`, na pasta da empresa, e não aqui: assim uma atualização do framework
nunca apaga o que o time aprendeu. Leia esse arquivo antes de começar, se ele existir. Para gravar uma regra nova:
`python3 .lmdf/skills/registrar-memoria/scripts/registrar.py regra-de-skill --skill registrar-memoria --texto ... --regra ...`
