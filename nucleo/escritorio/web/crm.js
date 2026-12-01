/* CRM de prospecção · LM Digital Framework
   A tela lê e grava a mesma base dos agentes (escritorio/dados/crm.json) pela API local. */
(() => {
  "use strict";

  // ---------- Ícones (os mesmos do Figma: Icon/Instagram, Threads, WhatsApp, Globe…) ----------
  const PATHS = {
    instagram: '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="0.6"/>',
    threads: '<path d="M16.6 10.4C16 8 14.3 7 12.2 7 9.3 7 7.5 9.2 7.5 12s1.9 5 4.7 5c2.4 0 4-1.4 4-3.3 0-1.8-1.5-2.7-3.6-2.7-1.6 0-2.6.7-2.6 1.8 0 1 .8 1.6 1.9 1.6 1.6 0 2.7-1.2 2.7-3.4"/><path d="M19.5 8.4C18.4 5.2 15.6 3.5 12 3.5 7 3.5 3.8 7.2 3.8 12S7 20.5 12 20.5c3.3 0 5.9-1.5 7-4.1"/>',
    whatsapp: '<path d="M20.5 12a8.5 8.5 0 0 1-12.6 7.4L3.5 20.5l1.2-4.2A8.5 8.5 0 1 1 20.5 12z"/><path d="M9.2 8.8c.3-.4.8-.4 1 0l.7 1.5c.1.3 0 .6-.2.8l-.5.5c.6 1.2 1.6 2.2 2.8 2.8l.5-.5c.2-.2.5-.3.8-.2l1.5.7c.4.2.4.7 0 1-.6.6-1.4.9-2.2.7-2.4-.6-4.3-2.5-4.9-4.9-.2-.8.1-1.6.5-2.2z"/>',
    globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3c2.5 2.4 3.8 5.6 3.8 9s-1.3 6.6-3.8 9c-2.5-2.4-3.8-5.6-3.8-9S9.5 5.4 12 3z"/>',
    users: '<path d="M16 19v-1a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v1"/><circle cx="9" cy="7" r="4"/><path d="M22 19v-1a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8"/>',
    dot: '<circle cx="12" cy="12" r="3.5"/>',
    more: '<circle cx="5" cy="12" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="19" cy="12" r="1"/>',
    plus: '<path d="M12 5v14M5 12h14"/>',
    close: '<path d="M18 6 6 18M6 6l12 12"/>',
    arrow: '<path d="M5 12h14"/><path d="m13 6 6 6-6 6"/>',
    kanban: '<rect x="3" y="4" width="5" height="16" rx="1"/><rect x="10" y="4" width="5" height="11" rx="1"/><rect x="17" y="4" width="4" height="7" rx="1"/>',
    grid: '<rect x="4" y="4" width="6" height="6" rx="1"/><rect x="14" y="4" width="6" height="6" rx="1"/><rect x="4" y="14" width="6" height="6" rx="1"/><rect x="14" y="14" width="6" height="6" rx="1"/>',
    calendar: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 10h18"/>',
    copy: '<rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v1"/>',
    inbox: '<path d="M22 12h-6l-2 3h-4l-2-3H2"/><path d="M5.5 5h13l3.5 7v6a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2v-6z"/>'
  };
  const icon = (n) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${PATHS[n] || PATHS.dot}</svg>`;

  // ---------- Utilidades ----------
  const $ = (sel, root = document) => root.querySelector(sel);
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const hoje = () => new Date().toLocaleDateString("sv-SE");
  const amanha = () => { const d = new Date(); d.setDate(d.getDate() + 1); return d.toLocaleDateString("sv-SE"); };
  const ddmm = (iso) => iso ? `${iso.slice(8, 10)}/${iso.slice(5, 7)}` : "";
  const quando = (iso) => new Date(iso).toLocaleString("pt-BR", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" }).replace(",", " às");
  const seguroURL = (u) => /^https?:\/\//i.test(u || "") ? u : "";
  const NOMES_POR = { sdr: "Camila (SDR)", cro: "Fernando (CRO)", ceo: "Roberta (CEO)", fundador: "Você", cmo: "Marina (CMO)" };
  // Fluxo de cadência: régua D1 → D2 (48h) → D3 (72h) → D7, e depois o funil de reunião
  const ORDEM = ["pronta", "d1_abertura", "d2_follow", "d3_valor", "d7_breakup", "respondeu", "reuniao_proposta", "reuniao_marcada", "cliente"];
  const CADENCIA = ["d1_abertura", "d2_follow", "d3_valor", "d7_breakup"];
  const LEGADO = { abordado: "d1_abertura", conversa: "respondeu", reuniao_feita: "reuniao_marcada" };
  const NOME_LEGADO = { abordado: "Abordado", conversa: "Em conversa", reuniao_feita: "Reunião feita", sistema: "Sistema" };
  const QUENTES = ["respondeu", "reuniao_proposta", "reuniao_marcada"];
  const nomeEtapa = (id) => ((estado.dados && estado.dados.etapas.find((e) => e.id === id)) || {}).nome || NOME_LEGADO[id] || id;

  const estado = {
    dados: null, view: location.hash === "#agenda" ? "agenda" : "kanban",
    aba: "todos", busca: "", origem: "", periodo: "tudo", etapaCelular: null,
    arrastando: null, aberto: null, sujo: false
  };

  function toast(msg, erro = false) {
    const t = document.createElement("div");
    t.className = "toast" + (erro ? " is-error" : ""); t.textContent = msg;
    $("#toasts").append(t); setTimeout(() => t.remove(), erro ? 5200 : 2800);
  }

  async function api(metodo, url, corpo) {
    const r = await fetch(url, {
      method: metodo, cache: "no-store",
      headers: corpo ? { "Content-Type": "application/json", "X-CRM": "1" } : {},
      body: corpo ? JSON.stringify(corpo) : undefined
    });
    const j = await r.json().catch(() => ({ erro: "Resposta inválida do servidor." }));
    if (!r.ok || j.erro) throw new Error(j.erro || `Erro ${r.status}`);
    return j;
  }

  // ---------- Regras de leitura ----------
  const alcancou = (p) => {
    let m = -1;
    for (const e of [p.etapa, ...(p.historico || []).map((h) => h.etapa)]) m = Math.max(m, ORDEM.indexOf(LEGADO[e] || e));
    return m;
  };
  const quente = (p) => p.temperatura ? p.temperatura === "quente" : QUENTES.includes(p.etapa);
  const acaoHoje = (p) => p.proximo_em && p.proximo_em <= hoje() && !["cliente", "perdido"].includes(p.etapa);
  const diasAte = (iso) => Math.round((new Date(iso + "T12:00") - new Date(hoje() + "T12:00")) / 864e5);
  const whatsURL = (p) => { const d = String(p.whatsapp || "").replace(/\D/g, ""); return d.length >= 10 ? `https://wa.me/${d}` : ""; };
  const threadsURL = (p) => p.threads ? `https://www.threads.net/${p.threads.startsWith("@") ? p.threads : "@" + p.threads}` : "";
  const igURL = (p) => `https://www.instagram.com/${encodeURIComponent(p.id)}/`;

  function linksDe(p) {
    const lista = [
      { canal: "Instagram", ic: "instagram", url: igURL(p), rotulo: "Abrir Instagram" },
      { canal: "Threads", ic: "threads", url: threadsURL(p), rotulo: "Abrir Threads" },
      { canal: "WhatsApp", ic: "whatsapp", url: whatsURL(p), rotulo: "Abrir WhatsApp" },
      { canal: "Site", ic: "globe", url: seguroURL(p.site), rotulo: "Abrir site" }
    ];
    const origem = p.origem || "Instagram";
    const daOrigem = lista.find((l) => l.canal === origem);
    const circulo = daOrigem
      ? { ...daOrigem, rotulo: `Veio do ${origem} · ${daOrigem.rotulo.toLowerCase()}` }
      : { canal: origem, ic: origem === "Indicação" ? "users" : "dot", url: "", rotulo: `Veio de ${origem}` };
    const resto = lista.filter((l) => l.canal !== circulo.canal && l.url);
    const tag = (l, cls) => l.url
      ? `<a class="link ${cls}" href="${esc(l.url)}" target="_blank" rel="noopener noreferrer" title="${esc(l.rotulo)}" aria-label="${esc(l.rotulo)}" data-stop>${icon(l.ic)}</a>`
      : `<span class="link ${cls}" title="${esc(l.rotulo)}" aria-label="${esc(l.rotulo)}">${icon(l.ic)}</span>`;
    return `<span class="links">${tag(circulo, "link--origin")}${resto.map((l) => tag(l, "")).join("")}</span>`;
  }

  // Vencimento do próximo toque: amarelo = hoje, vermelho = atrasado na régua, verde = em X dias
  function dataChip(p) {
    if (!p.proximo_em || ["perdido", "cliente"].includes(p.etapa)) return "";
    const dica = esc(`${p.proximo_passo || "Próximo passo"} · ${ddmm(p.proximo_em)}`);
    const n = diasAte(p.proximo_em);
    if (n === 0) return `<span class="due is-today" title="${dica}">Hoje</span>`;
    if (n < 0 && CADENCIA.includes(p.etapa)) return `<span class="due is-late" title="${dica}">Atrasado${n < -1 ? ` · ${-n}d` : ""}</span>`;
    if (n < 0) return `<span class="due" title="${dica}">${ddmm(p.proximo_em)}</span>`;
    return `<span class="due is-future" title="${dica}">Em ${n} ${n === 1 ? "dia" : "dias"}</span>`;
  }

  function filtrados() {
    const d = estado.dados; if (!d) return [];
    const q = estado.busca.trim().toLowerCase().replace(/^@/, "");
    return d.prospects.filter((p) => {
      if (estado.origem && (p.origem || "Instagram") !== estado.origem) return false;
      if (estado.aba === "quentes" && !quente(p)) return false;
      if (estado.aba === "hoje" && !acaoHoje(p)) return false;
      if (estado.aba === "perdidos" && p.etapa !== "perdido") return false;
      if (q && !`${p.id} ${p.nome || ""} ${p.nicho || ""}`.toLowerCase().includes(q)) return false;
      return true;
    });
  }

  // ---------- Menu lateral ----------
  function renderNav() {
    const n = estado.dados ? estado.dados.prospects.length : "";
    $("#nav").innerHTML = `
      <a href="/">${icon("grid")}Escritório</a>
      <a href="#kanban" data-view-link="kanban" ${estado.view === "kanban" ? 'aria-current="page"' : ""}>${icon("kanban")}Prospecção<span class="count">${n}</span></a>
      <a href="#agenda" data-view-link="agenda" ${estado.view === "agenda" ? 'aria-current="page"' : ""}>${icon("calendar")}Agenda</a>`;
    $("#topTitle").textContent = estado.view === "agenda" ? "Agenda" : "Prospecção";
  }

  // ---------- Kanban ----------
  function renderFunil(prospects) {
    const dias = { semana: 7, mes: 30 }[estado.periodo];
    const corte = dias ? Date.now() - dias * 864e5 : 0;
    const base = prospects.filter((p) => !corte || new Date(p.criado_em).getTime() >= corte);
    const conta = (min) => base.filter((p) => alcancou(p) >= min).length;
    const total = conta(1);
    const pct = (n) => total ? `${Math.round((n / total) * 100)}%` : "0%";
    const clientes = base.filter((p) => alcancou(p) >= 8 || p.cliente).length;
    const passos = [
      ["Prospectados", total, ""],
      ["Responderam", conta(5), pct(conta(5))],
      ["Reunião proposta", conta(6), pct(conta(6))],
      ["Reunião marcada", conta(7), pct(conta(7))],
      ["Clientes", clientes, pct(clientes)]
    ];
    const seg = (id, rot) => `<button data-periodo="${id}" aria-pressed="${estado.periodo === id}">${rot}</button>`;
    return `<section class="funnel" aria-label="Conversão">
      <div class="funnel__head"><span class="eyebrow">Conversão · % sobre os prospectados</span>
        <div class="segmented">${seg("semana", "7 dias")}${seg("mes", "30 dias")}${seg("tudo", "Tudo")}</div></div>
      <div class="funnel__steps">${passos.map(([r, v, t], i) => `${i ? `<span class="funnel__arrow">${icon("arrow")}</span>` : ""}
        <div class="stat ${i ? "" : "stat--first"}"><div class="stat__label">${r}</div><div class="stat__value"><b>${v}</b>${t ? `<span>${t}</span>` : ""}</div></div>`).join("")}</div>
    </section>`;
  }

  function renderKanban() {
    const d = estado.dados;
    const todos = d.prospects;
    const lista = filtrados();
    const prontas = todos.filter((p) => p.etapa === "pronta").length;
    const conta = (f) => todos.filter(f).length;
    const aba = (id, rot, n) => `<button data-aba="${id}" aria-pressed="${estado.aba === id}">${rot}<b>${n}</b></button>`;
    if (!estado.etapaCelular) estado.etapaCelular = (d.etapas.find((e) => todos.some((p) => p.etapa === e.id)) || d.etapas[0]).id;
    const opcoesOrigem = d.origens.map((o) => `<option ${estado.origem === o ? "selected" : ""}>${esc(o)}</option>`).join("");

    $("#main").innerHTML = `
      <header class="page-head">
        <div><h1>Prospecção</h1><p>Arraste os cards entre as etapas · clique no ícone para abrir a rede do lead</p></div>
        <div class="actions">
          <span class="live" id="live"><i></i>ao vivo</span>
          <button class="btn btn--secondary" data-acao="aprovacao">${icon("inbox")}Caixa de aprovação <span class="pill">${prontas}</span></button>
          <button class="btn btn--primary" data-acao="novo">${icon("plus")}Novo prospect</button>
        </div>
      </header>
      ${renderFunil(todos)}
      <div class="toolbar">
        <div class="tabs" role="group" aria-label="Filtro rápido">
          ${aba("todos", "Todos", todos.length)}${aba("quentes", "Quentes", conta(quente))}${aba("hoje", "Ação hoje", conta(acaoHoje))}${aba("perdidos", "Sem resposta", conta((p) => p.etapa === "perdido"))}
        </div>
        <input class="search" id="busca" type="search" placeholder="Buscar nome, @ ou nicho" value="${esc(estado.busca)}" aria-label="Buscar">
        <select class="select" id="origem" aria-label="Origem"><option value="">Origem: todas</option>${opcoesOrigem}</select>
      </div>
      <div class="stage-tabs" role="group" aria-label="Etapas">${d.etapas.map((e) => `<button data-etapa-cel="${e.id}" aria-pressed="${estado.etapaCelular === e.id}">${esc(e.nome)} · ${lista.filter((p) => p.etapa === e.id).length}</button>`).join("")}</div>
      <div class="board" id="board">${d.etapas.map((e) => coluna(e, lista.filter((p) => p.etapa === e.id))).join("")}</div>`;
    const busca = $("#busca");
    busca.addEventListener("input", () => { estado.busca = busca.value; atualizarBoard(); });
    $("#origem").addEventListener("change", (ev) => { estado.origem = ev.target.value; renderKanban(); });
  }

  function coluna(e, lista) {
    lista.sort((a, b) => (a.proximo_em || "9999").localeCompare(b.proximo_em || "9999"));
    const vazio = e.id === "pronta" ? "Raio-X feito e mensagem pronta aparecem aqui" : e.id === "cliente" ? "O primeiro cliente vem aí" : "Ninguém aqui ainda";
    return `<section class="column ${estado.etapaCelular === e.id ? "is-active" : ""}" data-etapa="${e.id}" aria-label="${esc(e.nome)}">
      <header class="column__head"><h2 title="${esc(e.desc)}">${esc(e.nome)}</h2><span class="column__count">${lista.length}</span>
        <button class="icon-btn" data-acao="novo" data-etapa-novo="${e.id}" title="Adicionar em ${esc(e.nome)}" aria-label="Adicionar em ${esc(e.nome)}">${icon("plus")}</button></header>
      <div class="column__list">${lista.length ? lista.map(card).join("") : `<div class="empty">${vazio}</div>`}</div>
    </section>`;
  }

  function card(p) {
    return `<article class="card" draggable="true" data-id="${esc(p.id)}" tabindex="0" aria-label="${esc(p.nome || p.id)}">
      <div class="card__top"><span class="card__name">${esc(p.nome || "@" + p.id)}</span>${quente(p) ? '<span class="hot" title="Lead quente"></span>' : ""}
        <button class="icon-btn" data-menu="${esc(p.id)}" aria-label="Ações de ${esc(p.nome || p.id)}" data-stop>${icon("more")}</button></div>
      <p class="card__niche" title="${esc(p.nicho || "")}">${esc(p.nicho || "Nicho a preencher")}</p>
      <div class="card__foot">${dataChip(p)}${linksDe(p)}</div>
    </article>`;
  }

  function atualizarBoard() {
    const b = $("#board"); if (!b) return;
    const lista = filtrados();
    b.innerHTML = estado.dados.etapas.map((e) => coluna(e, lista.filter((p) => p.etapa === e.id))).join("");
  }

  // ---------- Agenda ----------
  // ---------- Agenda em calendário (estilo Calendário do Mac) ----------
  const HORAS = [8, 19];                         // grade das 8h às 19h
  // Horários do Fundador vêm da API (escritorio/config.json); dias em ISO: 1 = segunda … 7 = domingo
  const slots = () => (estado.dados && estado.dados.agenda_horas) || ["10:00", "14:00"];
  const diasSlot = () => (estado.dados && estado.dados.agenda_dias) || [2, 3, 4, 5];
  const NOMES_DIA = ["DOM", "SEG", "TER", "QUA", "QUI", "SEX", "SÁB"];
  const MESES = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"];
  const TOQUE = { pronta: "Enviar D1", d1_abertura: "D2", d2_follow: "D3", d3_valor: "D7", d7_breakup: "Encerrar", respondeu: "Responder", reuniao_proposta: "Confirmar horário", reuniao_marcada: "Reunião" };
  const isoDia = (d) => d.toLocaleDateString("sv-SE");
  const somaDias = (d, n) => { const x = new Date(d); x.setDate(x.getDate() + n); return x; };
  const inicioSemana = (d) => { const x = new Date(d); x.setHours(12, 0, 0, 0); return somaDias(x, -((x.getDay() + 6) % 7)); };
  if (!estado.agVisao) { estado.agVisao = "semana"; estado.agData = new Date(); }

  function eventosDoDia(iso) {
    const ps = estado.dados.prospects;
    const marcadas = ps.filter((p) => p.reuniao_em && ["reuniao_marcada", "cliente"].includes(p.etapa) && p.reuniao_em.startsWith(iso))
      .map((p) => ({ tipo: "booked", hora: p.reuniao_em.slice(11, 16), titulo: `Reunião · ${p.nome || "@" + p.id}`, id: p.id }));
    const propostos = [];
    for (const p of ps.filter((x) => x.etapa === "reuniao_proposta"))
      for (const h of String(p.horarios_propostos || "").split(",").map((x) => x.trim()).filter((x) => x.startsWith(iso)))
        propostos.push({ tipo: "proposed", hora: h.slice(11, 16), titulo: `Proposto · ${p.nome || "@" + p.id}`, id: p.id });
    const ocupados = new Set([...marcadas, ...propostos].map((e) => e.hora));
    const d = new Date(iso + "T12:00");
    const livres = diasSlot().includes(d.getDay() || 7)
      ? slots().filter((h) => !ocupados.has(h) && new Date(`${iso}T${h}`) > new Date()).map((h) => ({ tipo: "free", hora: h, titulo: "Livre", iso }))
      : [];
    return [...marcadas, ...propostos, ...livres].sort((a, b) => a.hora.localeCompare(b.hora));
  }
  function toquesDoDia(iso) {
    const grupos = {};
    for (const p of estado.dados.prospects.filter((x) => x.proximo_em === iso && !["perdido", "cliente"].includes(x.etapa))) {
      const k = TOQUE[p.etapa] || "Próximo passo"; (grupos[k] = grupos[k] || []).push(p);
    }
    return Object.entries(grupos).map(([k, lista]) => ({ rotulo: `${k} · ${lista.length} ${lista.length > 1 ? "leads" : "lead"}`, ids: lista.map((p) => p.id), iso }));
  }

  function miniMes(base) {
    const ini = inicioSemana(new Date(base.getFullYear(), base.getMonth(), 1, 12));
    const semana = isoDia(inicioSemana(estado.agData));
    let html = `<div class="mini"><b>${MESES[base.getMonth()]} ${base.getFullYear()}</b><div class="mini__grid">${["S", "T", "Q", "Q", "S", "S", "D"].map((x) => `<span class="mini__wd">${x}</span>`).join("")}`;
    for (let i = 0; i < 42; i++) {
      const d = somaDias(ini, i), iso = isoDia(d);
      const naSemana = estado.agVisao !== "mes" && iso >= semana && iso <= isoDia(somaDias(inicioSemana(estado.agData), 6));
      html += `<button class="mini__d ${d.getMonth() !== base.getMonth() ? "is-out" : ""} ${iso === hoje() ? "is-today" : ""} ${naSemana ? "is-week" : ""}" data-ir="${iso}">${d.getDate()}</button>`;
    }
    return html + "</div></div>";
  }

  function blocoEvento(e, col) {
    const [h, m] = e.hora.split(":").map(Number);
    const topo = ((h - HORAS[0]) + m / 60);
    const cls = { booked: "ev--booked", proposed: "ev--proposed", free: "ev--free" }[e.tipo];
    const dados = e.tipo === "free" ? `data-livre="${e.iso}T${e.hora}"` : `data-abrir-ev="${esc(e.id)}"`;
    const rotulo = e.tipo === "free" ? "Livre · marcar" : e.titulo;
    return `<button class="ev ${cls}" style="--top:${topo};--col:${col}" ${dados} title="${esc(e.hora + " · " + rotulo)}"><b>${e.hora}</b> ${esc(rotulo)}</button>`;
  }

  function gradeSemana(dias) {
    const horas = [];
    for (let h = HORAS[0]; h < HORAS[1]; h++) horas.push(h);
    const agora = new Date();
    const cab = dias.map((d) => `<div class="cal__day-head ${isoDia(d) === hoje() ? "is-today" : ""}"><span>${NOMES_DIA[d.getDay()]}</span><b>${d.getDate()}</b></div>`).join("");
    const topo = dias.map((d) => `<div class="cal__allday-cell">${toquesDoDia(isoDia(d)).map((t) => `<button class="ev ev--task" data-toques="${t.ids.join(",")}" data-toques-dia="${t.iso}">${esc(t.rotulo)}</button>`).join("")}</div>`).join("");
    const colunas = dias.map((d, i) => `<div class="cal__col ${[0, 6].includes(d.getDay()) ? "is-weekend" : ""}" style="--col:${i}"></div>`).join("");
    const evs = dias.map((d, i) => eventosDoDia(isoDia(d)).map((e) => blocoEvento(e, i)).join("")).join("");
    const iHoje = dias.findIndex((d) => isoDia(d) === hoje());
    const posAgora = agora.getHours() + agora.getMinutes() / 60 - HORAS[0];
    const linhaAgora = iHoje >= 0 && posAgora >= 0 && posAgora <= HORAS[1] - HORAS[0] ? `<div class="cal__now" style="--top:${posAgora};--col:${iHoje}"></div>` : "";
    return `<div class="cal" style="--dias:${dias.length}">
      <div class="cal__head"><div class="cal__gutter"></div>${cab}</div>
      <div class="cal__allday"><div class="cal__gutter"><span>régua</span></div>${topo}</div>
      <div class="cal__scroll"><div class="cal__body">
        <div class="cal__hours">${horas.map((h) => `<div class="cal__hour"><span>${String(h).padStart(2, "0")}:00</span></div>`).join("")}</div>
        <div class="cal__cols">${colunas}${horas.map((h, i) => `<div class="cal__line" style="--top:${i}"></div>`).join("")}${evs}${linhaAgora}</div>
      </div></div></div>`;
  }

  function gradeMes(base) {
    const ini = inicioSemana(new Date(base.getFullYear(), base.getMonth(), 1, 12));
    let html = `<div class="month"><div class="month__head">${["SEG", "TER", "QUA", "QUI", "SEX", "SÁB", "DOM"].map((d) => `<span>${d}</span>`).join("")}</div><div class="month__grid">`;
    for (let i = 0; i < 42; i++) {
      const d = somaDias(ini, i), iso = isoDia(d);
      const evs = eventosDoDia(iso), livres = evs.filter((e) => e.tipo === "free").map((e) => e.hora.slice(0, 2) + "h");
      const itens = [
        ...toquesDoDia(iso).map((t) => `<span class="ev ev--task">${esc(t.rotulo)}</span>`),
        ...evs.filter((e) => e.tipo !== "free").map((e) => `<span class="ev ${e.tipo === "booked" ? "ev--booked" : "ev--proposed"}">${e.hora} · ${esc(e.titulo.split(" · ")[1] || e.titulo)}</span>`),
        ...(livres.length ? [`<span class="ev ev--free">${livres.join(" e ")} ${livres.length > 1 ? "livres" : "livre"}</span>`] : [])
      ];
      html += `<button class="month__cell ${d.getMonth() !== base.getMonth() ? "is-out" : ""} ${[0, 6].includes(d.getDay()) ? "is-weekend" : ""} ${iso === hoje() ? "is-today" : ""}" data-ir="${iso}" data-ir-visao="semana">
        <b class="month__date">${d.getDate()}</b><span class="month__evs">${itens.slice(0, 4).join("")}${itens.length > 4 ? `<span class="month__more">+${itens.length - 4}</span>` : ""}</span></button>`;
    }
    return html + "</div></div>";
  }

  function renderAgenda() {
    const v = estado.agVisao, d = estado.agData;
    let titulo, apoio, corpo;
    if (v === "mes") {
      titulo = `${MESES[d.getMonth()]} ${d.getFullYear()}`;
      apoio = `Hoje é ${new Date().toLocaleDateString("pt-BR", { weekday: "long", day: "2-digit", month: "2-digit" })} · clique num dia para ver a semana`;
      corpo = gradeMes(d);
    } else {
      const dias = v === "dia" ? [new Date(d)] : Array.from({ length: 7 }, (_, i) => somaDias(inicioSemana(d), i));
      const a = dias[0], b = dias[dias.length - 1];
      titulo = a.getMonth() === b.getMonth() ? `${MESES[a.getMonth()]} ${a.getFullYear()}` : `${MESES[a.getMonth()].slice(0, 3)} – ${MESES[b.getMonth()].slice(0, 3)} ${b.getFullYear()}`;
      apoio = v === "dia" ? a.toLocaleDateString("pt-BR", { weekday: "long", day: "2-digit", month: "long" }) : `Semana de ${ddmm(isoDia(a))} a ${ddmm(isoDia(b))} · seus horários: terça a sexta, 10h e 14h`;
      corpo = gradeSemana(dias);
    }
    const seg = (id, r) => `<button data-ag-visao="${id}" aria-pressed="${v === id}">${r}</button>`;
    $("#main").innerHTML = `
      <header class="page-head">
        <div><h1>${titulo}</h1><p>${esc(apoio)}</p></div>
        <div class="actions">
          <span class="live" id="live"><i></i>ao vivo</span>
          <button class="btn btn--secondary icon-only" data-ag-mover="-1" aria-label="Anterior">‹</button>
          <button class="btn btn--secondary" data-ag-hoje>Hoje</button>
          <button class="btn btn--secondary icon-only" data-ag-mover="1" aria-label="Próximo">›</button>
          <div class="segmented">${seg("dia", "Dia")}${seg("semana", "Semana")}${seg("mes", "Mês")}</div>
          <button class="btn btn--primary" data-marcar>${icon("plus")}Marcar reunião</button>
        </div>
      </header>
      <div class="agenda-layout">
        <aside class="agenda-side">${miniMes(d)}
          <div class="legend"><span class="eyebrow">Legenda</span>
            <span><i class="ev--booked"></i>Reunião marcada</span><span><i class="ev--proposed"></i>Horário proposto</span>
            <span><i class="ev--free"></i>Seu horário livre</span><span><i class="ev--task"></i>Toques da régua do dia</span></div>
        </aside>
        <section class="agenda-main">${corpo}</section>
      </div>`;
    const sc = $(".cal__scroll"); if (sc) sc.scrollTop = Math.max(0, (9 - HORAS[0]) * sc.querySelector(".cal__hour").offsetHeight);
  }

  function abrirMarcar(quando = "") {
    const livres = [];
    for (let i = 0; i < 21 && livres.length < 16; i++) for (const e of eventosDoDia(isoDia(somaDias(new Date(), i)))) if (e.tipo === "free") livres.push(`${e.iso}T${e.hora}`);
    if (quando && !livres.includes(quando)) livres.unshift(quando);
    const ordem = ["reuniao_proposta", "respondeu", "d7_breakup", "d3_valor", "d2_follow", "d1_abertura", "pronta"];
    const leads = estado.dados.prospects.filter((p) => ordem.includes(p.etapa)).sort((a, b) => ordem.indexOf(a.etapa) - ordem.indexOf(b.etapa));
    const rotuloHora = (x) => new Date(x).toLocaleString("pt-BR", { weekday: "short", day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" });
    $("#layer").innerHTML = `<div class="overlay" data-fechar></div>
      <div class="modal" role="dialog" aria-modal="true" aria-label="Marcar reunião">
        <div class="modal__title"><h2>Marcar reunião</h2><button class="icon-btn" data-fechar aria-label="Fechar">${icon("close")}</button></div>
        <p class="support">Google Meet, 30 minutos. O card vai para "Reunião marcada" e aparece na agenda; o link você manda pelo WhatsApp no dia.</p>
        <form id="marcar" class="block">
          ${escolha("quando", "Horário", livres.map((x) => [x, rotuloHora(x)]), quando || livres[0])}
          ${escolha("lead", "Com quem", leads.map((p) => [p.id, `${p.nome || "@" + p.id} · ${nomeEtapa(p.etapa)}`]), leads[0] && leads[0].id)}
          <div class="modal__foot"><button type="button" class="btn btn--secondary" data-fechar>Cancelar</button><button class="btn btn--primary" type="submit">Marcar</button></div>
        </form></div>`;
    $("#marcar").addEventListener("submit", async (ev) => {
      ev.preventDefault();
      const f = Object.fromEntries(new FormData(ev.target).entries());
      if (!f.lead || !f.quando) return toast("Escolha o horário e a pessoa", true);
      const ok = await salvar(f.lead, { etapa: "reuniao_marcada", campos: { reuniao_em: f.quando, proximo_em: f.quando.slice(0, 10), proximo_passo: `Reunião às ${f.quando.slice(11, 16)} · mandar o link do Meet no WhatsApp` } }, "Reunião marcada");
      if (ok) $("#layer").innerHTML = "";
    });
  }

  function abrirToques(ids, iso) {
    const ps = ids.map((id) => estado.dados.prospects.find((p) => p.id === id)).filter(Boolean);
    $("#layer").innerHTML = `<div class="overlay" data-fechar></div>
      <div class="modal" role="dialog" aria-modal="true" aria-label="Toques do dia">
        <div class="modal__title"><h2>Toques de ${ddmm(iso)}</h2><button class="icon-btn" data-fechar aria-label="Fechar">${icon("close")}</button></div>
        ${ps.map((p) => `<button class="row-link" data-abrir="${esc(p.id)}"><b>${esc(p.nome || "@" + p.id)}</b><span>${esc(nomeEtapa(p.etapa))} · ${esc(p.proximo_passo || "")}</span></button>`).join("")}
      </div>`;
    $(".modal").addEventListener("click", (ev) => { const a = ev.target.closest("[data-abrir]"); if (a) abrirFicha(a.dataset.abrir); });
  }

  document.addEventListener("click", (ev) => {
    if (estado.view !== "agenda") return;
    const t = ev.target.closest("[data-ag-visao],[data-ag-mover],[data-ag-hoje],[data-ir],[data-marcar],[data-livre],[data-abrir-ev],[data-toques]");
    if (!t) return;
    if (t.dataset.agVisao) { estado.agVisao = t.dataset.agVisao; }
    else if (t.dataset.agMover) { const n = Number(t.dataset.agMover); const d = new Date(estado.agData);
      if (estado.agVisao === "mes") d.setMonth(d.getMonth() + n, 1); else d.setDate(d.getDate() + n * (estado.agVisao === "dia" ? 1 : 7)); estado.agData = d; }
    else if (t.hasAttribute("data-ag-hoje")) { estado.agData = new Date(); }
    else if (t.dataset.ir) { estado.agData = new Date(t.dataset.ir + "T12:00"); if (t.dataset.irVisao) estado.agVisao = t.dataset.irVisao; }
    else if (t.hasAttribute("data-marcar")) { return abrirMarcar(); }
    else if (t.dataset.livre) { return abrirMarcar(t.dataset.livre); }
    else if (t.dataset.abrirEv) { return abrirFicha(t.dataset.abrirEv); }
    else if (t.dataset.toques) { return abrirToques(t.dataset.toques.split(","), t.dataset.toquesDia); }
    renderAgenda();
  });

  function render() {
    renderNav();
    if (!estado.dados) return;
    estado.view === "agenda" ? renderAgenda() : renderKanban();
    $("#fab").hidden = estado.view === "agenda";
    document.body.dataset.view = estado.view;
  }

  // ---------- Menu ⋯ ----------
  function fecharMenu() { document.querySelectorAll(".menu").forEach((m) => m.remove()); }
  function abrirMenu(botao, id) {
    fecharMenu();
    const p = estado.dados.prospects.find((x) => x.id === id); if (!p) return;
    const m = document.createElement("div"); m.className = "menu"; m.setAttribute("role", "menu");
    m.innerHTML = `
      <button data-m="editar">Editar</button>
      <button data-m="mover" aria-expanded="false">Mover para<span class="hint">›</span></button>
      <button data-m="quente">${quente(p) ? "Tirar de quente" : "Marcar como quente"}</button>
      ${p.mensagem ? '<button data-m="copiar">Copiar mensagem</button>' : ""}
      <a href="${esc(igURL(p))}" target="_blank" rel="noopener noreferrer">Abrir no Instagram<span class="hint">↗</span></a>
      <hr><button data-m="arquivar" class="danger">Arquivar</button>`;
    document.body.append(m);
    const r = botao.getBoundingClientRect();
    m.style.top = `${Math.min(r.bottom + 4, innerHeight - m.offsetHeight - 8)}px`;
    m.style.left = `${Math.min(r.left, innerWidth - m.offsetWidth - 8)}px`;
    m.addEventListener("click", async (ev) => {
      const b = ev.target.closest("[data-m]"); if (!b) return;
      const acao = b.dataset.m;
      if (acao === "editar") { fecharMenu(); abrirFicha(id); }
      else if (acao === "mover") { abrirSubmenu(m, b, p); return; }
      else if (acao === "quente") { fecharMenu(); await salvar(id, { campos: { temperatura: quente(p) ? "morno" : "quente" } }, "Temperatura atualizada"); }
      else if (acao === "copiar") { fecharMenu(); await navigator.clipboard.writeText(p.mensagem); toast("Mensagem copiada"); }
      else if (acao === "arquivar") { fecharMenu(); await arquivar(p); }
    });
  }
  function abrirSubmenu(menu, botao, p) {
    document.querySelectorAll(".menu--sub").forEach((m) => m.remove());
    botao.setAttribute("aria-expanded", "true");
    const s = document.createElement("div"); s.className = "menu menu--sub"; s.setAttribute("role", "menu");
    s.innerHTML = estado.dados.etapas.map((e) => `<button data-mv="${e.id}" class="${e.id === p.etapa ? "is-current" : ""}">${esc(e.nome)}</button>`).join("");
    document.body.append(s);
    const r = botao.getBoundingClientRect();
    const esquerda = r.right + 4 + s.offsetWidth > innerWidth ? r.left - s.offsetWidth - 4 : r.right + 4;
    s.style.top = `${Math.min(r.top, innerHeight - s.offsetHeight - 8)}px`; s.style.left = `${Math.max(8, esquerda)}px`;
    s.addEventListener("click", async (ev) => {
      const b = ev.target.closest("[data-mv]"); if (!b) return;
      fecharMenu(); await mover(p.id, b.dataset.mv);
    });
  }

  // ---------- Gravação ----------
  async function salvar(id, mudancas, ok = "Salvo · o time já vê a mudança") {
    try {
      const r = await api("PATCH", `/api/crm/prospects/${encodeURIComponent(id)}`, mudancas);
      const i = estado.dados.prospects.findIndex((p) => p.id === id);
      if (i >= 0) estado.dados.prospects[i] = r.prospect;
      toast(ok); render();
      return r.prospect;
    } catch (e) { toast(e.message, true); return null; }
  }
  async function mover(id, etapa) {
    const p = estado.dados.prospects.find((x) => x.id === id);
    if (!p || p.etapa === etapa) return;
    const nome = nomeEtapa(etapa);
    const novo = await salvar(id, { etapa }, `Movido para ${nome}`);
    if (novo && CADENCIA.includes(etapa) && novo.proximo_em) toast(`Próximo toque: ${ddmm(novo.proximo_em)} · ${novo.proximo_passo}`);
    if (novo && etapa === "respondeu") toast("Régua parada: agora é responder e propor reunião");
  }
  async function arquivar(p) {
    if (!confirm(`Arquivar ${p.nome || "@" + p.id}? Ele vai para "Sem resposta / perdido" e continua no histórico.`)) return;
    await salvar(p.id, { etapa: "perdido", motivo: "Arquivado pelo Fundador" }, "Arquivado");
    fecharCamada();
  }

  // ---------- Camadas (gaveta e modal) ----------
  function fecharCamada() {
    if (estado.sujo && !confirm("Descartar as alterações não salvas?")) return false;
    $("#layer").innerHTML = ""; estado.aberto = null; estado.sujo = false; return true;
  }
  const opcoes = (lista, atual) => lista.map(([v, r]) => `<option value="${esc(v)}" ${String(atual ?? "") === String(v) ? "selected" : ""}>${esc(r)}</option>`).join("");
  const campo = (nome, rot, valor, tipo = "text", extra = "") => `<div class="field"><label for="f-${nome}">${rot}</label><input id="f-${nome}" name="${nome}" type="${tipo}" value="${esc(valor ?? "")}" ${extra}></div>`;
  const escolha = (nome, rot, lista, atual) => `<div class="field"><label for="f-${nome}">${rot}</label><select id="f-${nome}" name="${nome}">${opcoes(lista, atual)}</select></div>`;

  function abrirFicha(id, aba = "dados") {
    const p = estado.dados.prospects.find((x) => x.id === id); if (!p) return;
    estado.aberto = id; estado.sujo = false;
    const d = estado.dados;
    const idx = ORDEM.indexOf(p.etapa);  // perdido fica fora da barra
    const barras = ORDEM.map((_, i) => `<span class="${p.etapa !== "perdido" && i <= idx ? "on" : ""}"></span>`).join("");
    const nHist = (p.historico || []).length;
    const tab = (t, r) => `<button data-tab="${t}" aria-pressed="${aba === t}">${r}</button>`;
    let corpo = "";
    if (aba === "dados") {
      corpo = `<form id="ficha" class="block" autocomplete="off">
        ${escolha("etapa", "Etapa", d.etapas.map((e) => [e.id, e.nome]), p.etapa)}
        <div class="row">${campo("nome", "Nome", p.nome)}${campo("whatsapp", "WhatsApp", p.whatsapp, "tel", 'placeholder="+55 11 9…"')}</div>
        ${campo("nicho", "Nicho", p.nicho)}
        <div class="row">${escolha("origem", "Origem", d.origens.map((o) => [o, o]), p.origem || "Instagram")}${campo("site", "Site ou link da bio", p.site, "url", 'placeholder="https://"')}</div>
        ${campo("threads", "Threads", p.threads, "text", 'placeholder="@perfil"')}
        <div class="row">${campo("proximo_passo", "Próximo passo", p.proximo_passo)}${campo("proximo_em", "Data", p.proximo_em, "date")}</div>
        <div class="row">${escolha("responsavel", "Responsável", d.responsaveis.map((r) => [r.id, r.nome]), p.responsavel)}${escolha("temperatura", "Temperatura", [["", "Automática pela etapa"], ["quente", "Quente"], ["morno", "Morno"], ["frio", "Frio"]], p.temperatura || "")}</div>
        <div class="field"><label for="f-nota">Adicionar nota</label><textarea id="f-nota" name="nota" placeholder="Escreva uma nota para o time…"></textarea></div>
      </form>`;
    } else if (aba === "mensagens") {
      corpo = `
        ${p.diagnostico ? `<div class="block"><span class="eyebrow">Diagnóstico</span><div class="quote">${esc(p.diagnostico)}</div></div>` : ""}
        ${p.angulo ? `<div class="block"><span class="eyebrow">Ângulo da mensagem</span><div class="quote">${esc(p.angulo)}</div></div>` : ""}
        <form id="ficha" class="block"><div class="field"><div class="copy-row"><label for="f-mensagem">${p.etapa === "pronta" ? "Mensagem pronta (esperando seu ok)" : "Mensagem"}</label>
          ${p.mensagem ? `<button type="button" class="btn btn--ghost" data-copiar>${icon("copy")}Copiar</button>` : ""}</div>
          <textarea id="f-mensagem" name="mensagem" placeholder="Ainda sem mensagem">${esc(p.mensagem || "")}</textarea>
          <small>Sempre "você", "seu" e "sua". O envio continua pela caixa de aprovação, com o seu ok no chat da rotina.</small></div></form>`;
    } else {
      corpo = `<ul class="timeline">${[...(p.historico || [])].reverse().map((h) => `<li><div><time>${quando(h.quando)} · ${esc(nomeEtapa(h.etapa))} · ${esc(NOMES_POR[h.por] || NOME_LEGADO[h.por] || h.por)}</time>${esc(h.texto)}</div></li>`).join("")}</ul>`;
    }
    $("#layer").innerHTML = `<div class="overlay" data-fechar></div>
      <aside class="drawer" role="dialog" aria-modal="true" aria-label="Ficha de ${esc(p.nome || p.id)}">
        <div class="drawer__head">
          <div class="drawer__title"><h2>${esc(p.nome || "@" + p.id)}</h2>${quente(p) ? '<span class="hot" title="Lead quente"></span>' : ""}
            <button class="icon-btn" data-menu="${esc(p.id)}" aria-label="Ações">${icon("more")}</button>
            <button class="icon-btn" data-fechar aria-label="Fechar">${icon("close")}</button></div>
          <div class="drawer__sub">@${esc(p.id)}${p.seguidores ? ` · ${esc(p.seguidores)} seguidores` : ""}${linksDe(p)}</div>
          <div class="stages" title="${esc((d.etapas.find((e) => e.id === p.etapa) || {}).nome || "")}">${barras}</div>
          <div class="tabs" role="tablist">${tab("dados", "Dados")}${tab("mensagens", "Mensagens")}${tab("historico", `Histórico · ${nHist}`)}</div>
        </div>
        <div class="drawer__body">${corpo}</div>
        <div class="drawer__foot">
          <button class="btn btn--danger" data-arquivar>Arquivar</button><span class="spacer"></span>
          ${aba === "historico" ? "" : '<button class="btn btn--secondary" data-fechar>Cancelar</button><button class="btn btn--primary" data-salvar>Salvar</button>'}
        </div>
      </aside>`;
    const form = $("#ficha");
    if (form) form.addEventListener("input", () => { estado.sujo = true; });
    $(".drawer").addEventListener("click", async (ev) => {
      const t = ev.target.closest("[data-tab]");
      if (t) { if (!estado.sujo || confirm("Descartar as alterações não salvas?")) abrirFicha(id, t.dataset.tab); return; }
      if (ev.target.closest("[data-copiar]")) { await navigator.clipboard.writeText(p.mensagem || ""); toast("Mensagem copiada"); return; }
      if (ev.target.closest("[data-arquivar]")) { estado.sujo = false; await arquivar(p); return; }
      if (ev.target.closest("[data-salvar]")) { await salvarFicha(p, aba); }
    });
  }

  async function salvarFicha(p, aba) {
    const f = new FormData($("#ficha"));
    const campos = {}; let etapa = null; let nota = "";
    for (const [k, v0] of f.entries()) {
      const v = String(v0).trim();
      if (k === "etapa") { if (v !== p.etapa) etapa = v; continue; }
      if (k === "nota") { nota = v; continue; }
      if (k === "cliente") { if (!!v !== !!p.cliente) campos.cliente = !!v; continue; }
      if (v !== String(p[k] ?? "")) campos[k] = v;
    }
    if (!Object.keys(campos).length && !etapa && !nota) { toast("Nada mudou"); return; }
    const mud = { campos }; if (etapa) mud.etapa = etapa; if (nota) mud.nota = nota;
    const novo = await salvar(p.id, mud);
    if (novo) { estado.sujo = false; abrirFicha(p.id, aba); }
  }

  function abrirNovo(etapa = "pronta") {
    const d = estado.dados;
    $("#layer").innerHTML = `<div class="overlay" data-fechar></div>
      <div class="modal" role="dialog" aria-modal="true" aria-label="Novo prospect">
        <div class="modal__title"><h2>Novo prospect</h2><button class="icon-btn" data-fechar aria-label="Fechar">${icon("close")}</button></div>
        <p class="support">Comece pelo @. A Camila completa o diagnóstico e escreve a mensagem na próxima rodada.</p>
        <form id="novo" class="block" autocomplete="off">
          ${campo("arroba", "@ do Instagram", "", "text", 'placeholder="@perfil" required')}
          <div class="row">${campo("nome", "Nome", "", "text", 'placeholder="Nome da pessoa"')}${campo("whatsapp", "WhatsApp (opcional)", "", "tel", 'placeholder="+55"')}</div>
          ${campo("nicho", "Nicho", "", "text", 'placeholder="Ex.: formação de confeiteiras"')}
          ${escolha("origem", "De onde veio", d.origens.map((o) => [o, o]), "Instagram")}
          <div class="row">${escolha("etapa", "Etapa", d.etapas.map((e) => [e.id, e.nome]), etapa)}${escolha("responsavel", "Responsável", d.responsaveis.map((r) => [r.id, r.nome]), etapa === "pronta" ? "sdr" : "cro")}</div>
          <div class="modal__foot"><button type="button" class="btn btn--secondary" data-fechar>Cancelar</button><button class="btn btn--primary" type="submit">Adicionar</button></div>
        </form>
      </div>`;
    $("#f-arroba").focus();
    $("#novo").addEventListener("submit", async (ev) => {
      ev.preventDefault();
      const corpo = Object.fromEntries(new FormData(ev.target).entries());
      try {
        const r = await api("POST", "/api/crm/prospects", corpo);
        estado.dados.prospects.push(r.prospect);
        $("#layer").innerHTML = ""; toast(`${r.prospect.nome || "@" + r.prospect.id} entrou no CRM`); render();
      } catch (e) { toast(e.message, true); }
    });
  }

  function abrirAprovacao() {
    const prontas = estado.dados.prospects.filter((p) => p.etapa === "pronta");
    $("#layer").innerHTML = `<div class="overlay" data-fechar></div>
      <div class="modal" role="dialog" aria-modal="true" aria-label="Caixa de aprovação">
        <div class="modal__title"><h2>Caixa de aprovação</h2><button class="icon-btn" data-fechar aria-label="Fechar">${icon("close")}</button></div>
        <p class="support">Para enviar, responda "aprovado 1, 2…" no chat da rotina de abertura (8h) ou de fechamento (18h30). Aqui você revisa e copia.</p>
        ${prontas.length ? prontas.map((p, i) => `<div class="block"><span class="eyebrow">${i + 1} · ${esc(p.nome || "@" + p.id)} · ${esc(p.angulo || "")}</span><div class="quote">${esc(p.mensagem || "Sem mensagem")}</div>
          <div class="actions"><button class="btn btn--ghost" data-abrir="${esc(p.id)}">Abrir ficha</button>${p.mensagem ? `<button class="btn btn--ghost" data-copiar-id="${esc(p.id)}">${icon("copy")}Copiar</button>` : ""}</div></div>`).join("")
          : '<div class="empty">Nenhuma mensagem esperando o seu ok.</div>'}
      </div>`;
    $(".modal").addEventListener("click", async (ev) => {
      const a = ev.target.closest("[data-abrir]"); if (a) { abrirFicha(a.dataset.abrir); return; }
      const c = ev.target.closest("[data-copiar-id]");
      if (c) { const p = prontas.find((x) => x.id === c.dataset.copiarId); await navigator.clipboard.writeText(p.mensagem); toast("Mensagem copiada"); }
    });
  }

  // ---------- Eventos ----------
  document.addEventListener("click", (ev) => {
    const menuBtn = ev.target.closest("[data-menu]");
    if (menuBtn) { ev.stopPropagation(); abrirMenu(menuBtn, menuBtn.dataset.menu); return; }
    if (!ev.target.closest(".menu")) fecharMenu();
    if (ev.target.closest("[data-fechar]")) { fecharCamada(); return; }
    const acao = ev.target.closest("[data-acao]");
    if (acao) { if (acao.dataset.acao === "novo") abrirNovo(acao.dataset.etapaNovo || "pronta"); else abrirAprovacao(); return; }
    const ab = ev.target.closest("[data-aba]"); if (ab) { estado.aba = ab.dataset.aba; renderKanban(); return; }
    const pe = ev.target.closest("[data-periodo]"); if (pe) { estado.periodo = pe.dataset.periodo; renderKanban(); return; }
    const ec = ev.target.closest("[data-etapa-cel]"); if (ec) { estado.etapaCelular = ec.dataset.etapaCel; renderKanban(); return; }
    if (ev.target.closest("[data-stop]")) return;
    const c = ev.target.closest(".card"); if (c) abrirFicha(c.dataset.id);
  });
  document.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape") { if (document.querySelector(".menu")) fecharMenu(); else if ($("#layer").innerHTML) fecharCamada(); }
    if (ev.key === "Enter" && ev.target.classList && ev.target.classList.contains("card")) abrirFicha(ev.target.dataset.id);
  });
  $("#fab").innerHTML = icon("plus");
  $("#fab").addEventListener("click", () => abrirNovo(estado.etapaCelular === "pronta" || !estado.etapaCelular ? "pronta" : estado.etapaCelular));
  addEventListener("hashchange", () => { estado.view = location.hash === "#agenda" ? "agenda" : "kanban"; render(); });

  // Arrastar entre colunas
  document.addEventListener("dragstart", (ev) => {
    const c = ev.target.closest && ev.target.closest(".card"); if (!c) return;
    estado.arrastando = c.dataset.id; c.classList.add("is-dragging");
    ev.dataTransfer.effectAllowed = "move"; ev.dataTransfer.setData("text/plain", c.dataset.id);
  });
  document.addEventListener("dragend", (ev) => {
    const c = ev.target.closest && ev.target.closest(".card"); if (c) c.classList.remove("is-dragging");
    estado.arrastando = null; document.querySelectorAll(".column.is-over").forEach((x) => x.classList.remove("is-over"));
  });
  document.addEventListener("dragover", (ev) => {
    const col = ev.target.closest && ev.target.closest(".column"); if (!col || !estado.arrastando) return;
    ev.preventDefault(); document.querySelectorAll(".column.is-over").forEach((x) => x !== col && x.classList.remove("is-over")); col.classList.add("is-over");
  });
  document.addEventListener("drop", async (ev) => {
    const col = ev.target.closest && ev.target.closest(".column"); if (!col || !estado.arrastando) return;
    ev.preventDefault(); const id = estado.arrastando; estado.arrastando = null;
    col.classList.remove("is-over"); await mover(id, col.dataset.etapa);
  });

  // ---------- Dados ao vivo ----------
  async function buscar(primeira = false) {
    try {
      const novo = await api("GET", "/api/crm");
      const mudou = !estado.dados || JSON.stringify(novo.prospects) !== JSON.stringify(estado.dados.prospects);
      estado.dados = novo;
      const ocupado = estado.arrastando || document.querySelector(".menu") || $("#layer").innerHTML || document.activeElement === $("#busca");
      if (primeira || (mudou && !ocupado)) render();
      const l = $("#live"); if (l) { l.classList.remove("is-off"); l.lastChild.textContent = "ao vivo"; }
    } catch {
      const l = $("#live"); if (l) { l.classList.add("is-off"); l.lastChild.textContent = "sem conexão"; }
    }
  }
  renderNav();
  buscar(true);
  setInterval(buscar, 5000);
})();
