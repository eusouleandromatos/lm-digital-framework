# Histórico do framework

> Decisões sobre o próprio LM Digital Framework (e não sobre a empresa que o usa).
> Formato: `AAAA-MM-DD · decisão · motivo`.

## 2026-11-26 · Versão 0.1

- **Nome:** LM Digital Framework. Tese: "a empresa de um homem só, comandada por um time de agentes".
- **Escrito do zero.** Nenhum arquivo do BMAD, do AIOX ou do MegaBrain foi copiado. O repositório fica fora da
  pasta do MegaBrain, porque a licença dele proíbe usar o software para construir um produto concorrente.
- **Hierarquia:** Fundador e Presidente (humano) → CEO → diretoria → sêniores → especialistas. O Fundador escolheu
  ficar como Fundador e Presidente, e não como CEO, para falar com uma pessoa só.
- **Tudo passa pela hierarquia:** o pedido desce e a entrega sobe; atalho só para rotina aprovada e registrada.
- **Especialista é skill**, e não mais um nível da hierarquia. Roda como subagente quando precisa de ferramenta própria.
- **Cada time é dono das suas ferramentas;** o Fundador decide a lista.
- **Começa do zero:** toda instalação começa pela entrevista inicial. Só CEO e CHRO vêm ativas; os outros cargos
  ficam no catálogo até haver trabalho para eles.
- **Nunca esquecer:** memória escrita no mesmo turno, nunca apagada, em `memoria/`, nas memórias dos agentes e nas skills.
- **Aprender sempre:** o que não se sabe é pesquisado, registrado com fonte e, se recorrente, vira especialista.
- **Estilo de arquitetura:** o Fundador pediu o mesmo estilo de criação do MegaBrain, sem cópia.
  Ver `docs/arquitetura.md`.
- **Futuro:** vender em 3 níveis (skill avulsa, time e framework completo).

## 2026-11-26 · Versão 0.2 · Skills no padrão Anthropic

- **Decisão do Fundador:** toda skill segue o padrão oficial do criador de skills da Anthropic.
- As 4 skills de base foram reescritas: descrição que diz quando usar, `metadata` no cabeçalho
  (dono, área, versão, verificação), corpo que explica o porquê, `references/` para consulta, `assets/` para modelos,
  `scripts/` para o que não pode variar e `evals/` com casos de teste.
- Scripts novos (só biblioteca padrão do Python): `aprender/scripts/indexar.py` (refaz o índice do conhecimento),
  `registrar-memoria/scripts/registrar.py` (grava memória com data e na seção certa, sem apagar) e
  `contratar-especialista/scripts/validar_skill.py` (confere o padrão).
- O modelo de skill saiu de `skills/_modelo/` e foi para `skills/contratar-especialista/assets/modelo/`, junto do
  processo que o usa.
- A Constituição (Artigo 6) passou a exigir o padrão e o validador para toda skill nova.

## 2026-11-26 · Artigo 11 · Quem fala se identifica

- **Decisão do Fundador:** toda fala de agente começa com `Nome Sobrenome - CARGO:` (ex.: `Marina Costa - CMO:`).
- Entrou como Artigo 11 da Constituição, no `CLAUDE.md`, no campo `assinatura` das fichas e nas identidades.

## 2026-11-26 · Versão 0.3 · Testes das skills de base

- Iteração 1: 98% com as skills, 77% sem elas (9 casos).
- Iteração 2: 98% com as skills, 67% sem elas (12 casos, com 3 casos novos e a assinatura do Artigo 11).
- As 4 skills ganharam a assinatura do Artigo 11; `aprender` e `registrar-memoria` passaram a usar a assinatura da CEO quando não houver ficha.
- Resultados guardados fora do repositório, na pasta de testes da sessão.

## 2026-11-26 · Versão 1.0

- Reteste da assinatura da skill `aprender`: 4 de 4.
- As 4 skills de base passam para a versão 1.0. O Fundador delegou a decisão à CEO ("você que decide").
- Primeiro commit no ramo `feat/fundacao-v1`.

