---
name: metodo
description: Pesquisa um tema a fundo (vídeos do YouTube com filtro de alcance, artigos, livros e documentação oficial, com peso nas fontes de fora do Brasil), estuda cada fonte, cruza o que elas dizem e escreve o playbook da casa no esqueleto padrão, sem nome de autor e sem citação literal, com as especialidades que nascem dele e data de revisão. Use quando o Fundador disser "quero aprender a fazer X", "monta nossa metodologia de", "estuda como fazem", "cria o playbook de", quando um cargo for fazer algo que a empresa nunca fez, e também para estudar uma única fonte que o Fundador mandar (vídeo, PDF, link), mesmo que ele não diga a palavra método.
metadata:
  dono: CEO
  area: Diretoria
  versao: "1.0"
  verificado_em: "2026-12-01"
  ferramentas: busca na web e leitura de páginas públicas; yt-dlp (busca, metadados e legendas do YouTube); whisper local para vídeo sem legenda; subagentes para estudar fontes em paralelo
compatibility: Precisa de yt-dlp instalado (brew install yt-dlp) e, para vídeo sem legenda, do whisper local. Sem os dois, o passo de YouTube é pulado e avisado.
---

# Método

Um playbook da casa é o que faz a empresa saber fazer algo que ninguém nela sabia ontem: montar um canal, uma campanha
para um ramo, uma oferta. Ele nasce do estudo de muitas fontes e é escrito com as nossas palavras, no nosso esqueleto.
O que fica para fora dele é tão importante quanto o que entra: nome de autor, curso, marca e citação literal nunca
aparecem na camada pública (`references/regras-de-extracao.md`). O rastro de onde veio cada regra fica na camada privada,
que nunca entra em pacote nem no GitHub do framework.

## Dois modos

| Pedido | Modo | Resultado |
|---|---|---|
| "monta o método de X", "estuda como fazem X" | **Método** (passos 1 a 7) | `metodos/<tema>/PLAYBOOK.md` + especialidades propostas |
| "estuda este vídeo", um link ou arquivo | **Fonte única** (passos 3, 4 e 6) | O que a fonte ensina, triado para notas, regras de skill ou playbook existente |

## Passo a passo do modo Método

1. **Delimitar.** Escreva o tema em uma frase, o cargo dono (quem vai usar o playbook) e 3 a 5 perguntas que o playbook
   precisa responder. Confira em `metodos/` se já existe playbook parecido: atualizar vale mais que duplicar.
2. **Mapear as fontes.** Rode `scripts/buscar_fontes.py "<tema em inglês>" --pt "<tema em português>"`. Ele busca no
   YouTube com os filtros de `references/criterios-de-fonte.md` (inglês primeiro) e grava `metodos/<tema>/fontes.md`.
   Acrescente à mão as fontes que não são vídeo: documentação oficial, livros, artigos. **Mostre a lista ao Fundador e
   espere o ok antes de estudar**: é aqui que se gasta tempo e tokens. Ele corta e acrescenta o que quiser.
3. **Estudar cada fonte.** Uma fonte por subagente, em paralelo (este é um dos casos em que o subagente ganha o contexto
   próprio: uma hora de vídeo são milhares de tokens). Para vídeo, `scripts/transcrever.py <url>` baixa a legenda ou
   transcreve. O subagente devolve a ficha de `assets/ficha-de-fonte.md`: fatos, regras, procedimentos e exemplos, cada
   um com minuto ou página. A ficha vai para `conhecimento/fontes/<tema>/<id>.md` (camada privada).
4. **Consolidar.** Cruze as fichas. Regra que aparece em duas ou mais fontes independentes vira **regra**; em uma só vira
   **hipótese**; onde as fontes discordam, registre as duas versões como **decisão do Fundador**. Fonte brasileira que
   só repete a gringa não conta como segunda fonte. O que a própria operação já mediu tem peso máximo.
5. **Escrever o playbook** em `metodos/<tema>/PLAYBOOK.md`, a partir de `assets/PLAYBOOK.md`, seguindo
   `references/padrao-de-playbook.md`: gatilho observável, dono, diagnóstico, se/então, etapas com checklist de pausa
   curto, ferramentas, métricas, modos de falha, o que não fazer. Curto; o detalhe vai para `metodos/<tema>/referencias/`.
6. **Triar o que não é playbook.** Fato de mercado vira nota em `conhecimento/notas/` (skill `aprender`); regra de como
   fazer algo que uma skill já faz vai para as "Regras aprendidas" dela (`registrar-memoria`); fato sobre a empresa vai
   para a camada certa de `empresa/`.
7. **Propor as especialidades.** Liste as skills que o playbook pede, com a dor que cada uma resolve. Cada uma nasce pela
   skill `contratar-especialista`, com o Fundador aprovando a lista. Registre `revisar_em` (90 dias) no playbook e crie o
   pedido de revisão (`lmdf.py pedidos novo`).

## O que entregar ao Fundador

Começando pela assinatura de quem fala (Artigo 11), em até 12 linhas: o tema, quantas fontes entraram (e de onde),
quantas regras e quantas hipóteses, as contradições que precisam da decisão dele, as especialidades propostas e os
caminhos dos arquivos. O playbook inteiro ele lê no arquivo, não na conversa.

## Checklist

- A lista de fontes foi aprovada antes do estudo.
- Nenhum nome de autor, curso ou marca e nenhuma citação literal na camada pública.
- Toda regra do playbook tem duas fontes na ficha privada, ou está marcada como hipótese.
- O playbook segue o esqueleto e cabe em uma leitura; o detalhe está nas referências.
- `revisar_em` registrado e pedido de revisão criado.

## Regras aprendidas

Ficam em `aprendizado/metodo.md`, na pasta da empresa, e não aqui: assim uma atualização do framework nunca apaga o
que o time aprendeu. Leia esse arquivo antes de começar, se ele existir. Para gravar uma regra nova:
`python3 .lmdf/skills/registrar-memoria/scripts/registrar.py regra-de-skill --skill metodo --texto ... --regra ...`
