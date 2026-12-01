/* Escritório virtual · LM Digital Framework
   Mapa ao vivo (pixel art) + visão em salas + Precisa de você + Hoje no escritório + ficha do agente. */
(() => {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const ICON = {
    grid: '<rect x="4" y="4" width="6" height="6" rx="1"/><rect x="14" y="4" width="6" height="6" rx="1"/><rect x="4" y="14" width="6" height="6" rx="1"/><rect x="14" y="14" width="6" height="6" rx="1"/>',
    kanban: '<rect x="3" y="4" width="5" height="16" rx="1"/><rect x="10" y="4" width="5" height="11" rx="1"/><rect x="17" y="4" width="4" height="7" rx="1"/>',
    calendar: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 10h18"/>',
    arrow: '<path d="M5 12h14"/><path d="m13 6 6 6-6 6"/>',
    close: '<path d="M18 6 6 18M6 6l12 12"/>'
  };
  const icon = (n) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICON[n]}</svg>`;
  const SIT = { trabalhando: "Trabalhando", ocioso: "Ocioso", travado: "Travado" };
  const haQuanto = (iso) => {
    if (!iso) return "sem registro";
    const s = (Date.now() - new Date(iso).getTime()) / 1000;
    if (s < 60) return "agora"; if (s < 3600) return `há ${Math.floor(s / 60)} min`; if (s < 86400) return `há ${Math.floor(s / 3600)} h`;
    return `há ${Math.floor(s / 86400)} d`;
  };
  const horaCurta = (iso) => new Date(iso).toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" });
  const diaHora = (iso) => { const d = new Date(iso); const hoje = new Date().toDateString() === d.toDateString(); return `${hoje ? "Hoje" : d.toLocaleDateString("pt-BR", { day: "2-digit", month: "2-digit" })} ${horaCurta(iso)}`; };
  let dados = null, visao = "mapa";
  // Só troca o HTML quando o conteúdo muda (o painel atualiza a cada 3 s sem atrapalhar o clique)
  const pinta = (el, html) => { if (el._html !== html) { el._html = html; el.innerHTML = html; } };
  try { visao = localStorage.getItem("escritorio-visao") || "mapa"; } catch {}

  // ---------- Menu ----------
  $("#nav").innerHTML = `<a href="/" aria-current="page">${icon("grid")}Escritório</a><a href="/crm">${icon("kanban")}Prospecção</a><a href="/crm#agenda">${icon("calendar")}Agenda</a>`;

  // ---------- Painéis ----------
  function renderStats(d) {
    const n = (s) => d.agentes.filter((a) => a.situacao === s).length;
    const trab = d.agentes.filter((a) => a.situacao === "trabalhando").map((a) => a.nome.split(" ")[0]);
    const feitas = d.rotinas_hoje.filter((r) => r.situacao === "feita").length;
    const ciclo = d.ciclos[0];
    const stat = (cls, rot, val, extra) => `<div class="stat ${cls}"><div class="stat__label">${rot}</div><div class="stat__value"><b>${val}</b>${extra ? `<span>${esc(extra)}</span>` : ""}</div></div>`;
    pinta($("#stats"), 
      stat("is-working", "Trabalhando agora", trab.length, trab.join(", ")) +
      stat("", "Ociosos", n("ocioso"), "") +
      stat(n("travado") ? "is-stuck" : "", "Travados", n("travado"), "") +
      stat("", "Rotinas de hoje", `${feitas} de ${d.rotinas_hoje.length}`, ciclo ? `+ ciclos a cada ${ciclo.a_cada} min` : "feitas"));
  }

  function renderPrecisa(d) {
    const caixa = d.precisa.find((p) => p.link === "/crm" && /ok/.test(p.titulo));
    $("#btnCaixa").textContent = `Caixa de aprovação · ${caixa ? caixa.n : 0}`;
    pinta($("#precisa"),  d.precisa.length ? d.precisa.map((p) => {
      const tag = p.link ? "a" : "div";
      return `<${tag} class="action" ${p.link ? `href="${esc(p.link)}"` : ""}><span class="action__n">${p.n}</span>
        <span class="action__txt"><b>${esc(p.titulo)}</b>${p.detalhe ? `<span title="${esc(p.detalhe)}">${esc(p.detalhe)}</span>` : ""}</span>${p.link ? icon("arrow") : ""}</${tag}>`;
    }).join("") : '<div class="empty-ok">Nada parado esperando você. 🎉</div>');
  }

  function renderRotinas(d) {
    const rot = { feita: "feito", agora: "rodando agora", proxima: "", sem_registro: "sem registro no ponto" };
    pinta($("#rotinas"),  d.rotinas_hoje.length ? d.rotinas_hoje.map((r) => `<li class="routine ${r.situacao}"><time>${r.hora}</time><i></i>
      <div><b>${esc(r.nome)}</b><span>${esc(r.quem)}${rot[r.situacao] ? ` · ${rot[r.situacao]}` : ""}</span></div></li>`).join("")
      : '<li class="empty-ok">Nenhuma rotina com horário fixo hoje.</li>');
    pinta($("#ciclos"),  d.ciclos.map((c) => `Também roda: <b>${esc(c.nome.split(" (")[0])}</b> a cada ${c.a_cada} min, das ${c.janela}, com ${esc(c.quem)} · ${c.ativo ? "<b>ativo agora</b>" : "fora do horário"} · ${c.registros_hoje} registro(s) no ponto hoje`).join("<br>"));
  }

  function deskHTML(a) {
    return `<button class="desk ${a.situacao}" data-agente="${esc(a.id)}">
      <span class="desk__top"><span class="desk__avatar">${esc(a.iniciais)}</span><span class="desk__name"><b>${esc(a.nome.split(" ")[0])}</b><span>${esc(a.cargo)}</span></span></span>
      <span class="status ${a.situacao}">${SIT[a.situacao]}</span>
      <span class="desk__task">${esc(a.situacao === "ocioso" ? (a.tarefa ? `Última: ${a.tarefa}` : "Sem registro no ponto ainda") : a.tarefa || "Sem descrição")}</span></button>`;
  }
  function renderSalas(d) {
    const areas = [...new Set(d.agentes.map((a) => a.area))];
    pinta($("#salas"),  areas.map((ar) => {
      const ag = d.agentes.filter((a) => a.area === ar), vagas = d.vagas[ar] || [];
      return `<section class="room"><div class="room__head"><b>${esc(ar)}</b><span>${ag.length} ${ag.length > 1 ? "pessoas" : "pessoa"}${vagas.length ? ` · ${vagas.length} ${vagas.length > 1 ? "vagas" : "vaga"}` : ""}</span></div>
        <div class="room__desks">${ag.map(deskHTML).join("")}${vagas.map((v) => `<div class="desk desk--open"><b class="desk__name">${esc(v)}</b><span class="desk__task">Vaga · ativar quando houver trabalho</span></div>`).join("")}</div></section>`;
    }).join(""));
  }

  // ---------- Ficha do agente ----------
  function abrirAgente(id) {
    const a = dados && dados.agentes.find((x) => x.id === id); if (!a) return;
    const rot = dados.rotinas_hoje.filter((r) => r.ids.includes(a.id));
    const ciclos = dados.ciclos.filter((c) => c.quem.includes(a.nome.split(" ")[0]));
    const evs = dados.eventos.filter((e) => e.agente === a.id).slice(0, 6);
    const verbo = { entrar: "Começou", sair: "Terminou", travado: "Travou" };
    $("#layer").innerHTML = `<div class="overlay" data-fechar></div>
      <aside class="drawer" role="dialog" aria-modal="true" aria-label="Ficha de ${esc(a.nome)}">
        <div class="drawer__head">
          <div class="agent-head ${a.situacao}"><span class="desk__avatar">${esc(a.iniciais)}</span>
            <div><h2>${esc(a.nome)}</h2><p>${esc(a.cargo_longo)} · ${esc(a.area)} · reporta a ${esc(a.reporta_a)}</p></div>
            <button class="icon-btn" data-fechar aria-label="Fechar">${icon("close")}</button></div>
          <span class="status ${a.situacao}">${SIT[a.situacao]}${a.desde ? ` · ${haQuanto(a.desde)}` : ""}</span>
        </div>
        <div class="drawer__body">
          <div class="now-box"><span class="eyebrow">${a.situacao === "ocioso" ? "Último trabalho" : "Agora"}</span><b>${esc(a.tarefa || "Sem registro no ponto ainda")}</b></div>
          <div class="block"><span class="eyebrow">O que entrega</span><p class="text-small">${esc(a.entrega)}</p></div>
          <div class="block"><span class="eyebrow">Rotinas de hoje</span>
            <ol class="routines">${rot.length ? rot.map((r) => `<li class="routine ${r.situacao}"><time>${r.hora}</time><i></i><div><b>${esc(r.nome)}</b><span>${esc(r.quem)}</span></div></li>`).join("") : '<li class="routines__note">Sem rotina de horário fixo hoje.</li>'}</ol>
            ${ciclos.map((c) => `<p class="routines__note">E o ciclo a cada ${c.a_cada} min (${esc(c.janela)}).</p>`).join("")}</div>
          <div class="block"><span class="eyebrow">Últimas atividades</span>
            <ul class="timeline">${evs.length ? evs.map((e) => `<li><div><time>${diaHora(e.quando)}</time>${verbo[e.evento] || e.evento}${e.texto ? `: ${esc(e.texto)}` : ""}</div></li>`).join("") : '<li><div>Ainda não bateu o ponto.</div></li>'}</ul></div>
          <div class="block"><span class="eyebrow">Correções recentes do Fundador</span>
            ${a.correcoes.length ? a.correcoes.map((c) => `<div class="quote">${esc(c)}</div>`).join("") : '<p class="routines__note">Nenhuma correção registrada.</p>'}</div>
        </div>
        <div class="drawer__foot"><span class="spacer"></span><a class="btn btn--primary" href="/crm">Abrir CRM</a></div>
      </aside>`;
  }
  document.addEventListener("click", (ev) => {
    if (ev.target.closest("[data-fechar]")) { $("#layer").innerHTML = ""; return; }
    const d = ev.target.closest("[data-agente]"); if (d) { abrirAgente(d.dataset.agente); return; }
    const v = ev.target.closest("[data-visao]"); if (v) { trocarVisao(v.dataset.visao); }
  });
  document.addEventListener("keydown", (ev) => { if (ev.key === "Escape") $("#layer").innerHTML = ""; });
  function trocarVisao(v) {
    visao = v; try { localStorage.setItem("escritorio-visao", v); } catch {}
    document.querySelectorAll("[data-visao]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.visao === v)));
    $("#mapa").hidden = v !== "mapa"; $("#salas").hidden = v !== "salas";
    if (v === "mapa") ajustar();
  }

  // =====================================================================
  // Mapa ao vivo (pixel art). Salas por área + copa; 1 bloco = 16 px lógicos.
  // =====================================================================
  const T = 16, W = 40 * T, H = 24 * T, CORREDOR = 11.5 * T;
  const cv = $("#cv"); cv.width = W; cv.height = H;
  const ctx = cv.getContext("2d"); ctx.imageSmoothingEnabled = false;
  const camada = $("#camada"); let escala = 1;
  const px = (c, x, y, w, h, cor) => { c.fillStyle = cor; c.fillRect(Math.round(x), Math.round(y), w, h); };
  // Paleta da marca no mapa (Noite, Luz, verde-limão)
  const C = { piso1: "#191816", piso2: "#1c1b18", linha: "#161513", parede: "#24221e", paredeTopo: "#302d28", rodape: "#141311", lim: "#d4ee7c", verde: "#86b15a" };
  const SALAS = [
    { area: "Diretoria", x: 1, y: 3, w: 12, h: 7, cor: "#22201c", borda: "#33302a" },
    { area: "Comercial", x: 14, y: 3, w: 13, h: 7, cor: "#1f241b", borda: "#2f3a26" },
    { area: "Marketing", x: 28, y: 3, w: 11, h: 7, cor: "#241f22", borda: "#3a2f35" },
    { area: "Reunião", x: 1, y: 13, w: 10, h: 9, cor: "#1f1e22", borda: "#2e2c33", fixa: true },
    { area: "Copa", x: 12, y: 13, w: 16, h: 9, cor: "#2a221c", borda: "#3b3027", madeira: true, fixa: true },
    { area: "Arquivo", x: 29, y: 13, w: 10, h: 9, cor: "#1b1c1f", borda: "#2a2b30", fixa: true },
  ];
  // Mesas por sala (bloco do canto superior esquerdo da mesa)
  const MESAS_SALA = {
    Diretoria: [[2, 4], [7, 4], [2, 7], [7, 7]],
    Comercial: [[15, 4], [19, 4], [23, 4], [15, 7], [19, 7], [23, 7]],
    Marketing: [[29, 4], [33, 4], [29, 7], [33, 7]],
  };
  let MESAS = [];
  const assento = (m) => ({ x: m.tx * T + 24, y: m.ty * T + 34 });
  const LUGARES = [
    { x: 14 * T + 13, y: 16 * T + 13, modo: "sofa" }, { x: 14 * T + 51, y: 16 * T + 13, modo: "sofa" },
    { x: 21 * T + 13, y: 16 * T + 13, modo: "sofa" }, { x: 21 * T + 51, y: 16 * T + 13, modo: "sofa" },
    { x: 14 * T + 10, y: 15 * T + 2, modo: "pe" }, { x: 17 * T + 4, y: 15 * T + 2, modo: "pe" },
    { x: 13 * T + 8, y: 21 * T, modo: "pe" }, { x: 26 * T + 4, y: 20 * T + 12, modo: "pe" }, { x: 25 * T + 10, y: 15 * T + 8, modo: "pe" },
  ];

  function montarMesas(d) {
    MESAS = [];
    for (const [area, lista] of Object.entries(MESAS_SALA)) {
      const ag = d.agentes.filter((a) => a.area === area);
      const vagas = [...(d.vagas[area] || [])];
      lista.forEach(([tx, ty], i) => {
        const m = { id: `${area}-${i}`, tx, ty, area };
        if (ag[i]) m.dono = ag[i].id;
        else if (area === "Diretoria" && !MESAS.some((x) => x.dono === "fundador")) m.dono = "fundador";
        else if (vagas.length) m.vaga = vagas.shift();
        MESAS.push(m);
      });
    }
  }

  const fundo = document.createElement("canvas"); fundo.width = W; fundo.height = H; const b = fundo.getContext("2d");
  function desenharFundo() {
    for (let y = 0; y < 24; y++) for (let x = 0; x < 40; x++) { px(b, x * T, y * T, T, T, (x + y) % 2 ? C.piso1 : C.piso2); px(b, x * T, y * T, T, 1, C.linha); }
    for (const z of SALAS) {
      px(b, z.x * T, z.y * T, z.w * T, z.h * T, z.borda); px(b, z.x * T + 2, z.y * T + 2, z.w * T - 4, z.h * T - 4, z.cor);
      if (z.madeira) for (let yy = z.y * T + 2; yy < (z.y + z.h) * T - 2; yy += 6) { px(b, z.x * T + 2, yy, z.w * T - 4, 1, "#231c17"); for (let xx = z.x * T + 2 + ((yy / 6) % 2) * 20; xx < (z.x + z.w) * T - 2; xx += 40) px(b, xx, yy, 1, 6, "#231c17"); }
      else for (let yy = z.y * T + 4; yy < (z.y + z.h) * T - 4; yy += 4) for (let xx = z.x * T + 4 + (yy % 8 ? 2 : 0); xx < (z.x + z.w) * T - 4; xx += 4) px(b, xx, yy, 1, 1, "rgba(255,255,255,.03)");
    }
    px(b, 0, 0, W, 40, C.parede); px(b, 0, 0, W, 3, C.paredeTopo); px(b, 0, 36, W, 4, C.rodape); px(b, 0, 40, W, 6, "#100f0e");
    for (let x = 40; x < W; x += 120) { px(b, x, 4, 36, 3, "#e9f5c4"); px(b, x, 7, 36, 1, C.verde); }
    for (const x of [60, 300, 520]) janela(b, x, 12);
    px(b, 150, 10, 58, 24, "#5b4430"); px(b, 152, 12, 54, 20, "#c9a26b"); px(b, 156, 15, 12, 8, "#ece8e0"); px(b, 172, 14, 10, 10, C.lim); px(b, 186, 16, 14, 7, "#e8b860"); px(b, 160, 25, 30, 3, "#e8e0cf");
    px(b, 404, 12, 16, 16, "#e8e2d2"); px(b, 406, 14, 12, 12, "#f8f5ec"); px(b, 411, 16, 2, 6, "#151412"); px(b, 411, 20, 5, 2, "#151412");
    for (const [x, y] of [[0.3, 11], [13.2, 11], [27.2, 11], [38.6, 11]]) planta(b, x * T, y * T);
    for (const m of MESAS) cadeira(b, assento(m).x, assento(m).y, !!m.vaga);
  }
  function janela(c, x, y) { px(c, x, y, 52, 22, "#c9c2b5"); px(c, x + 2, y + 2, 48, 18, "#121a2b"); px(c, x + 25, y + 2, 2, 18, "#c9c2b5"); px(c, x + 2, y + 10, 48, 2, "#c9c2b5"); for (const [sx, sy] of [[6, 5], [15, 7], [36, 4], [44, 14], [10, 15], [31, 15]]) px(c, x + sx, y + sy, 1, 1, "#fff"); px(c, x + 39, y + 4, 4, 4, "#f4efd0"); }
  function planta(c, x, y) { px(c, x + 3, y + 8, 8, 6, "#a85a35"); px(c, x + 3, y + 8, 8, 2, "#c46f45"); px(c, x + 5, y - 1, 4, 8, "#2f8a4a"); px(c, x + 1, y + 2, 5, 4, "#3ea65b"); px(c, x + 8, y + 1, 5, 4, "#3ea65b"); px(c, x + 4, y - 3, 3, 3, "#86b15a"); }
  function cadeira(c, x, y, vaga) { const cor = vaga ? "#2a2824" : "#3d4a2a", topo = vaga ? "#34312c" : "#5a6e3a"; px(c, x - 6, y - 8, 12, 9, cor); px(c, x - 6, y - 8, 12, 2, topo); px(c, x - 1, y + 1, 2, 3, "#121110"); px(c, x - 5, y + 4, 10, 1, "#121110"); }

  function spriteMesa(vaga) {
    const s = document.createElement("canvas"); s.width = 48; s.height = 26; const c = s.getContext("2d");
    const tampo = vaga ? "#3a3732" : "#cfc8bb", frente = vaga ? "#2a2824" : "#958f85";
    px(c, 3, 14, 2, 12, "#3b3a35"); px(c, 43, 14, 2, 12, "#3b3a35"); px(c, 0, 4, 48, 12, tampo); px(c, 0, 4, 48, 1, vaga ? "#45413b" : "#ece8e0"); px(c, 0, 16, 48, 4, frente);
    px(c, 30, 18, 14, 8, "#3b3a35");
    if (!vaga) { px(c, 17, -1, 15, 12, "#e2dccd"); px(c, 23, 11, 3, 2, "#a8a294"); px(c, 17, 12, 14, 3, "#b9b2a3"); px(c, 6, 11, 4, 3, "#ece8e0"); px(c, 38, 2, 2, 9, "#4a4a44"); px(c, 35, 0, 8, 3, C.lim); px(c, 3, 6, 6, 4, "#ece8e0"); }
    return s;
  }
  const MESA = spriteMesa(false), MESA_VAGA = spriteMesa(true);
  const SOFA = (() => { const s = document.createElement("canvas"); s.width = 64; s.height = 22; const c = s.getContext("2d"); px(c, 0, 0, 64, 10, "#5b6e3a"); px(c, 0, 0, 64, 2, "#6f8648"); px(c, 0, 8, 6, 14, "#5b6e3a"); px(c, 58, 8, 6, 14, "#5b6e3a"); px(c, 6, 10, 52, 9, "#86b15a"); px(c, 31, 10, 2, 9, "#6f9248"); px(c, 6, 19, 52, 3, "#4a5c2e"); return s; })();

  let OBJETOS = [];
  const objeto = (x, y, alt, desenhar) => OBJETOS.push({ base: y + alt, desenhar });
  function montarObjetos() {
    OBJETOS = [];
    for (const m of MESAS) { const x = m.tx * T, y = m.ty * T; objeto(x, y, 20, (c, t) => { c.drawImage(m.vaga ? MESA_VAGA : MESA, x, y); if (!m.vaga) tela(c, x + 19, y + 1, m, t); }); }
    objeto(13 * T, 13 * T, 14, (c) => { px(c, 13 * T, 13 * T, 6 * T, 14, "#cfc8bb"); px(c, 13 * T, 13 * T, 6 * T, 2, "#ece8e0"); px(c, 13 * T, 13 * T + 12, 6 * T, 3, "#958f85"); px(c, 13 * T + 10, 13 * T - 8, 12, 12, "#24221f"); px(c, 13 * T + 12, 13 * T - 6, 8, 4, C.lim); px(c, 13 * T + 60, 13 * T - 3, 6, 7, "#ece8e0"); px(c, 13 * T + 70, 13 * T - 3, 6, 7, "#e8b860"); });
    objeto(14 * T, 16 * T - 6, 16, (c) => c.drawImage(SOFA, 14 * T, 16 * T - 6));
    objeto(21 * T, 16 * T - 6, 16, (c) => c.drawImage(SOFA, 21 * T, 16 * T - 6));
    for (const tx of [15.5, 22.5]) objeto(tx * T, 18.6 * T, 10, (c) => { px(c, tx * T, 18.6 * T, 32, 10, "#5b4430"); px(c, tx * T, 18.6 * T, 32, 2, "#76583c"); px(c, tx * T + 6, 18.6 * T - 3, 5, 4, "#ece8e0"); });
    objeto(26.4 * T, 13.2 * T, 24, (c, t) => { px(c, 26.4 * T, 13.2 * T, 20, 24, "#2b2a35"); px(c, 26.4 * T + 2, 13.2 * T + 3, 16, 10, "#0c0c0f"); px(c, 26.4 * T + 4, 13.2 * T + 5, 12, 6, ((t / 400) | 0) % 2 ? C.lim : "#e8b860"); });
    objeto(3 * T, 16 * T, 30, (c) => { for (const cx of [3.6, 5.6, 7.6]) { px(c, cx * T, 15.3 * T, 12, 8, "#3d4a2a"); px(c, cx * T, 18.4 * T, 12, 8, "#3d4a2a"); } px(c, 3 * T, 16 * T, 6 * T, 30, "#5b4430"); px(c, 3 * T, 16 * T, 6 * T, 3, "#76583c"); px(c, 4.4 * T, 16 * T + 9, 10, 7, "#ece8e0"); });
    objeto(3.5 * T, 13.2 * T, 14, (c) => { px(c, 3.5 * T, 13.2 * T, 60, 14, "#0f0f11"); px(c, 3.5 * T + 2, 13.2 * T + 2, 56, 10, "#24301a"); px(c, 3.5 * T + 8, 13.2 * T + 5, 20, 2, C.lim); px(c, 3.5 * T + 8, 13.2 * T + 8, 32, 2, C.verde); });
    for (let i = 0; i < 4; i++) objeto((30 + i * 2) * T, 13.3 * T, 26, (c) => { const x = (30 + i * 2) * T, y = 13.3 * T; px(c, x, y, 26, 26, "#3a3732"); for (let j = 0; j < 3; j++) { px(c, x + 2, y + 2 + j * 8, 22, 7, "#4a4640"); px(c, x + 10, y + 5 + j * 8, 6, 1, "#c9c2b5"); } });
    objeto(35.5 * T, 18.5 * T, 18, (c, t) => { const x = 35.5 * T, y = 18.5 * T; px(c, x, y + 4, 24, 14, "#b98a52"); px(c, x, y + 4, 24, 3, "#d3a46a"); px(c, x + 5, y + 1, 14, 8, "#e59a4a"); px(c, x + 6, y - 1, 3, 3, "#e59a4a"); px(c, x + 15, y - 1, 3, 3, "#e59a4a"); px(c, x + 8, y + 2, 8, 6, "#f4f1e8"); const p = ((t / 2600) | 0) % 5 === 0; px(c, x + 7, y + 3, 2, p ? 1 : 2, "#151412"); px(c, x + 15, y + 3, 2, p ? 1 : 2, "#151412"); });
    objeto(30 * T, 18 * T, 30, (c, t) => { px(c, 30 * T, 18 * T, 20, 30, "#121110"); for (let j = 0; j < 6; j++) { px(c, 30 * T + 2, 18 * T + 3 + j * 4, 16, 2, "#26241f"); px(c, 30 * T + 14, 18 * T + 3 + j * 4, 2, 2, Math.sin(t / 300 + j * 1.7) > 0 ? C.lim : "#3d4a2a"); } });
  }
  function tela(c, x, y, m, t) {
    const e = m.dono ? ents.get(m.dono) : null, sentado = e && e.modo === "mesa" && !e.caminho.length;
    if (m.dono === "fundador") { px(c, x, y, 11, 8, "#2a3a1a"); px(c, x + 2, y + 2, 6, 1, C.lim); px(c, x + 2, y + 4, 4, 1, C.lim); return; }
    if (sentado && e.situacao === "trabalhando") { px(c, x, y, 11, 8, "#14240b"); for (let i = 0; i < 3; i++) { const w = 3 + ((Math.sin(t / 220 + i * 2.1 + x) + 1) * 3) | 0; px(c, x + 1, y + 1 + i * 2, w, 1, C.lim); } }
    else if (sentado && e.situacao === "travado") { px(c, x, y, 11, 8, ((t / 500) | 0) % 2 ? "#5a1515" : "#8a1e1e"); px(c, x + 5, y + 1, 1, 4, "#fff"); px(c, x + 5, y + 6, 1, 1, "#fff"); }
    else { px(c, x, y, 11, 8, "#0d0d0c"); px(c, x + 9, y + 6, 1, 1, ((t / 900) | 0) % 2 ? "#3a3732" : "#0d0d0c"); }
  }

  const VISUAL = {
    fundador: { cabelo: "#16120f", camisa: "#d4ee7c", pele: "#c68b67", estilo: "curto" },
    ceo: { cabelo: "#2a1a14", camisa: "#ece8e0", pele: "#e0a888", estilo: "longo" },
    cro: { cabelo: "#141414", camisa: "#e5735c", pele: "#c98e6b", estilo: "curto" },
    cmo: { cabelo: "#e2b95c", camisa: "#a77bff", pele: "#f0c2a0", estilo: "longo" },
    chro: { cabelo: "#8a3b22", camisa: "#86b15a", pele: "#e8b494", estilo: "coque" },
    sdr: { cabelo: "#5a3420", camisa: "#3ec8c8", pele: "#d9a07c", estilo: "rabo" },
  };
  const visual = (id) => VISUAL[id] || { cabelo: "#2a1a14", camisa: "#e8b860", pele: "#d9a07c", estilo: "curto" };
  const escurecer = (hex, f) => { const n = parseInt(hex.slice(1), 16); return `rgb(${((n >> 16) * f) | 0},${(((n >> 8) & 255) * f) | 0},${((n & 255) * f) | 0})`; };
  function boneco(c, x, y, v, o) {
    x = Math.round(x); y = Math.round(y);
    const calca = "#2a2a30", sapato = "#121110", braco = escurecer(v.camisa, .78);
    c.fillStyle = "rgba(0,0,0,.35)"; c.fillRect(x - 4, y - 1, 9, 2);
    let topo = y;
    if (!o.sentado) { const p = o.andando ? o.passo : 0; px(c, x - 3, y - 4 + (p === 1 ? 1 : 0), 2, p === 1 ? 3 : 4, calca); px(c, x + 1, y - 4 + (p === 2 ? 1 : 0), 2, p === 2 ? 3 : 4, calca); px(c, x - 3, y - 1, 2, 1, sapato); px(c, x + 1, y - 1, 2, 1, sapato); topo = y - 4 - (o.andando && o.passo ? 1 : 0); }
    else { topo = y - 1; if (o.vista === "frente") { px(c, x - 3, y - 3, 2, 2, calca); px(c, x + 1, y - 3, 2, 2, calca); topo = y - 3; } }
    const cy0 = topo - 6;
    px(c, x - 4, cy0, 8, 6, v.camisa); px(c, x - 5, cy0 + 1, 1, 4, braco); px(c, x + 4, cy0 + 1, 1, 4, braco); px(c, x - 5, cy0 + 5, 1, 1, v.pele); px(c, x + 4, cy0 + 5, 1, 1, v.pele);
    const cy = cy0 - 6;
    if (o.vista === "costas") { px(c, x - 3, cy - 1, 6, 7, v.cabelo); if (v.estilo === "longo") px(c, x - 3, cy + 5, 6, 3, v.cabelo); if (v.estilo === "rabo") px(c, x - 1, cy + 5, 2, 3, v.cabelo); if (v.estilo === "coque") px(c, x - 1, cy - 3, 2, 2, v.cabelo); px(c, x - 4, cy + 2, 1, 2, v.pele); px(c, x + 3, cy + 2, 1, 2, v.pele); }
    else { px(c, x - 3, cy, 6, 6, v.pele); px(c, x - 3, cy - 1, 6, 2, v.cabelo); px(c, x - 3, cy + 1, 1, 2, v.cabelo); px(c, x + 2, cy + 1, 1, 1, v.cabelo); if (v.estilo === "longo") { px(c, x - 4, cy, 1, 7, v.cabelo); px(c, x + 3, cy, 1, 7, v.cabelo); } if (v.estilo === "rabo") px(c, x + 3, cy + 1, 2, 4, v.cabelo); if (v.estilo === "coque") px(c, x - 1, cy - 3, 2, 2, v.cabelo); if (!o.piscar) { px(c, x - 2, cy + 3, 1, 1, "#151412"); px(c, x + 1, cy + 3, 1, 1, "#151412"); } px(c, x - 1, cy + 5, 2, 1, escurecer(v.pele, .8)); }
    return cy - 2;
  }

  const ents = new Map();
  const mesaDe = (id) => MESAS.find((m) => m.dono === id);
  function lugarLivre(id) { const oc = new Set([...ents.values()].filter((e) => e.id !== id && e.lugar != null).map((e) => e.lugar)); const l = LUGARES.map((_, i) => i).filter((i) => !oc.has(i)); return l.length ? l[(Math.random() * l.length) | 0] : 0; }
  function destino(e) {
    if (e.situacao === "ocioso") { if (e.lugar == null) e.lugar = lugarLivre(e.id); const l = LUGARES[e.lugar]; return { x: l.x, y: l.y, modo: l.modo }; }
    e.lugar = null; const m = mesaDe(e.id); if (!m) return { x: 20 * T, y: CORREDOR, modo: "pe" };
    const s = assento(m); return { x: s.x, y: s.y, modo: "mesa" };
  }
  function irPara(e, alvo) {
    e.alvo = alvo;
    if (Math.abs(e.x - alvo.x) < 6 && Math.abs(e.y - alvo.y) < 6) { e.caminho = []; e.x = alvo.x; e.y = alvo.y; e.modo = alvo.modo; return; }
    e.modo = "andando"; e.caminho = [{ x: e.x, y: CORREDOR }, { x: alvo.x, y: CORREDOR }, { x: alvo.x, y: alvo.y }];
  }
  function etiqueta(e) {
    e.tag = document.createElement("div"); e.tag.className = "map-tag" + (e.id === "fundador" ? " eu" : "");
    e.tag.innerHTML = `<i></i><span>${esc(e.id === "fundador" ? "Você" : e.nome.split(" ")[0])}</span>`;
    e.balao = document.createElement("div"); e.balao.className = "map-bubble";
    camada.append(e.balao, e.tag);
  }
  function atualizarEnts(agentes) {
    const vistos = new Set(["fundador"]);
    for (const a of agentes) {
      vistos.add(a.id); let e = ents.get(a.id);
      if (!e) { e = { ...a, x: 0, y: 0, caminho: [], modo: "pe", passo: 0, lugar: null, v: visual(a.id) }; ents.set(a.id, e); const d = destino(e); Object.assign(e, { x: d.x, y: d.y, modo: d.modo, alvo: d }); etiqueta(e); continue; }
      const mudou = e.situacao !== a.situacao; Object.assign(e, a); if (mudou) irPara(e, destino(e));
    }
    if (!ents.has("fundador")) { const m = mesaDe("fundador"); if (m) { const s = assento(m); const e = { id: "fundador", nome: "Você", situacao: "fundador", x: s.x, y: s.y, caminho: [], modo: "mesa", v: VISUAL.fundador }; ents.set("fundador", e); etiqueta(e); } }
    for (const id of [...ents.keys()]) if (!vistos.has(id)) { ents.get(id).tag.remove(); ents.get(id).balao.remove(); ents.delete(id); }
  }
  setInterval(() => { const oc = [...ents.values()].filter((e) => e.situacao === "ocioso" && !e.caminho.length); if (!oc.length || Math.random() < .35) return; const e = oc[(Math.random() * oc.length) | 0]; e.lugar = lugarLivre(e.id); irPara(e, destino(e)); }, 7000);

  function rotulos() {
    camada.querySelectorAll(".map-label, .map-seat").forEach((n) => n.remove());
    for (const z of SALAS) { const d = document.createElement("div"); d.className = "map-label"; d.textContent = z.area; d.dataset.x = z.x * T; d.dataset.y = z.y * T; camada.prepend(d); }
    for (const m of MESAS) if (m.vaga) { const d = document.createElement("div"); d.className = "map-seat"; d.textContent = `vaga · ${m.vaga}`; d.dataset.x = m.tx * T + 24; d.dataset.y = m.ty * T + 26; camada.prepend(d); }
    posicionarFixos();
  }
  function posicionarFixos() { for (const d of camada.querySelectorAll(".map-label, .map-seat")) { d.style.left = d.dataset.x * escala + "px"; d.style.top = d.dataset.y * escala + "px"; } }
  function ajustar() { escala = cv.getBoundingClientRect().width / W || 1; posicionarFixos(); }
  new ResizeObserver(ajustar).observe($("#mapa"));

  cv.addEventListener("click", (ev) => {
    const r = cv.getBoundingClientRect(); const x = (ev.clientX - r.left) / escala, y = (ev.clientY - r.top) / escala;
    let melhor = null, dist = 20;
    for (const e of ents.values()) { const d = Math.hypot(e.x - x, e.y - 8 - y); if (d < dist && e.id !== "fundador") { dist = d; melhor = e.id; } }
    if (melhor) abrirAgente(melhor);
  });

  let ultimo = performance.now();
  function quadro(t) {
    const dt = Math.min(.05, (t - ultimo) / 1000); ultimo = t;
    for (const e of ents.values()) mover(e, dt, t);
    if (!$("#mapa").hidden && MESAS.length) {
      ctx.drawImage(fundo, 0, 0);
      const lista = OBJETOS.map((o) => ({ base: o.base, d: (c) => o.desenhar(c, t) }));
      for (const e of ents.values()) lista.push({ base: e.modo === "sofa" ? e.y + 40 : e.y, d: (c) => { e.topo = boneco(c, e.x, e.y, e.v, { sentado: e.modo === "mesa" || e.modo === "sofa", vista: e.modo === "mesa" ? "costas" : (e.modo === "andando" && e.dy < -0.1 ? "costas" : "frente"), andando: e.modo === "andando", passo: e.passo, piscar: ((t / 180 + e.x) | 0) % 23 === 0 }); } });
      lista.sort((a, c2) => a.base - c2.base); for (const i of lista) i.d(ctx);
      luz(t); etiquetas(t);
    }
    requestAnimationFrame(quadro);
  }
  function mover(e, dt, t) {
    if (!e.caminho.length) { e.dy = 0; return; }
    const a = e.caminho[0], dx = a.x - e.x, dy = a.y - e.y, d = Math.hypot(dx, dy);
    if (d < 1) { e.x = a.x; e.y = a.y; e.caminho.shift(); if (!e.caminho.length) e.modo = e.alvo.modo; return; }
    const p = Math.min(d, 46 * dt); e.x += (dx / d) * p; e.y += (dy / d) * p; e.dy = dy / d; e.passo = ((t / 140) | 0) % 2 ? 1 : 2;
  }
  function luz(t) {
    const h = new Date().getHours(), noite = h >= 19 || h < 6;
    if (noite) { ctx.fillStyle = "rgba(4,4,8,.38)"; ctx.fillRect(0, 0, W, H); }
    ctx.save(); ctx.globalCompositeOperation = "lighter";
    const brilho = (x, y, r, cor, a) => { const g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, cor.replace("A", a)); g.addColorStop(1, cor.replace("A", 0)); ctx.fillStyle = g; ctx.fillRect(x - r, y - r, r * 2, r * 2); };
    for (const m of MESAS) {
      if (m.vaga) continue;
      brilho(m.tx * T + 39, m.ty * T + 4, 30, "rgba(212,238,124,A)", noite ? .12 : .05);
      const e = m.dono && ents.get(m.dono);
      if (e && e.modo === "mesa" && !e.caminho.length && e.situacao === "trabalhando") brilho(m.tx * T + 24, m.ty * T + 6, 34, "rgba(212,238,124,A)", .16 + Math.sin(t / 400) * .03);
      if (e && e.modo === "mesa" && !e.caminho.length && e.situacao === "travado") brilho(m.tx * T + 24, m.ty * T + 6, 36, "rgba(229,115,92,A)", .2);
    }
    ctx.restore();
  }
  function etiquetas(t) {
    for (const e of ents.values()) {
      const topo = (e.topo ?? e.y - 20) - 2;
      e.tag.className = "map-tag" + (e.id === "fundador" ? " eu" : ` ${e.situacao}`);
      e.tag.style.left = e.x * escala + "px"; e.tag.style.top = topo * escala + "px";
      const andando = e.caminho.length > 0; let txt = "", cls = "map-bubble";
      if (!andando && e.situacao === "trabalhando") txt = e.tarefa || "Trabalhando…";
      else if (!andando && e.situacao === "travado") { txt = "Travou: " + (e.tarefa || "ver diário"); cls += " alerta"; }
      else if (!andando && e.situacao === "ocioso" && e.modo === "sofa") { txt = ((t / 900) | 0) % 2 ? "z Z" : "Z z"; cls += " zz"; }
      if (e.balao.textContent !== txt) e.balao.textContent = txt;
      e.balao.className = cls; e.balao.style.display = txt ? "" : "none";
      e.balao.style.left = e.x * escala + "px"; e.balao.style.top = (topo * escala - 26) + "px";
    }
  }

  // ---------- Dados ao vivo ----------
  let mesasMontadas = "";
  async function buscar() {
    const sinal = $("#live");
    try {
      const r = await fetch("/api/escritorio", { cache: "no-store" }); if (!r.ok) throw new Error(r.status);
      dados = await r.json();
      const chave = JSON.stringify([dados.agentes.map((a) => a.id + a.area), dados.vagas]);
      if (chave !== mesasMontadas) { mesasMontadas = chave; montarMesas(dados); desenharFundo(); montarObjetos(); ents.forEach((e) => { e.tag.remove(); e.balao.remove(); }); ents.clear(); rotulos(); }
      atualizarEnts(dados.agentes);
      $("#subtitulo").textContent = `${new Date().toLocaleDateString("pt-BR", { weekday: "long", day: "2-digit", month: "2-digit" })} · ${horaCurta(dados.agora)} · quem está trabalhando agora, o que vem a seguir e o que precisa de você`;
      renderStats(dados); renderPrecisa(dados); renderRotinas(dados); renderSalas(dados);
      sinal.classList.remove("is-off"); sinal.lastChild.textContent = "ao vivo";
    } catch { sinal.classList.add("is-off"); sinal.lastChild.textContent = "sem conexão"; }
  }
  trocarVisao(visao);
  buscar(); setInterval(buscar, 3000);
  requestAnimationFrame(quadro);
})();