## 2026-11-26 · Versão 1.1.0 · Núcleo, pacotes de área e instalador

- **Decisão do Fundador:** o GitHub guarda só o produto (núcleo + instalador), como o BMAD e o AIOX; cada empresa
  instala na própria pasta e o framework aprende o negócio com o uso.
- **Instalador `lmdf.py`** (só biblioteca padrão): `instalar` (com cadastro rápido de 4 perguntas), `atualizar`, `areas`,
  `sincronizar` e `status`.
- **Pacotes de área:** marketing, comercial, produto digital (novo, com CPO), tecnologia, operações, finanças e jurídico.
  Depois da entrevista, as áreas que não servem são removidas com o aprovado do Fundador e voltam quando forem necessárias.
- **Artigo 12:** `.lmdf/` é o núcleo e é trocado nas atualizações; o resto da pasta é da empresa. As emendas do Fundador
  ficam em `organizacao/emendas.md`.
- **Regras aprendidas das skills do núcleo** passam para `aprendizado/<skill>.md`, para a atualização não apagá-las.
- **Testado** numa pasta temporária: instalar, cadastro, remover e devolver áreas, regra aprendida, skill da empresa,
  validador e atualizar sem tocar nos dados.

## 2026-11-26 · Acesso por convite

- **Decisão do Fundador:** nesta fase, o acesso é por convite no GitHub (opção 1). A chave de licença online fica para a venda em escala.
- Guia em `docs/acesso-por-convite.md`.

## 2026-11-26 · Versão 1.2.0 · Pacotes de nicho

- **Decisão do Fundador:** os pacotes vão ser atualizados e acrescentados sempre (gestão condominial, advocacia trabalhista e outros),
  com informação atualizada.
- **Nichos** (verticais, por profissão) separados das **áreas** (horizontais, de toda empresa). A instalação traz só o índice;
  a entrevista reconhece o ramo pelos sinais e propõe baixar o pacote.
- `lmdf.py nichos` (adicionar e remover) e `lmdf.py verificar-pacotes` (mantenedor: valida, lista o que venceu e refaz o índice).
- Skill do mantenedor `ferramentas/criar-pacote`, no padrão Anthropic, com 2 casos de teste.
- Primeiros nichos, em rascunho: `gestao-condominial` e `advocacia-trabalhista`. As regras da profissão ainda estão marcadas
  como "a pesquisar com fonte".

## 2026-11-27 · Versão 1.3.0 · Cada um no seu cargo

- **Decisão do Fundador:** nenhum agente faz o que não é do cargo dele. Motivo: na instalação real, a CEO desenhou o
  wireframe no Figma e codou a tela do CRM, trabalho do web design sênior e do tech lead.
- **Causa:** a ficha da CEO dizia "enquanto um diretor não está ativo, responde pela alçada dele", lido como licença
  para executar. Agora ela decide no lugar do cargo vago, mas não executa.
- **Constituição, Artigo 13:** quem comanda não executa; a execução roda no subagente do cargo; a ferramenta acompanha
  o cargo; cargo vago espera o aprovado; pedido fora do cargo volta; só o Fundador abre exceção.
- **Subagentes de verdade:** `lmdf.py sincronizar` gera `.claude/agents/<slug>.md` para cada agente ativo (menos a CEO,
  que é a sessão principal), a partir da ficha. Campo opcional `ferramentas_claude` na ficha fecha a lista de ferramentas.
- **Instruções da CEO no núcleo:** `.lmdf/instrucoes-da-ceo.md`, importado pelo `CLAUDE.md`. As próximas atualizações
  chegam sozinhas; o `CLAUDE.md` da empresa fica só com as "Regras desta empresa".
- **Migração:** o `atualizar` gera `CLAUDE.md.novo` e `AGENTS.md.novo` com o modelo novo e as regras próprias da
  empresa já copiadas, e avisa das linhas antigas que contradizem o Artigo 13 nas fichas e nas alçadas.

