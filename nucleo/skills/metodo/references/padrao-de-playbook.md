# Padrão de playbook da casa

O que a literatura de checklists, runbooks e playbooks de operação sustenta, traduzido para o nosso formato.

| Critério | Base | No nosso playbook |
|---|---|---|
| Gatilho observável | "Health score abaixo de 4" é gatilho; "a conta parece instável" não é | A seção 1 diz "use quando" com uma condição mensurável |
| Um dono nomeado | Play sem dono não roda | O cargo responsável no topo (a skill de cargo que a CEO carrega) |
| Decisão em se/então | Critérios e limites de escalada explícitos | Cada bifurcação tem a regra e o que sobe ao Fundador |
| Pausa com checklist curto | Gawande/Boeing: 5 a 9 itens por pausa, só o que é perigoso esquecer, 60 a 90 segundos | "Antes de publicar", "antes de ligar verba", "antes de entregar" |
| Itens-chave, não o manual | O checklist apoia o especialista; não substitui o julgamento | O passo a passo detalhado fica nas skills e nas referências |
| Modos de falha | Prática de SRE: falha, causa, sinal, mitigação | Seção "onde quebra e como perceber" |
| Métrica e revisão | Métrica é o laço de retorno; playbook velho é pior que nenhum | Faixas de referência e `revisar_em` |
| Testado no real | Testar em casos reais antes de adotar | Regra só vira "comprovada na casa" depois de rodar |
| Carregado sob demanda | Padrão de skills da Anthropic (divulgação progressiva) | Playbook cabe numa leitura; o detalhe fica em `referencias/` |

## Esqueleto fixo (11 seções)

1. **Quando usar.** Gatilho observável e para quem não serve.
2. **Dono e alçadas.** Cargo dono; o que ele decide; o que sobe ao Fundador (Artigo 1).
3. **Diagnóstico.** As 3 a 6 perguntas cujas respostas decidem o caminho.
4. **Estratégia.** As escolhas, em se/então, com o critério de cada uma.
5. **Execução.** Etapas em ordem; cada etapa com entrada, saída e um checklist de pausa de 5 a 9 itens.
6. **Ferramentas.** O que se usa em cada etapa e quem é o time dono (carteira).
7. **Métricas.** O que medir, faixa de referência de mercado e a nossa faixa (quando houver).
8. **Modos de falha.** Falha, como perceber, o que fazer.
9. **O que não fazer.** As regras negativas, uma linha cada.
10. **Especialidades.** As skills que executam as etapas (existentes e propostas).
11. **Revisão.** `revisar_em`, o que dispara revisão antes, e o estado de cada regra (regra, hipótese, comprovada na casa).

O cabeçalho (frontmatter) traz tema, dono, versão, `criado_em`, `revisar_em`, fontes (só quantidade e tipos) e status
(`rascunho`, `em uso`, `comprovado`).

## Tamanho

Até 300 linhas. Passou disso, parte vai para `referencias/`, com ponteiro na seção certa.
