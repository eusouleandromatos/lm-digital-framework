---
name: criar-pacote
description: Cria ou atualiza um pacote de nicho do LM Digital Framework (uma profissão ou ramo, como gestão condominial ou advocacia trabalhista), com sinais, cargo da operação, perguntas extras, regras da profissão com fonte, especialistas no padrão Anthropic e histórico de versão. Use no repositório-fonte do framework sempre que o mantenedor quiser um nicho novo, atualizar um nicho, revisar informação vencida ou subir um nicho de rascunho para beta ou estável, mesmo que ele diga só "quero o pacote de dentista".
metadata:
  dono: Mantenedor do framework (LM Digital Makers)
  area: Produto
  versao: "1.0"
  verificado_em: "2026-11-26"
  ferramentas: arquivos do repositório; busca na web e leitura de páginas públicas; validador e verificar-pacotes do lmdf.py
---

# Criar pacote de nicho

Um pacote de nicho é o que faz um contador, um síndico ou um advogado sentir, já na primeira semana, que o time entende
o ramo dele. Ele não carrega dados de nenhum cliente: carrega o conhecimento do ramo, com fonte e prazo de revisão,
para que as instalações recebam informação atualizada a cada `lmdf.py atualizar`.

## Criar um nicho novo

1. **Nome e slug.** O slug fica em minúsculas, com hífen, e diz o ramo: `gestao-condominial`, `clinica-odontologica`.
   Confira em `nichos/INDICE.md` se já não existe um nicho parecido. Dois nichos para o mesmo ramo confundem a entrevista.
2. **Copie o modelo:** `cp -r nichos/_modelo nichos/<slug>` e preencha `NICHO.md`:
   - **Sinais:** as palavras que o dono usaria para descrever o próprio negócio. É com elas que a entrevista reconhece o nicho.
   - **Operação principal e cargo:** o trabalho que o negócio entrega e o cargo que o comanda, com o que decide e o que sobe.
   - **Perguntas extras:** de 3 a 6, cada uma com o motivo e a camada de `empresa/` onde a resposta é gravada.
   - **Especialistas:** a lista prevista, cada um com o status `prevista`.
   - **O que não cobre:** os limites, principalmente em profissão regulada.
3. **Regras da profissão com fonte.** Pesquise na fonte oficial (conselho de classe, lei, órgão regulador) seguindo a skill
   `aprender` (`nucleo/skills/aprender/`). Cada regra vira uma nota em `nichos/<slug>/conhecimento/`, no formato de
   `nucleo/skills/aprender/assets/nota.md`, com `revisar_em`. Regra sem fonte fica escrita como "a pesquisar com fonte".
   Nunca invente regra de profissão: um erro aqui vira um erro em todas as instalações daquele ramo.
4. **Especialistas.** Cada especialista que sai de `prevista` para `pronta` é escrito em `nichos/<slug>/skills/<nome>/`
   seguindo `nucleo/skills/contratar-especialista/references/padrao-de-skill.md`, com 2 ou 3 casos de teste.
   Comece pela dor que mais aparece no ramo; o pacote pode ir para beta com um especialista só.
5. **Histórico.** Acrescente a versão em `CHANGELOG.md`, com o que mudou e por quê.
6. **Verifique:** `python3 lmdf.py verificar-pacotes`. Ele valida o pacote, roda o validador nas skills do nicho, lista as
   notas vencidas e refaz `nichos/INDICE.md`. Só publique com zero problemas.
7. **Teste numa instalação:** instale numa pasta temporária, rode `nichos --adicionar <slug>` e confira que o cargo
   aparece no catálogo e que as skills foram ligadas.

## Atualizar um nicho existente

- Suba a `versao` (0.1 → 0.2; 1.0 → 1.1) e o `atualizado_em`, e registre no `CHANGELOG.md`.
- Informação vencida (listada pelo `verificar-pacotes`): pesquise de novo, atualize a nota e o `revisar_em`.
- Nunca remova uma skill de um nicho estável sem avisar no `CHANGELOG.md`: as instalações que a usam vão perdê-la
  na próxima atualização.

## Status

| Status | Quando |
|---|---|
| `rascunho` | Sinais, cargo e perguntas prontos; regras ou especialistas ainda faltando |
| `beta` | Regras com fonte e pelo menos 1 especialista pronto e testado |
| `estavel` | Usado numa instalação real e aprovado pelo mantenedor |

## Checklist
- O `verificar-pacotes` terminou com zero problemas.
- Toda regra da profissão tem nota com fonte ou está marcada como "a pesquisar com fonte".
- Nenhum dado de cliente dentro do pacote.
- O `CHANGELOG.md` diz o que mudou nesta versão.

## Regras aprendidas
<!-- AAAA-MM-DD · o que aconteceu · a regra que fica -->