## 2026-11-27 · Versão 1.4.0 · Pedidos, salvar e decisões sem contradição

Melhorias vindas da análise da primeira instalação real (AgentIA, 1,5 dia de uso).

- **Pedidos:** `lmdf.py pedidos novo|mudar|listar`, com dono, prazo, status e as palavras do Fundador, em
  `memoria/pedidos.json` e `memoria/pedidos.md`. Motivo: as pendências do diário se repetiam e ficavam velhas.
- **Salvar:** `lmdf.py salvar -m "..."` faz um commit da empresa. Recusa se o `.gitignore` não protege `cofre/` e `.env`.
  Motivo: a instalação tinha git, mas nenhum commit.
- **Decisões:** `registrar.py decisao --substitui "trecho"` risca a decisão antiga, e o script avisa das parecidas.
  Motivo: o ritmo de prospecção foi decidido três vezes sem nenhuma marcada como substituída.
- **Fim de etapa:** lição vira regra na memória (não fica só no diário), pendente vira pedido e a empresa é salva.
- **Rotinas e atalhos:** modelo de rotina em `organizacao/rotinas/`; atalho só com teto, regra de parada e data de revisão.
- **Catálogo de skills do núcleo** gerado a cada atualização, entre marcas, sem tocar no resto do arquivo.
- **`atualizar --aplicar-ajustes`:** troca só as linhas antigas conhecidas que contradizem a Constituição.
- **Carteira:** "Todos" só para ferramenta de base; ferramenta de trabalho tem time dono.
- **`atualizar` não volta versão:** se a fonte for mais velha que a instalação, ele para e manda rodar `git pull`.
- Caso de teste novo `decisao-nova-substitui-antiga` (registrar-memoria 1.2): versão nova 3/3; a 1.1 riscou a antiga mas
  deixou a decisão nova só dentro da linha riscada, sem linha ativa.
- Fica para uma versão própria: o escritório virtual, o ponto e o CRM como pacote opcional.

## 2026-11-30 · Versão 1.5.0 · Adaptador para o Orca

- **Decisão do Fundador:** usar o framework dentro do Orca, com bots, e deixar isso pronto para qualquer instalação.
- **Desenho:** a empresa continua morando na pasta da instalação. Bot do Orca é a recepção de um cargo (conversa,
  e-mail, agenda, webhooks) e manda o trabalho para a pasta da empresa (`orca agent launch` ou outro bot). As rotinas
  rodam como automações do projeto, com o Claude dentro da pasta, carregando `CLAUDE.md` e subagentes. Motivo: um bot
  roda na pasta dele (`~/.orca/bots/<nome>`) e não carregaria a Constituição nem os subagentes; um bot por cargo
  espalharia a memória da empresa.
- `.lmdf/integracoes/orca.py`: `preparar` (almas e plano em `integracoes/orca/`), `estado`, `automacoes --criar`
  (sempre desligadas, para não rodar em dobro com outro agendador) e `alma --bot X --instalar`.
- Campos novos e opcionais: `bot_orca` na ficha; `orca_agenda`, `orca_agente` e `orca_precheck` na rotina.

## 2026-11-30 · Versão 1.5.1 · Primeiro bot no Orca

- Testado na AgentIA: o primeiro bot nasce pela tela "Novo bot" do Orca; `orca bot create --offer` só roda de dentro do
  chat de um bot, e foi assim que o segundo nasceu (cartão no chat da Roberta, Fundador clicou em Create bot).
- Bot só aceita mensagem do tipo handoff, question ou status (dispatch é recusado).
- O bot roberta leu os pedidos da empresa a partir da pasta dele e confirmou que abre agente na pasta da empresa.

## 2026-11-30 · Versão 1.6.0 · Modelo por cargo

- **Decisão do Fundador:** a CEO orquestra no Fable, e cada subagente roda num modelo escolhido sozinho, para não gastar
  tokens à toa.
