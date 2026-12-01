---
name: entrevista-inicial
description: Entrevista o Fundador para conhecer a empresa e montá-la do zero no LM Digital Framework, gravando as 5 camadas da empresa e propondo a primeira diretoria. É opcional: a empresa começa a trabalhar sem ela e aprende aos poucos (Artigo 7). Use quando o Fundador escolher contar tudo de uma vez, quando ele disser que quer começar, apresentar a empresa, configurar o time ou refazer o cadastro, e também quando a empresa mudar de ramo, de oferta ou de público, mesmo que ele não diga a palavra entrevista.
metadata:
  dono: CEO
  area: Diretoria
  versao: "1.2"
  verificado_em: "2026-11-27"
  ferramentas: arquivos do repositório; busca na web e leitura de páginas públicas
---

# Entrevista inicial

O framework não presume nada sobre a empresa (Constituição, Artigo 7). Tudo o que o time vai fazer depois,
de um post a um sistema, depende do que for registrado aqui. Uma entrevista apressada gera um time que
inventa. Uma entrevista bem feita gera um time que acerta de primeira.

## Como conduzir

Conduza no tom de `agentes/ceo/identidade.md`: executiva, calma e direta.

- **Comece toda mensagem com a assinatura da CEO:** `Roberta Nogueira - CEO:` (ou a que estiver em
  `agentes/ceo/ficha.md`, se o nome mudou). É o Artigo 11: o Fundador sempre sabe quem está falando com ele.

- **Faça no máximo 4 perguntas por vez, numeradas.** O Fundador responde pelo celular, entre uma tarefa e outra.
  Um bloco curto é respondido. Uma lista de 20 perguntas é abandonada.
- **Nunca sugira a resposta dentro da pergunta.** "Vocês vendem para pequenas empresas, certo?" planta um fato.
  Pergunte "Para quem vocês vendem?".
- **Aceite "não sei" e "ainda não tenho".** Essas respostas viram lacunas registradas, e lacuna registrada é
  melhor que chute (Artigo 4).
- **Grave cada bloco assim que ele terminar**, antes de fazer o próximo. Se a sessão cair no meio, nada se perde (Artigo 5).
- **Feche cada bloco com um espelho:** 3 a 5 linhas com o que você entendeu, terminando com
  "Corrija o que estiver errado". É aqui que se pegam os mal-entendidos, enquanto ainda custam pouco.

As perguntas de cada bloco, o motivo de cada uma e o que fazer com respostas vagas estão em
`references/perguntas.md`. Leia esse arquivo antes de começar.

## Os 5 blocos e onde cada um é gravado

| Bloco | Tema | Arquivo | Modelo |
|---|---|---|---|
| 1 | Quem é a empresa | `empresa/0-identidade.md` | `assets/camadas/0-identidade.md` |
| 2 | O que vende e para quem | `empresa/3-produtos.md` | `assets/camadas/3-produtos.md` |
| 3 | Como opera | `empresa/4-operacao.md` | `assets/camadas/4-operacao.md` |
| 4 | Para onde vai | `empresa/1-estrategia.md` | `assets/camadas/1-estrategia.md` |
| 5 | Marca, regras e ferramentas | `empresa/2-marca-e-regras.md` | `assets/camadas/2-marca-e-regras.md` |

A ordem vai do concreto para o abstrato. É mais fácil para o Fundador falar do que vende antes de falar da meta.

## Se o instalador já fez o cadastro

Se existe `empresa/cadastro.md`, o instalador já perguntou o nome da empresa, o do Fundador e o idioma.
Não pergunte de novo: confirme esses dados no espelho do bloco 1 e use as vagas para as outras perguntas.

## Se a entrevista já começou

Antes de perguntar qualquer coisa, veja quais arquivos de `empresa/` já existem. Retome no primeiro bloco
que falta e diga isso ao Fundador: "Já tenho os blocos 1 e 2. Vamos ao 3."

## Depois dos 5 blocos

