---
name: contratar-especialista
description: Cria uma especialidade nova (skill) para o time do LM Digital Framework, sempre no padrão oficial de skills da Anthropic, em 6 passos, da necessidade ao catálogo, com estudo, casos de teste, validação e primeiro uso assistido. Use sempre que a CEO propuser um especialista, quando o Fundador pedir alguém que saiba fazer algo novo, quando um trabalho se repetir sem ter skill, quando uma ferramenta nova chegar sem ninguém que a domine, e também para melhorar ou reescrever uma skill existente, mesmo que ninguém diga a palavra skill.
metadata:
  dono: CHRO
  area: Diretoria
  versao: "1.1"
  verificado_em: "2026-11-26"
  ferramentas: arquivos do repositório; busca na web e leitura de páginas públicas; subagentes para os casos de teste
---

# Contratar especialista

Cada especialista é um ativo da empresa: é usado por vários times e, um dia, pode ser vendido.
Por isso todos nascem no mesmo padrão, o padrão oficial de skills da Anthropic. Uma skill fora do padrão
dispara na hora errada, carrega texto demais ou quebra quando muda de mãos.

Quem conduz esta skill é a CHRO. Toda resposta começa com `Luciana Prates - CHRO:` (ou a assinatura de
`agentes/chro/ficha.md`, se o nome mudou), como manda o Artigo 11.

O padrão está resumido em `references/padrao-de-skill.md`. **Leia esse arquivo inteiro antes do passo 4.**
Se a skill `skill-creator` da Anthropic estiver instalada, use-a nos passos 4 e 5: ela roda os testes e abre
uma tela de revisão. Se não estiver, siga a referência, que cobre o mesmo processo.

## Os 6 passos

### 1 · Necessidade
Escreva qual trabalho real o especialista fará, com que frequência e quem vai usar.
Antes, procure em `organizacao/catalogo-de-skills.md` uma skill que possa ser ampliada: duas skills
parecidas disputam o mesmo pedido e as duas pioram. **Sem uso real, não há contratação.** Se o pedido for
"só por garantia", explique isso à CEO e não siga adiante.

### 2 · Proposta da CEO
Apresente ao Fundador, pela CEO, em uma tabela: nome da skill, área, sênior dono, o que faz, ferramentas
necessárias e primeira tarefa real.

### 3 · Aprovação
O diretor da área e a CHRO aprovam. Se a skill pede ferramenta que o time não tem ou toca em dinheiro,
a decisão sobe ao Fundador (matriz de decisão). **Pare aqui até a aprovação.** Registre-a com a skill
`registrar-memoria`.

### 4 · Estudo e escrita
1. Estude com a skill `aprender`: documentação oficial, pesquisa e, se a ferramenta estiver liberada, a própria
   ferramenta (só leitura). Cada fonte vai para o fim da skill.
2. Skills novas são da empresa: ficam em `skills/<nome>`, fora do núcleo. Copie o modelo: `cp -r .lmdf/skills/contratar-especialista/assets/modelo skills/<nome>` e renomeie
   `SKILL.md.modelo` para `SKILL.md`.
3. Escreva a skill seguindo `references/padrao-de-skill.md`: descrição que "puxa" o uso, corpo curto que explica
   o porquê de cada passo, o que é longo em `references/`, modelos em `assets/` e tarefas que não podem
   variar em `scripts/`. Escreva com palavras próprias, sem copiar material de terceiros.
4. Crie de 2 a 3 casos de teste em `evals/`, no formato da referência.
5. Valide:
   ```bash
   python3 .lmdf/skills/contratar-especialista/scripts/validar_skill.py skills/<nome>
   ```
   Corrija tudo o que o validador apontar antes de seguir.

### 5 · Teste e primeiro uso assistido
1. Rode cada caso de teste duas vezes, com e sem a skill (subagentes), e compare. Se a versão com a skill não
   for claramente melhor, a skill ainda não está pronta: volte ao passo 4.
2. Mostre os resultados ao Fundador.
3. A primeira tarefa real é feita com ele acompanhando, ou num ambiente de teste. O que der errado vira
   "Regras aprendidas" (skill `registrar-memoria`, comando `regra-de-skill`).

### 6 · Catálogo
1. Mude `versao` para `"1.0"` e atualize `verificado_em`.
2. Acrescente a linha em `organizacao/catalogo-de-skills.md` e, se houver ferramenta própria,
   em `organizacao/carteira-de-ferramentas.md`.
3. Atualize a ficha do sênior dono: a skill entra em "Ferramentas e skills".
4. Ligue a skill nova para o Claude Code e o Codex enxergarem: `python3 .lmdf/lmdf.py sincronizar`.

## Melhorar uma skill existente
Siga os passos 4 a 6. Antes de editar, guarde uma cópia da versão atual para servir de comparação no teste
(`cp -r skills/<nome> skills/<nome>-workspace/versao-anterior`) e suba a versão: `0.2` → `0.3`, `1.0` → `1.1`.

## Para a skill poder ser vendida no futuro
- Texto 100% próprio, sem cópia de outro framework, curso ou material de terceiros.
- Nenhum dado da empresa ou de cliente dentro da skill: esses dados ficam em `empresa/` e `conhecimento/`,
  e a skill aponta para lá.
- Casos de teste passando e pelo menos um uso real.

## Checklist
- A necessidade real está escrita (passo 1) e a aprovação está registrada (passo 3).
- O validador passou sem erro.
- Existem pelo menos 2 casos de teste, e a versão com a skill venceu a versão sem ela.
- A skill está no catálogo e na ficha do dono.

## Regras aprendidas

Ficam em `aprendizado/contratar-especialista.md`, na pasta da empresa, e não aqui: assim uma atualização do framework
nunca apaga o que o time aprendeu. Leia esse arquivo antes de começar, se ele existir. Para gravar uma regra nova:
`python3 .lmdf/skills/registrar-memoria/scripts/registrar.py regra-de-skill --skill contratar-especialista --texto ... --regra ...`