- Modelo automático pela alçada: 3 (CEO) Fable; 2 (diretores) e 1 (executores) Sonnet. A ficha troca com `modelo:`
  (fable, opus, sonnet, haiku ou herdar). O `sincronizar` grava o `model:` em cada subagente de `.claude/agents/`.
- Instalação nova já sai com `"model": "fable"` em `.claude/settings.json` (a sessão principal é a CEO).
- Orca: cada automação roda no modelo de quem executa a rotina (`--extra-agent-args=--model ...`), e
  `orca.py modelos` ajusta as automações que já existem.

## 2026-11-30 · Versão 1.6.1 · Modelo dos bots

- `orca.py alma --instalar` grava também o modelo do bot em `~/.orca/bots/<bot>/.claude/settings.json` (o do cargo de
  maior alçada que ele representa), um arquivo que o Orca não reescreve.

## 2026-11-30 · Versão 1.6.2 · Atalhos valem nos subagentes

- O texto gerado dos subagentes e das almas dos bots dizia "nada sai sem o aprovado" sem citar os atalhos da matriz;
  um executor com atalho aprovado (ex.: publicar a pauta) hesitaria. Agora diz que o atalho vale dentro do teto e da
  regra de parada. Achado pela CHRO da AgentIA ao ativar o time de conteúdo.

## 2026-11-30 · Versão 1.6.3 · Ferramenta é do TI

- **Decisão do Fundador:** "ele é só o comercial, era pra galera de TI ta mexendo naquilo". O bot do Comercial,
  ao receber um cartão de conexão do Google, entrou na configuração do Google Cloud (criou projeto, ativou APIs).
- **Constituição, Artigo 13, item 6:** configurar conta, conector, credencial, MCP, nuvem e webhook é do TI.
- **Trava técnica:** `orca.py alma --instalar` nega, no `.claude/settings.json` de todo bot que não é do TI, os
  comandos de configuração (`orca bot google-setup`, `tools add/rm/connect`, `composio`, `plugin`, `webhooks`,
  `gcloud`, `claude mcp`). A alma e os subagentes dizem a regra por escrito.
- DevOps do pacote de Tecnologia passa a citar integrações e acessos.

## 2026-11-30 · Versão 1.6.4 · A trava que funciona

- **Correção da 1.6.3:** os bots do Orca rodam com as permissões liberadas e não leem o `.claude/settings.json` da
  casa deles. O "negar" e o `model` gravados lá não valiam (conferido nos registros: os dois bots rodaram no Opus).
- **Trava de verdade:** `trava_ti.py`, um gancho PreToolUse instalado em `~/.claude/settings.json` por
  `orca.py trava --instalar`. Na casa de um bot sem o marcador `.lmdf-ti`, ele barra google-setup, tools, composio,
  plugin, webhooks, gcloud e claude mcp. Fora das casas dos bots, não faz nada.
- O bot do TI recebe o marcador `.lmdf-ti` no `alma --instalar`.
- O subagente do TI não recebe mais "não configure": recebe a regra do TI.
- **Modelo dos bots:** escolhido no seletor "Modelo" do chat de cada bot, no Orca (o arquivo da casa não vale).

## 2026-11-30 · Versão 1.6.5 · Trava reconhece o jeito que o bot chama o Orca

- Os bots chamam `"${ORCA_CLI_COMMAND:-orca}" bot google-setup ...`; o padrão da 1.6.4 exigia `orca bot` e deixava
  passar. Agora a trava olha o subcomando (`bot google-setup`, `bot tools add`...), qualquer que seja o executável.

## 2026-11-30 · Versão 1.7.0 · Um bot por diretoria, do organograma

- **Pergunta do Fundador:** "E os outros bots? de design por exemplo? cadê o organograma funcionando?"
- O adaptador monta os bots sozinho a partir do `reporta_a` das fichas: cada diretor (quem responde à CEO) ganha um
  bot com o primeiro nome dele, e o time entra no bot do chefe. O design (diretor de arte) fica no bot do Marketing.
  `bot_orca` na ficha continua mandando, quando preenchido.