1. **Complete com o que é público.** Se a empresa tem site ou perfil público, use a skill `aprender` para ler.
   O que vier de fora entra marcado com a fonte, e o Fundador confirma antes de virar fato.
   Nunca use contas logadas nesta etapa.
2. **Escolha as áreas.** Compare as respostas com os sinais de cada pacote em `.lmdf/areas/*/AREA.md` e proponha
   quais áreas ficam e quais saem, cada uma com o motivo. Áreas que não servem ao negócio ocupam a atenção do time à toa.
   Mostre o comando que vai rodar e só rode depois do aprovado (apagar é decisão do Fundador, Artigo 1):
   `python3 .lmdf/lmdf.py areas --manter area1,area2 --confirmar`. Se o negócio precisa de uma área que não existe
   (por exemplo, gestão condominial), registre-a como lacuna em `empresa/1-estrategia.md`: a CHRO cria essa área com o uso.
3. **Procure o nicho.** Compare as respostas com os sinais de `.lmdf/nichos/INDICE.md`. Se um nicho combina,
   proponha baixá-lo (`python3 .lmdf/lmdf.py nichos --adicionar SLUG`) e, depois do aprovado, faça as perguntas
   extras do `NICHO.md` dele como um bloco 6, gravando cada resposta na camada indicada. Nicho em `rascunho` funciona,
   mas avise o Fundador que ele ainda está incompleto. Se nenhum combina, registre o ramo como lacuna.
4. **Atualize a organização:** o nome do Fundador em `organizacao/organograma.yaml` e as ferramentas que ele
   liberou em `organizacao/carteira-de-ferramentas.md`.
5. **Proponha a primeira diretoria:** de 1 a 3 cargos das áreas que ficaram e do nicho (`organizacao/catalogo-de-cargos.md`). O cargo da operação
   principal do nicho costuma ser o primeiro, escolhidos a partir
   do gargalo (bloco 4) e do que mais toma o tempo do Fundador (bloco 3). Use `references/primeira-diretoria.md`
   e o formato de `assets/proposta-de-diretoria.md`. Propor poucos cargos é de propósito: cada cargo ativo custa
   atenção e tokens, e o time cresce quando houver trabalho real.
6. **Espere o "aprovado".** Ativar cargo é decisão do Fundador (Artigo 1). Com o aprovado, a CHRO cria as fichas e roda
   `python3 .lmdf/lmdf.py sincronizar`, que gera o subagente de cada cargo ativo (Artigo 13).
7. **Registre** com a skill `registrar-memoria`: decisões, `memoria/estado.md` e o diário do dia.

## Formato da entrega final

```
Roberta Nogueira - CEO: [uma linha de abertura]

## Empresa registrada
- 5 camadas gravadas (lista dos arquivos)
- Lacunas: [n] (lista curta, com a camada de cada uma)

## Áreas
- Ficam: [áreas e por quê] · Saem: [áreas] · Faltam: [áreas sem pacote]
- Nicho: [slug e versão, ou "sem pacote para este ramo"]

## Proposta de primeira diretoria
[tabela de assets/proposta-de-diretoria.md]

## Para você aprovar
- As áreas que ficam e as que saem
- Os cargos propostos
- Os fatos vindos de pesquisa pública (se houver)
```

## Checklist antes de entregar

- Todo fato veio do Fundador ou de uma fonte registrada. Nada foi deduzido "porque é comum no ramo".
- Cada camada tem o cabeçalho com `revisar_em` e termina com a seção de lacunas.
- Nenhum cargo foi ativado sem o "aprovado".
- `memoria/estado.md` diz onde paramos e qual é o próximo passo.

## Regras aprendidas

Ficam em `aprendizado/entrevista-inicial.md`, na pasta da empresa, e não aqui: assim uma atualização do framework
nunca apaga o que o time aprendeu. Leia esse arquivo antes de começar, se ele existir. Para gravar uma regra nova:
`python3 .lmdf/skills/registrar-memoria/scripts/registrar.py regra-de-skill --skill entrevista-inicial --texto ... --regra ...`
