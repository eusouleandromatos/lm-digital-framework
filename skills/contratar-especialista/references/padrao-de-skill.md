# Padrão de skill do LM Digital Framework

> Baseado no padrão público de skills da Anthropic (skill `skill-creator`, licença Apache 2.0), resumido
> com palavras próprias e acrescido das regras do framework. Revisado em 2026-11-26.

## Índice
1. Anatomia
2. Cabeçalho (frontmatter)
3. Como escrever a descrição
4. Como escrever o corpo
5. Carregamento em camadas
6. Casos de teste
7. Ciclo de melhoria
8. Erros comuns

---

## 1. Anatomia

```
nome-da-skill/
├── SKILL.md         obrigatório: cabeçalho + instruções
├── references/      documentação consultada quando necessário (perguntas, regras, tabelas longas)
├── assets/          arquivos usados na entrega (modelos, templates)
├── scripts/         código para tarefas repetitivas ou que não podem variar
└── evals/           casos de teste (não vão junto se a skill for empacotada)
```

Só a `SKILL.md` é obrigatória. As outras pastas existem quando têm conteúdo. Uma skill tem **exatamente um**
`SKILL.md`. Arquivos de apoio têm outros nomes.

## 2. Cabeçalho (frontmatter)

```yaml
---
name: nome-da-skill
description: O que faz e quando usar (ver a seção 3).
metadata:
  dono: Social media sênior
  area: Marketing
  versao: "0.1"
  verificado_em: "2026-11-26"
  ferramentas: o que usa da carteira do time
---
```

| Campo | Regra |
|---|---|
| `name` | Minúsculas, números e hífen; não começa nem termina com hífen, sem hífen duplo; até 64 caracteres; igual ao nome da pasta |
| `description` | Obrigatória; até 1.024 caracteres; sem os sinais de menor e maior |
| `metadata` | No framework, obrigatório com `dono`, `area`, `versao` e `verificado_em` |
| Outros campos aceitos | `license`, `allowed-tools`, `compatibility`. **Nenhum outro campo** é aceito no cabeçalho |

## 3. Como escrever a descrição

A descrição é a única parte que o agente vê antes de decidir usar a skill. Se ela for tímida, a skill não é
usada quando deveria. A tendência dos modelos é usar skills de menos, então a descrição deve "puxar".

- Diga **o que a skill faz** e **em que situações usar**, incluindo frases que o Fundador diria.
- Inclua os casos em que o pedido não cita o nome da especialidade, mas precisa dela.
- Toda informação sobre "quando usar" vai na descrição, e não no corpo.

| Tímida | Que puxa |
|---|---|
| "Cria carrosséis para Instagram." | "Escreve e estrutura carrosséis para Instagram, tela a tela, com gancho na capa e chamada para ação no fim. Use sempre que o pedido envolver carrossel, post em sequência, conteúdo para salvar ou explicar um assunto em várias telas, mesmo que a palavra carrossel não apareça." |

## 4. Como escrever o corpo

- **Use o imperativo:** "Escreva a pergunta exata", e não "o agente deve escrever".
- **Explique o porquê.** Um modelo que entende o motivo acerta os casos que a regra não previu.
  Se você se pegar escrevendo SEMPRE ou NUNCA em maiúsculas, troque pela razão.
  Exceção: as travas da Constituição continuam absolutas.
- **Mostre o formato da entrega** com um modelo exato, quando ele importa.
- **Dê um exemplo** de ponta a ponta (pedido → o que a skill faz → entrega).
- **Generalize.** A skill vai ser usada milhares de vezes em pedidos diferentes. Não escreva para o caso de teste.
- **Corte o que não ajuda.** Cada linha custa leitura em todo uso.

## 5. Carregamento em camadas

| Camada | O que é | Quando entra |
|---|---|---|
| 1 | Nome e descrição | Sempre (por volta de 100 palavras) |
| 2 | Corpo da `SKILL.md` | Quando a skill é usada (ideal: menos de 500 linhas) |
| 3 | `references/`, `assets/` e `scripts/` | Só quando o corpo manda ler ou rodar |

- O corpo diz **quando** ler cada referência ("leia antes do passo 4").
- Referência com mais de 300 linhas tem um índice no topo.
- Skill com variações (por exemplo, Instagram, TikTok e YouTube) tem uma referência por variação, e o corpo
  diz qual ler.
- Script roda sem precisar ser lido. Use script quando a tarefa precisa sair igual todas as vezes (datas,
  índices, contas, validações). No framework, scripts usam só a biblioteca padrão do Python.

## 6. Casos de teste

Cada caso é uma pasta em `evals/`, com nome em minúsculas e hífen que diz o que é testado.

```
evals/
└── nome-do-caso/
    ├── prompt.md       bloco de configuração + o pedido como o Fundador escreveria
    ├── case.yaml       versão, nome e como é um bom resultado
    ├── graders/        uma afirmação verificável por arquivo
    └── files/          arquivos de entrada, só se o teste precisar
```

**prompt.md** (o bloco de cima é copiado igual; nenhuma chave nova é aceita nele):
```markdown
---
tags: [lm-digital-framework]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

O pedido exatamente como o Fundador digitaria.
```

**case.yaml** (a versão vai entre aspas):
```yaml
schema_version: "1.1"
name: nome-do-caso
expected_outcome: |
  Como é um bom resultado, em linguagem simples.
```

**graders/01-poucas-palavras.md** (o bloco de cima é sempre este):
```markdown
---
type: llm
focus: trace
weight: 1
---

Uma afirmação verificável sobre o resultado.
```

- Escreva **de 2 a 3 casos realistas**, do jeito que o Fundador pediria, com detalhes concretos.
- Inclua pelo menos **um caso de fronteira**: falta de informação, pedido ambíguo ou algo que a skill deve recusar.
- Cada afirmação fala do resultado ("a nota tem uma fonte de nível 1"), e não de onde ele foi salvo.
- Caso sem afirmação ainda tem um arquivo provisório: `O resultado corresponde a esta descrição: ...`.
- Arquivos de entrada ficam em `files/`. O pedido termina com `Input files: nome.ext`, e o caso ganha um
  `place-files.sh` e a linha `context: scaffold_script: place-files.sh` no `case.yaml`.

## 7. Ciclo de melhoria

1. Rode cada caso **com e sem a skill** (ou com a versão anterior, quando for melhoria).
2. Compare as saídas e confira as afirmações.
3. Mostre ao Fundador e anote o que ele disser.
4. Melhore a skill **generalizando** a partir do que falhou. Não remende para o caso específico.
5. Repita até o Fundador aprovar ou até as mudanças pararem de melhorar o resultado.
6. Opcional: depois de pronta, otimize a descrição com 20 pedidos de teste (10 que devem disparar a skill
   e 10 parecidos que não devem). O `skill-creator` da Anthropic automatiza essa parte.

## 8. Erros comuns

| Erro | Consequência | Correção |
|---|---|---|
| Descrição genérica | A skill não é usada | Frases do Fundador e situações concretas na descrição |
| "Quando usar" no corpo | O agente só vê depois de já ter decidido | Mover para a descrição |
| Tudo no corpo | Leitura cara em todo uso | Mover tabelas e listas longas para `references/` |
| Regra sem porquê | Seguida errado nos casos de fronteira | Explicar o motivo |
| Dados da empresa dentro da skill | Não pode ser vendida; fica desatualizada | Apontar para `empresa/` ou `conhecimento/` |
| Duas skills para o mesmo pedido | Disputam o disparo e ambas pioram | Ampliar a existente |