- `preparar` gera também `integracoes/orca/ORGANOGRAMA.md`: a árvore da empresa com o bot e o subagente de cada cargo.

## 2026-11-30 · Versão 1.7.1 · Canal de alerta

- **Decisão do Fundador:** os alertas e o resumo do dia chegam no chat da Roberta, que ele acompanha no Orca do celular.
- Toda automação e todo bot que não é a CEO mandam alerta (só os casos da emenda) e o resumo do fim do dia ao bot da
  CEO com `orca orchestration send --type status --subject "ALERTA: ..."`. A alma da CEO repassa ao Fundador em até
  5 linhas e não manda mais nada sem ele pedir.
- `orca.py modelos` refaz também o texto das automações que já existem.

## 2026-11-30 · Versão 1.7.2 · Rotina na mesma conversa

- **Pedido do Fundador:** o ciclo comercial roda dentro de uma conversa só, sem abrir conversa nova a cada 30 minutos.
  O Antigravity não permite (cada disparo abre uma conversa nova); o Orca permite (`--reuse-session`).
- Campo `orca_sessao: continua` na rotina. Nesse modo o Orca não aceita modelo extra: vale o da sessão.
- O texto das automações cuja rotina é de outro cargo diz que a conversa é da CEO e que ela chama o subagente dono da
  rotina (Artigo 13), em vez de executar.

## 2026-12-01 · Versão 1.8.0 · Skill `metodo` (playbooks da casa)

- **Decisão do Fundador:** o framework estuda um tema (YouTube com filtro de views e curtidas, fontes gringas primeiro,
  artigos, livros, docs oficiais), consolida e escreve o playbook da casa, sem nome de autor e sem citação literal, e
  mantém o playbook vivo (revisão em 90 dias). Dele nascem as especialidades.
- Skill de base `metodo` (5ª do núcleo): dois modos (método e fonte única); lista de fontes aprovada pelo Fundador
  antes do estudo; estudo em paralelo por subagente (único caso em que ele ganha contexto próprio); regra = 2 fontes,
  hipótese = 1, discordância = decisão do Fundador; camada privada `conhecimento/fontes/` nunca entra em pacote.
- Padrão de playbook de 11 seções, com base em checklists (pausas de 5 a 9 itens), runbooks (modos de falha) e
  playbooks de operação (gatilho observável, dono, se/então, métricas, revisão).
- Scripts: `buscar_fontes.py` (yt-dlp, filtros) e `transcrever.py` (legenda ou whisper; PDF via pdftotext).
- Piloto ainda não rodado, por decisão do Fundador.

## 2026-12-01 · Versão 1.8.1 · Requisitos na instalação

- **Pedido do Fundador:** ao instalar em outra pasta, o framework já mostra o que a máquina precisa ter.
- `lmdf.py instalar` começa conferindo python3, git, claude, gh (obrigatórios) e yt-dlp, ffmpeg, whisper, pdftotext
  (opcionais, da skill `metodo`), com o comando de instalação para Mac ou Linux, e oferece instalar pelo brew/pipx.
- `lmdf.py requisitos [--instalar]` faz o mesmo a qualquer hora.

## 2026-12-01 · Versão 2.0.0 · Cargos como skills, empresa que aprende aos poucos, travas na ferramenta

Base: artigo da Anthropic de 22/10/2026 sobre dobrar subagentes num loop só com skills sob demanda, e a auditoria da
AgentIA (entregas/diretoria/2026-12-01-auditoria-subagentes-vs-skills.md).

- **Cargos como skills.** `sincronizar` gera `skills/cargo-<slug>/SKILL.md` de cada ficha ativa; a CEO carrega o cargo
  na mesma conversa (identidade, alçada, travas, assinatura). Subagente só com `executa_como: ferramenta` na ficha
  (leitura pesada ou paralelo). Artigo 13 reescrito; instruções da CEO reescritas.
