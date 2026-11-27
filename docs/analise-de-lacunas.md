# Análise de lacunas · v1.0.0

> Feita pela CEO em 2026-11-26, a pedido do Fundador: "o que falta para o framework funcionar de verdade, se auto-evoluir
> e servir a qualquer profissão (um contador, um negócio físico, um infoprodutor)?"

## O teste do contador

Se o framework fosse entregue hoje a um contador com 80 empresas-clientes, isto aconteceria:

| Momento | O que acontece hoje | Onde quebra |
|---|---|---|
| Entrevista | As perguntas funcionam para qualquer negócio | Não pergunta nada específico de profissão regulada (conselho de classe, sigilo, regras de publicidade) |
| Primeira diretoria | A CEO escolhe cargos do catálogo | O catálogo é de uma agência digital: não existe "operação contábil", que é o coração do negócio dele |
| Clientes | Não há onde registrar as 80 empresas | O framework enxerga uma empresa só; não tem carteira de clientes |
| Primeiro pedido ("fecha a folha do cliente X") | A CEO entende o pedido | Não há onde o pedido viver, com dono, prazo e status; ele some quando a sessão acaba |
| Hierarquia | A CEO "faz de conta" que é cada diretor | Os diretores não existem como agentes reais, com ferramentas próprias |
| Travas | Estão escritas na Constituição | Nada impede tecnicamente um agente de apagar, publicar ou gastar |
| Dados dos clientes | Iriam para `empresa/` e `conhecimento/` | Essas pastas vão para o GitHub: dado fiscal de terceiro fora do computador é risco de LGPD e de sigilo profissional |
| Evolução | Correções viram memória | Ninguém revisa a memória, conta pedidos repetidos nem retesta skills: a evolução depende de alguém lembrar |
| Primeira semana | O contador espera valor | Sem especialistas prontos, o time começa do zero absoluto; o valor demora a aparecer |

## As lacunas, por tema

### A · Fazer a hierarquia funcionar de verdade
1. **Pedidos (ordem de serviço).** Cada demanda vira um arquivo com quem pediu, dono, prazo, status, entregas e o "aprovado".
   Sem isso, o "pedido desce, entrega sobe" não deixa rastro e a hierarquia não tem como ser auditada.
2. **Agentes reais.** Gerar, a partir de cada ficha, um subagente do Claude Code (`.claude/agents/`) com a lista fechada
   das ferramentas da carteira. Hoje só a CEO existe de fato.
   **Feito na 1.3.0:** o `sincronizar` gera o subagente de cada agente ativo, e o Artigo 13 proíbe trabalho fora do cargo.
   Falta: preencher `ferramentas_claude` nas fichas para fechar a lista de ferramentas de cada time.
3. **Travas técnicas.** Regras de permissão e hooks que pedem confirmação antes de apagar, publicar, ativar anúncio ou pagar.
   Hoje as travas são só texto.
4. **Revisar entrega.** Uma skill comum para sênior e diretor revisarem e devolverem trabalho com critério.

### B · Servir a qualquer negócio
5. **Modelos de empresa.** Pontos de partida por tipo de negócio (serviço profissional, comércio físico, e-commerce,
   infoproduto, agência, SaaS). A entrevista escolhe o modelo e o catálogo de cargos se adapta, com o cargo da operação
   principal (por exemplo, "Diretora de Operações Contábeis").
6. **Criar cargo.** Hoje a CHRO só cria skills. Ela precisa criar cargos novos quando o negócio pede.
7. **Entrevista adaptativa.** Perguntas extras conforme o modelo: endereço, horário e estoque para o negócio físico;
   conselho de classe e sigilo para a profissão regulada; plataforma de vendas para o infoproduto.
8. **Perfil regulatório.** Regras da profissão (publicidade, sigilo, ética) registradas na empresa e conferidas pela CLO.
9. **Carteira de clientes.** Uma ficha por cliente atendido, para quem presta serviço a muitas empresas.
10. **Privacidade dos dados.** Separar o que é framework (vai para o Git) do que é dado sensível de cliente (fica só na máquina).

### C · Auto-evolução
11. **Placar.** A métrica de cada cargo, medida de verdade. Sem medir, não há como saber se o time está melhorando.
12. **Rituais executáveis.** Skills para o resumo da manhã, o comitê semanal e o conselho mensal.
13. **Ritual de evolução.** Todo mês a CHRO lê os pedidos e as correções e então:
    - propõe skills e cargos novos para o que se repete;
    - aposenta o que não é usado;
    - consolida a memória;
    - retesta as skills vencidas.
14. **Ingerir material.** Transformar o que o dono entrega (PDF, planilha, vídeo, áudio) em notas com fonte.
15. **Busca no conhecimento.** Quando as notas passarem de algumas dezenas, buscar por assunto, e não só pelo índice.

### D · Virar produto
16. **Biblioteca de especialistas prontos.** Kits por área (marketing, comercial, produto/infoproduto, financeiro, processos),
    que a CHRO ativa quando há uso. Isso conserva o "começar do zero" sem deixar o cliente sem valor na primeira semana.
17. **Conectar ferramenta.** Uma skill para descobrir se a ferramenta tem API ou MCP, registrar na carteira e guardar a credencial.
18. **Instalar e atualizar.** Atualizar o framework sem tocar nos dados da empresa.
19. **Guia para leigos.** Um "Comece aqui" em português simples para quem nunca abriu um terminal.
20. **Outras ferramentas.** Testar no Codex e no Antigravity.

## Ordem recomendada

| Onda | O que entra | Por quê |
|---|---|---|
| 1 · Funcionar | 1 Pedidos, 2 Agentes reais, 3 Travas técnicas, 11 Placar, 12 Rituais | Sem isso, a hierarquia é só desenho |
| 2 · Qualquer negócio | 5 Modelos, 6 Criar cargo, 7 Entrevista adaptativa, 8 Perfil regulatório, 9 Clientes, 10 Privacidade | É o que faz o contador, a padaria e o infoprodutor caberem |
| 3 · Evoluir e vender | 13 Ritual de evolução, 14 Ingerir, 15 Busca, 16 Biblioteca, 17 Conectar, 18 Instalar, 19 Guia, 20 Ferramentas, 4 Revisar | Transforma o framework num produto que melhora sozinho |

## Confiança

- **Alta:** as lacunas 1 a 3 e 9 a 11 foram conferidas nos arquivos: não existem `.claude/agents/`, permissões nem
  pastas de pedidos, clientes ou placar.
- **Alta:** o Claude Code aceita subagentes com lista fechada de ferramentas, regras de permissão e hooks.
- **Média:** o desenho dos modelos de empresa e da biblioteca de especialistas precisa ser validado com um usuário real
  de outra profissão (por exemplo, um contador).
- **Baixa até um parecer jurídico:** os requisitos de LGPD e de sigilo profissional para dados de clientes.
