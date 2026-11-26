---
name: aprender
description: Pesquisa o que um agente do LM Digital Framework não sabe (como uma ferramenta funciona, uma regra fiscal ou legal, um dado de mercado, um procedimento) e registra o que aprendeu numa nota com fonte, data e confiança, para o time nunca mais precisar perguntar. Use sempre que faltar informação para uma tarefa, quando alguém disser não sei, como funciona, pesquisa, estuda ou descobre, quando um especialista novo precisar estudar uma ferramenta, e antes de afirmar qualquer fato que não esteja em empresa/ ou em conhecimento/, mesmo que ninguém tenha pedido pesquisa.
metadata:
  dono: CHRO
  area: Diretoria
  versao: "1.1"
  verificado_em: "2026-11-26"
  ferramentas: arquivos do repositório; busca na web e leitura de páginas públicas; navegador logado só com ferramenta liberada na carteira e só para leitura
---

# Aprender

Um time de IA erra de duas formas: inventa o que não sabe ou pergunta a mesma coisa toda semana.
Esta skill resolve as duas. Quando falta informação, o agente pesquisa, e o que ele aprende fica escrito
com fonte, para que o próximo agente encontre pronto (Artigos 4, 5 e 6 da Constituição).

## Passo a passo

1. **Escreva a pergunta exata.** "Como funciona nota fiscal" é largo demais para ter resposta.
   "Como emitir nota de serviço na plataforma X para um cliente de outra cidade" tem resposta.
   Uma pergunta precisa diz quando parar de pesquisar.

2. **Procure primeiro em casa,** nesta ordem: `conhecimento/indice.md`, o conhecimento do nicho instalado
   (`.lmdf/nichos/*/conhecimento/`), `memoria/decisoes.md`, a memória dos agentes
   envolvidos e as skills da área. Se a resposta já está lá e não passou da data `revisar_em`, use e pare aqui.
   Pesquisar de novo o que já se sabe gasta tempo e pode trazer uma versão pior.

3. **Pesquise fora,** começando pela fonte mais confiável. A hierarquia de fontes e a forma de calibrar
   a confiança estão em `references/fontes-e-confianca.md`. Leia esse arquivo na primeira pesquisa da sessão.

4. **Registre** em `conhecimento/notas/<assunto>.md`, usando `assets/nota.md` como modelo. Depois rode:
   ```bash
   python3 .lmdf/skills/aprender/scripts/indexar.py
   ```
   O script refaz `conhecimento/indice.md` a partir do cabeçalho de todas as notas. Usar o script, em vez de
   editar o índice à mão, evita índice desatualizado ou com linha duplicada.

5. **Se o assunto vai se repetir,** proponha à CEO um especialista (skill `contratar-especialista`).
   Uma nota responde a uma pergunta; um especialista executa um trabalho recorrente.

## Como responder

A resposta começa com a assinatura de quem pesquisou, no formato `Nome Sobrenome - CARGO:` (Artigo 11),
como está na ficha do agente. Sem ficha na pasta, use a assinatura de quem está conversando com o
Fundador e, na dúvida, a da CEO (`Roberta Nogueira - CEO:`). Nunca assine só com o cargo. Depois: a resposta curta, o nível de confiança e onde a nota foi gravada.

## Limite de pesquisa: 3 rodadas

Uma rodada é uma busca seguida da leitura dos resultados. Se depois da terceira a resposta não apareceu,
pare e entregue este relatório, em vez de preencher o buraco com um palpite:

```
[Nome Sobrenome - CARGO]: Não encontrei a resposta.
- Pergunta: [a pergunta exata]
- Procurei em: [fontes e buscas feitas]
- Encontrei: [o que apareceu, mesmo que parcial]
- Falta: [o que resolveria, por exemplo: acesso à conta, um documento, perguntar ao Fundador]
```

Três rodadas são o ponto em que mais pesquisa raramente muda o resultado e começa a custar caro.
Dizer "não sei, e foi isto que procurei" é uma entrega válida.

## Exemplo

**Pedido:** "A Priscila precisa saber até quando dá para cancelar uma nota de serviço na plataforma X."

1. Pergunta exata: "Qual é o prazo para cancelar uma NFS-e emitida na plataforma X?"
2. Em casa: nenhuma nota sobre a plataforma X no índice.
3. Fora: manual oficial da plataforma (fonte 1) e a página de ajuda da prefeitura (fonte 1).
   Quando as duas concordam, a confiança é alta.
4. Nota gravada em `conhecimento/notas/cancelamento-nfse-plataforma-x.md`, com `revisar_em` em 6 meses,
   porque regra fiscal muda. Índice refeito pelo script.
5. Como emitir e cancelar notas vai se repetir, a Priscila sugere à CEO um especialista em emissão de notas.

## Checklist antes de entregar

- Toda afirmação da nota aponta para uma fonte com data de acesso.
- A confiança está marcada. Se for baixa, a nota diz o que falta para subir.
- `revisar_em` combina com a velocidade com que o assunto muda (ver a referência).
- O índice foi refeito pelo script.

## Regras aprendidas

Ficam em `aprendizado/aprender.md`, na pasta da empresa, e não aqui: assim uma atualização do framework
nunca apaga o que o time aprendeu. Leia esse arquivo antes de começar, se ele existir. Para gravar uma regra nova:
`python3 .lmdf/skills/registrar-memoria/scripts/registrar.py regra-de-skill --skill aprender --texto ... --regra ...`