- **Entrevista opcional (Artigo 7).** A empresa trabalha no primeiro pedido; a CEO pergunta só o que falta, grava com
  fonte; pasta `entrada/` para o que o Fundador soltar. `/entrevista-inicial` fica para quem prefere.
- **Travas na ferramenta.** Gancho `.lmdf/ganchos/travas.py` (PreToolUse): barra apagar; publicar, enviar e pagar só
  com `LMDF_APROVADO=1`, registrado em `memoria/aprovados.log`. Instalado pelo `settings.json` do modelo.
- **Biblioteca de casos** (`casos/`): modelo de caso com resultado e fonte; consultada pelas especialidades.
- **Distribuição.** Repositório público para leitura; a instalação pede um código (`--codigo` ou pergunta; hash no
  instalador). LICENSE própria (uso a quem recebeu o código; sem redistribuição nem produto derivado).
- Medição antes e depois: ver docs/medicao-2.0.md.

## 2026-12-01 · Versão 2.1.0 · Second Brain

- **Pedido do Fundador:** um painel visual, estilo Netflix, com movimento, de tudo o que a empresa aprendeu, que já vem
  na instalação e roda em localhost.
- `python3 .lmdf/lmdf.py cerebro` sobe `.lmdf/cerebro/servidor.py` (só biblioteca padrão, só 127.0.0.1, só leitura) em
  http://localhost:4777. O instalador pergunta no fim se abre agora.
- Lê a própria pasta: métodos (playbooks), especialidades e cargos, casos, notas com fonte, regras aprendidas, time,
  empresa, entregas. Início com saudação, totais, aprendido na semana, para revisar, onde estamos, pedidos abertos e
  atividade. Fileiras por categoria, cartões com capa gerada (gradiente por título) ou `capa:` do cabeçalho, busca,
  leitor com sumário, metadados e links entre documentos. Rotas: `#tela=<slug>` e `#doc=<caminho>`.
- Nunca serve `cofre/`, `.env` nem `.git`.

## 2026-12-01 · Versão 2.2.0 · Second Brain responsivo, orbe, cofre e agrupamento

- **Responsivo com cara de app:** no celular o trilho vira barra de abas no rodapé, grade em coluna, leitor em tela
  cheia, manifesto para "adicionar à tela inicial".
- **Orbe (o "JARVIS" da empresa):** porta fiel do componente Orb do React Bits (variante JS-CSS, WebGL2, MIT) para
  JavaScript puro, com as cores #9c43fe/#4cc2e9/#101499, intensidade ao passar o mouse, rotação, cursor e pulso ao
  clicar. Sem React, sem dependências.
- **Cofre de senhas:** `lmdf.py cofre guardar|listar|mostrar|apagar`. No Mac as senhas ficam no Keychain do sistema;
  em outros sistemas, em `cofre/senhas.json` (600, fora do git). Índice sem senha em `cofre/indice.json`; cada acesso
  em `memoria/cofre-acessos.log` (sem o valor). Artigo 1, item 4: mostrar ao Fundador a própria senha, quando ele pede,
  é permitido; a qualquer outra pessoa, nunca. Apagar exige `--confirmar`.
- **Agrupamento no painel:** especialidades com o mesmo prefixo (ex.: 58 `clickmax-*`) viram um cartão só, que abre a
  lista interna.

## 2026-12-01 · Versão 2.3.0 · O JARVIS fala

