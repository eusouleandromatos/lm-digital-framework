# Critérios de fonte

O que os brasileiros fazem no digital costuma vir de fora com atraso. Por isso a busca começa em inglês e a fonte
brasileira só conta quando traz algo próprio (um caso, um número, uma regra local).

## Ordem de busca

1. Documentação oficial da plataforma envolvida (YouTube, Meta, Google, a ferramenta do tema). Peso máximo.
2. YouTube em inglês, com os filtros abaixo.
3. Livros e artigos de referência (em inglês, depois em português).
4. YouTube em português, só o que acrescenta ao que já foi achado.

## Filtros do YouTube (aplicados pelo `buscar_fontes.py`)

| Filtro | Valor padrão | Por quê |
|---|---|---|
| Data | últimos 18 meses | Tática envelhece rápido; conceito pode vir de livro |
| Views | mais de 50.000 | Alcance mínimo para valer o estudo |
| Curtidas | mais de 1.000 e razão curtidas/views acima de 2 % | Separa o que a audiência aprovou do que só foi empurrado |
| Duração | mais de 8 minutos | Corta clipe e Short; fica aula e estudo de caso |
| Canal | peso extra acima de 100 mil inscritos | Não é critério de corte, é de ordem |
| Prova | peso extra quando o vídeo mostra resultado próprio (painel, número, antes e depois) | Separa quem faz de quem comenta |
| Idioma | inglês primeiro; português só na segunda rodada | Ver acima |

Os valores mudam por tema: nicho pequeno tem menos views. O script aceita `--min-views`, `--min-likes`, `--meses`
e `--min-minutos`. Mude e diga ao Fundador por quê.

## O que entra na lista para o Fundador

Título, canal, data, duração, views, curtidas, idioma e uma linha de motivo ("mostra a estrutura de campanha com
números"). De 20 a 40 fontes. Ele corta e acrescenta antes do estudo.

## Peso na consolidação

| Fonte | Conta como |
|---|---|
| Documentação oficial atual | Regra sozinha |
| Resultado medido na nossa própria operação | Regra sozinha, com peso máximo |
| Vídeo, artigo ou livro gringo | Meia regra: precisa de outra fonte independente |
| Vídeo brasileiro que repete fonte gringa | Não conta como segunda fonte |
| Vídeo brasileiro com caso ou número próprio | Meia regra |

## Quando revisar

Playbook de tática (tráfego, canal, redes): 90 dias. Playbook de conceito (oferta, posicionamento): 180 dias.
Revisão antes do prazo quando a plataforma muda uma regra ou quando a operação mede algo que contradiz o playbook.