- **Decisão do Fundador:** a tela inicial é uma inteligência que fala com ele ("Bom dia, Leandro. O que vamos operar
  hoje?"), em frases que qualquer pessoa entende, e separa o que veio de fábrica do que a empresa aprendeu.
- Servidor: `briefing` em frases (estudando, aprendendo, time e especialidades por origem, entregamos, momento do
  negócio escrito pela CEO, revisões vencendo), `preciso_de_voce` (pedidos do Fundador e aguardando aprovado) e
  `origem` em cada item (fabrica = núcleo; fornecedor = skills com prefixo de fornecedor; empresa = aprendido aqui).
- Tela: orbe grande centralizado com anéis giratórios, frases digitadas uma a uma, botão "Ouvir" (voz do sistema em
  pt-BR), "Preciso de você" com "copiar ordem" para colar na conversa com a CEO, três portas (sabemos fazer, estamos
  aprendendo, já fizemos), barra "de onde vem o que a empresa sabe", faixa de origem em todo cartão, filtro
  Tudo/Framework/Fornecedor/Aprendido nas seções, dock único no rodapé (desktop e celular), ajuda "?" em 5 passos.
- Nomes das seções em linguagem simples: Como fazemos, O que sabemos fazer, O que já fizemos, O que descobrimos,
  Lições, Quem é quem, Nossa empresa, Trabalhos entregues.
- Servidor envia `Cache-Control: no-store` e os arquivos levam versão na URL: a atualização do framework aparece
  sem limpar cache.

## 2026-12-01 · Versão 2.3.1 · Sem voz, busca por ⌘K

- **Decisão do Fundador:** a voz do sistema ficou ruim e sai ("Vamos deixar sem voz"). A barra de busca fixa no topo
  também sai.
- Tela: botão "Ouvir" e leitura em voz removidos. A busca virou uma paleta que abre com ⌘K (ou Ctrl+K), com a tecla
  `/` ou pelo botão "Buscar" no dock, e fecha com Esc. Os resultados aparecem dentro da paleta, abaixo do campo.
  O topo guarda só o "?" de ajuda e o relógio.

## 2026-12-01 · Versão 2.4.0 · Escritório virtual e CRM de prospecção no núcleo

- **Decisão do Fundador:** o escritório virtual e a tabela de prospecção têm que vir junto em toda instalação nova
  ("tem que ir junto"). A instalação dele (AgentIA) continua como está.
- Código em `.lmdf/escritorio/` (servidor, `crm.py`, `ponto.py`, telas e testes), trocado pela atualização. Dados em
  `escritorio/dados/` da empresa (`crm.json`, `ponto.jsonl`), nunca tocados. `escritorio/README.md` explica o uso.
- `python3 .lmdf/lmdf.py escritorio [--porta 4321] [--sem-abrir]` abre http://localhost:4321 (CRM em /crm).
- O que era específico da LM Digital virou genérico: nome da empresa e do Fundador vêm de `empresa/cadastro.md`;
  responsáveis do CRM vêm dos agentes ativos; dias e horas da agenda, palavras proibidas em mensagem e origens vêm de
  `escritorio/config.json` (opcional, com padrões).
- Rotinas do modelo: ponto de entrada e saída pelo `ponto.py`; prospecção e follow-up pelo `crm.py`.

## 2026-12-01 · Versão 2.5.0 · Second Brain minimalista

- **Decisão do Fundador:** "não quero utilizar o Second Brain para tudo, quero apenas para ver os conhecimentos que foram
  aprendidos através de vídeos etc. e as especialidades. Ele vai ser mais minimalista."
- Ficam cinco seções: Playbooks (`metodos/`), Fontes estudadas (`conhecimento/fontes/`), Descobertas
  (`conhecimento/notas/`), Lições (`aprendizado/`) e Especialidades (skills, sem as de cargo).
- Saem: a fala do JARVIS com o orbe, "Preciso de você", pedidos, time, empresa, casos, trabalhos entregues e o estado do
  negócio. O servidor não lê mais `memoria/`, `agentes/`, `empresa/`, `casos/` nem `entregas/`. `orb.js` removido.
- Tela inicial: título, uma linha, a barra "de onde vem o que a empresa sabe" (framework, fornecedor, aprendido aqui) e
  as fileiras do que existe. Busca por ⌘K continua. Skill vista por dois caminhos (atalho e núcleo) aparece uma vez só.
