/* Second Brain · LM Digital Framework. Sem dependências: lê /api/indice e /api/doc. */
const $ = (s, r = document) => r.querySelector(s);
const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
const ICONES = {
  compass: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="m15 9-2 6-4 0 2-6z"/></svg>',
  spark: '<svg viewBox="0 0 24 24"><path d="M12 3v4m0 10v4M3 12h4m10 0h4M5.6 5.6l2.8 2.8m7.2 7.2 2.8 2.8M5.6 18.4l2.8-2.8m7.2-7.2 2.8-2.8"/></svg>',
  trophy: '<svg viewBox="0 0 24 24"><path d="M8 21h8m-4-4v4M7 4h10v5a5 5 0 0 1-10 0zM7 6H4v2a3 3 0 0 0 3 3m10-5h3v2a3 3 0 0 1-3 3"/></svg>',
  book: '<svg viewBox="0 0 24 24"><path d="M4 5a2 2 0 0 1 2-2h7l5 5v11a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2zm9-2v5h5M8 13h8M8 17h5"/></svg>',
  shield: '<svg viewBox="0 0 24 24"><path d="M12 3 4 6v6c0 5 3.4 8.4 8 9 4.6-.6 8-4 8-9V6z"/><path d="m9 12 2 2 4-4"/></svg>',
  user: '<svg viewBox="0 0 24 24"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></svg>',
  building: '<svg viewBox="0 0 24 24"><path d="M3 21h18M5 21V5l7-2 7 2v16M9 9h2m2 0h2M9 13h2m2 0h2M9 17h2m2 0h2"/></svg>',
  file: '<svg viewBox="0 0 24 24"><path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4"/></svg>',
};
const PALETAS = [["#1b2a6b","#4f8cff"],["#3a1d6e","#8b5cf6"],["#5a2a12","#ff9f43"],["#0f3d3a","#34d399"],["#4a1d3f","#f472b6"],["#13365c","#7cc4ff"],["#3d2a0f","#f5c542"],["#1d3b2a","#5ad38e"]];
let DADOS = null, TELA = "inicio";

function hash(s) { let h = 0; for (const c of s) h = (h * 31 + c.charCodeAt(0)) >>> 0; return h; }
function paleta(s) { return PALETAS[hash(s) % PALETAS.length]; }
function dataBR(iso) { if (!iso) return ""; const [a, m, d] = iso.slice(0, 10).split("-"); return `${d}/${m}/${a}`; }
function esc(s) { return String(s ?? "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c])); }
function classeEstado(e) { e = (e || "").toLowerCase(); if (/comprov|concluid|estavel|ativo|em uso|feito/.test(e)) return "ok"; if (/andamento|fazendo|beta|uso/.test(e)) return "andamento"; if (/travado|alerta|vencid/.test(e)) return "alerta"; return "rascunho"; }

async function carregar() {
  DADOS = await (await fetch("/api/indice")).json();
  render();
  return DADOS;
}

function render() {
  const tela = $("#tela"); tela.innerHTML = "";
  document.querySelectorAll(".dock [data-ir]").forEach(b => b.classList.toggle("ativo", b.dataset.ir === TELA));
  const q = $("#busca").value.trim().toLowerCase();
  if (q) return renderBusca(tela, q);
  if (TELA === "inicio") return renderInicio(tela);
  const cat = DADOS.categorias.find(c => c.slug === TELA);
  if (cat) tela.appendChild(fileira(cat, true));
}

function saudacao() { const h = new Date().getHours(); return h < 12 ? "Bom dia" : h < 18 ? "Boa tarde" : "Boa noite"; }
const ORIGEM = { fabrica: ["Veio com o framework", "#8a93a8"], fornecedor: ["Trouxemos de fornecedor", "#f5c542"], empresa: ["Aprendemos aqui", "#4f8cff"] };
let FILTRO = "tudo", FALADO = false;

function renderInicio(tela) {
  const p = DADOS.painel, nome = (DADOS.fundador || "Fundador").split(" ")[0];
  const hoje = new Date();
  const data = hoje.toLocaleDateString("pt-BR", { weekday: "long", day: "numeric", month: "long" });
  const hud = el("section", "hud");
  hud.innerHTML = `
    <div class="hud-orbe"><div class="hring a1"></div><div class="hring a2"></div><div class="hring a3"></div><div class="hud-orbe-core" id="hero-orbe"></div></div>
    <div class="hud-fala">
      <h1 class="fala-titulo">${saudacao()}, ${esc(nome)}.</h1>
      <p class="fala-sub">Hoje é ${esc(data)}. <strong>O que vamos operar hoje?</strong></p>
      <div class="fala-linhas" id="fala-linhas"></div>
      <div class="fala-acoes"><button class="chip" id="btn-ouvir">▶ Ouvir</button><span class="fala-origem">Tudo o que digo vem dos arquivos da empresa.</span></div>
    </div>`;
  tela.appendChild(hud);
  requestAnimationFrame(() => { const o = $("#hero-orbe"); if (o && typeof montarOrbe === "function") montarOrbe(o, { colors: ["#9c43fe", "#4cc2e9", "#101499"], hoverIntensity: 1, trail: 1, rotateOnHover: true, followCursor: true, backgroundColor: "#0b0f1a" }); });
  digitar(DADOS.briefing || []);
  $("#btn-ouvir").onclick = falar;

  // preciso de você
  const pv = p.preciso_de_voce || [];
  if (pv.length) {
    const b = el("section", "bloco precisa", `<div class="sub">Preciso de você em ${pv.length} coisa${pv.length > 1 ? "s" : ""}</div><div class="precisa-lista"></div>`);
    const l = $(".precisa-lista", b);
    pv.forEach(x => { const it = el("button", "precisa-item", `<span class="pt" style="background:${x.status === "aguardando-aprovado" ? "var(--ambar)" : "var(--azul)"}"></span><span>${esc(x.titulo)}</span><small>copiar ordem</small>`); it.onclick = () => copiar(`Roberta, sobre o pedido ${x.id}: ${x.titulo}. `, it); l.appendChild(it); });
    tela.appendChild(b);
  }
  // três portas
  const portas = el("section", "portas");
  [["especialidades", "O que sabemos fazer", "Especialidades e cargos prontos para usar"], ["metodos", "O que estamos aprendendo", "Métodos em estudo, descobertas e lições"], ["casos", "O que já fizemos", "Casos e trabalhos entregues, com resultado"]].forEach(([slug, t, s], k) => {
    const n = slug === "metodos" ? (p.por_categoria.metodos || 0) + (p.por_categoria.notas || 0) + (p.por_categoria.regras || 0) : slug === "casos" ? (p.por_categoria.casos || 0) + (p.por_categoria.entregas || 0) : p.por_categoria.especialidades || 0;
    const c = el("button", "porta", `<div class="porta-ico">${ICONES[["spark", "compass", "trophy"][k]]}</div><h3>${t}</h3><p>${s}</p><span class="porta-n">${n}</span>`);
    c.onclick = () => { TELA = slug; render(); window.scrollTo({ top: 0, behavior: "smooth" }); };
    portas.appendChild(c);
  });
  tela.appendChild(portas);
  // origem do conhecimento
  const o = p.origens || {}; const tot = (o.fabrica || 0) + (o.fornecedor || 0) + (o.empresa || 0) || 1;
  const org = el("section", "bloco origem-bloco", `<div class="sub">De onde vem o que a empresa sabe</div>
    <div class="origem-barra">${["fabrica", "fornecedor", "empresa"].map(k => `<i style="width:${100 * (o[k] || 0) / tot}%;background:${ORIGEM[k][1]}"></i>`).join("")}</div>
    <div class="origem-legenda">${["fabrica", "fornecedor", "empresa"].map(k => `<span><b style="background:${ORIGEM[k][1]}"></b>${ORIGEM[k][0]} · ${o[k] || 0}</span>`).join("")}</div>`);
  tela.appendChild(org);
  DADOS.categorias.filter(c => c.itens.length && ["metodos", "casos", "notas", "regras"].includes(c.slug)).forEach(c => tela.appendChild(fileira(c, false)));
}

function digitar(frases) {
  const box = $("#fala-linhas"); if (!box) return;
  if (!frases.length) { box.appendChild(el("p", "fala-linha", "A empresa ainda está começando. Peça o primeiro trabalho à CEO no Claude Code e eu passo a contar aqui o que estamos aprendendo.")); return; }
  let i = 0;
  const proxima = () => {
    if (i >= frases.length) return;
    const f = frases[i++]; const p = el("p", "fala-linha " + f.tipo); box.appendChild(p);
    if (f.abrir) { p.classList.add("link"); p.onclick = () => abrir(f.abrir); } else if (f.tela) { p.classList.add("link"); p.onclick = () => { TELA = f.tela; render(); }; }
    const txt = f.texto; let k = 0;
    const tick = () => { k = Math.min(txt.length, k + 3); p.textContent = txt.slice(0, k); if (k < txt.length) setTimeout(tick, 12); else setTimeout(proxima, 220); };
    tick();
  };
  proxima();
}

function falar() {
  if (!("speechSynthesis" in window)) return;
  if (FALADO) { speechSynthesis.cancel(); FALADO = false; $("#btn-ouvir").textContent = "▶ Ouvir"; return; }
  const nome = (DADOS.fundador || "").split(" ")[0];
  const texto = [`${saudacao()}, ${nome}. O que vamos operar hoje?`, ...(DADOS.briefing || []).map(f => f.texto)].join(" ");
  const u = new SpeechSynthesisUtterance(texto.replace(/[“”`*]/g, "")); u.lang = "pt-BR"; u.rate = 1.02;
  const voz = speechSynthesis.getVoices().find(v => /pt[-_]BR/i.test(v.lang)); if (voz) u.voice = voz;
  u.onend = () => { FALADO = false; $("#btn-ouvir").textContent = "▶ Ouvir"; };
  FALADO = true; $("#btn-ouvir").textContent = "■ Parar"; speechSynthesis.speak(u);
}

function copiar(texto, botao) { navigator.clipboard?.writeText(texto).then(() => { const s = botao.querySelector("small"); if (s) { s.textContent = "copiado, cole na conversa com a CEO"; setTimeout(() => s.textContent = "copiar ordem", 2500); } }); }

/* agrupa itens com o mesmo prefixo (ex.: 58 skills "clickmax-*") num cartão só */
function agrupar(cat) {
  if (cat.slug !== "especialidades") return cat.itens;
  const grupos = {}, soltos = [];
  cat.itens.forEach(i => { const nome = i.caminho.split("/").slice(-2, -1)[0] || ""; const m = nome.match(/^([a-z0-9]+)-/); if (m) (grupos[m[1]] = grupos[m[1]] || []).push(i); else soltos.push(i); });
  const saida = [...soltos];
  Object.entries(grupos).forEach(([pref, lista]) => {
    if (lista.length < 5) return saida.push(...lista);
    saida.push({ grupo: pref, titulo: pref.charAt(0).toUpperCase() + pref.slice(1) + " · " + lista.length + " skills", resumo: "Skills oficiais do fornecedor, agrupadas. Abra para ver cada uma.", estado: "", dono: lista.length + " skills", data: lista.map(x => x.data).sort().pop(), caminho: "", itens: lista });
  });
  return saida;
}

function fileira(cat, toda) {
  const f = el("section", "fileira");
  const topo = el("div", "fileira-topo", `<h2>${esc(cat.titulo)}<small>${cat.itens.length}</small></h2>`);
  if (!toda) { const b = el("button", "ver", "ver tudo →"); b.onclick = () => { TELA = cat.slug; render(); window.scrollTo({ top: 0, behavior: "smooth" }); }; topo.appendChild(b); }
  if (toda) {
    const chips = el("div", "chips");
    [["tudo", "Tudo"], ["fabrica", "Veio com o framework"], ["fornecedor", "De fornecedor"], ["empresa", "Aprendemos aqui"]].forEach(([k, t]) => { const b = el("button", "chip" + (FILTRO === k ? " ativo" : ""), t); b.onclick = () => { FILTRO = k; render(); }; chips.appendChild(b); });
    topo.appendChild(chips);
  }
  f.appendChild(topo);
  const t = el("div", "trilho" + (toda ? " grade-toda" : ""));
  let itens = agrupar(cat);
  if (toda && FILTRO !== "tudo") itens = itens.filter(i => (i.origem || (i.itens && i.itens[0].origem)) === FILTRO);
  if (!itens.length) t.appendChild(el("div", "vazio", "Ainda não há nada aqui. Vai aparecer conforme a empresa aprender."));
  (toda ? itens : itens.slice(0, 12)).forEach((i, k) => t.appendChild(cartao(i, cat, k)));
  f.appendChild(t);
  return f;
}

function cartao(i, cat, k) {
  const [a, b] = paleta(i.titulo);
  const c = el("article", "cartao");
  c.style.animationDelay = (k * 0.04) + "s";
  const capa = i.capa ? `<img src="/arquivo?p=${encodeURIComponent(i.capa)}" alt="">` : "";
  const org = i.origem || (i.itens && i.itens[0].origem) || "empresa";
  c.innerHTML = `<div class="faixa" style="background:${ORIGEM[org][1]}" title="${ORIGEM[org][0]}"></div><div class="capa" style="--cor-a:${a};--cor-b:${b}">${capa}<div class="ico">${ICONES[cat.icone] || ""}</div><span class="cat">${esc(cat.titulo)}</span></div>
    <div class="cartao-corpo"><h3>${esc(i.titulo)}</h3><p>${esc(i.resumo)}</p>
    <div class="rodape"><span>${i.estado ? `<span class="tag ${classeEstado(i.estado)}">${esc(i.estado)}</span>` : esc(i.dono)}</span><span title="${ORIGEM[org][0]}">${ORIGEM[org][0].replace("Veio com o framework", "framework").replace("Trouxemos de fornecedor", "fornecedor").replace("Aprendemos aqui", "aprendido aqui")} · ${dataBR(i.data)}</span></div></div>`;
  c.onclick = () => i.grupo ? abrirGrupo(i, cat) : abrir(i.caminho);
  return c;
}

function abrirGrupo(g, cat) {
  const tela = $("#tela"); tela.innerHTML = "";
  const f = el("section", "fileira", `<div class="fileira-topo"><h2>${esc(g.titulo)}</h2><button class="ver">← voltar</button></div>`);
  $(".ver", f).onclick = () => render();
  const t = el("div", "trilho grade-toda"); g.itens.forEach((i, k) => t.appendChild(cartao(i, cat, k))); f.appendChild(t); tela.appendChild(f);
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function renderBusca(tela, q) {
  const achados = [];
  DADOS.categorias.forEach(c => c.itens.forEach(i => { const txt = (i.titulo + " " + i.resumo + " " + i.dono + " " + i.caminho).toLowerCase(); if (txt.includes(q)) achados.push([i, c]); }));
  const f = el("section", "fileira", `<div class="fileira-topo"><h2>Busca<small>${achados.length} resultado(s) para "${esc(q)}"</small></h2></div>`);
  const t = el("div", "trilho grade-toda");
  if (!achados.length) t.appendChild(el("div", "vazio", "Nada encontrado. A busca olha título, resumo, dono e caminho."));
  achados.forEach(([i, c], k) => t.appendChild(cartao(i, c, k)));
  f.appendChild(t); tela.appendChild(f);
}

/* ---------- leitor ---------- */
async function abrir(caminho) {
  const r = await (await fetch("/api/doc?p=" + encodeURIComponent(caminho))).json();
  if (r.erro) return;
  const leitor = $("#leitor"); leitor.hidden = false; document.body.style.overflow = "hidden";
  $("#leitor-trilha").innerHTML = caminho.split("/").map((p, i, arr) => i === arr.length - 1 ? `<b>${esc(p)}</b>` : esc(p)).join(' <span style="opacity:.4">/</span> ');
  const doc = $("#doc"); doc.innerHTML = markdown(r.corpo); doc.scrollTop = 0;
  const sum = $("#sumario"); sum.innerHTML = "";
  const meta = el("div", "meta");
  const d = r.dados || {};
  [["Estado", d.status || d.estado], ["Dono", d.dono || d.cargo], ["Versão", d.versao || d.version], ["Atualizado", dataBR(d.atualizado_em || d.criado_em || d.aprendido_em || d.data)], ["Revisar em", dataBR(d.revisar_em)], ["Confiança", d.confianca], ["Fonte", d.fonte]]
    .filter(([, v]) => v).forEach(([k, v]) => meta.appendChild(el("div", "", `<span style="color:var(--texto-3)">${k}</span><br>${esc(v)}`)));
  if (meta.children.length) sum.appendChild(meta);
  doc.querySelectorAll("h2, h3").forEach((h, i) => { h.id = "s" + i; const a = el("a", h.tagName === "H3" ? "n3" : "", esc(h.textContent)); a.href = "#" + h.id; a.onclick = e => { e.preventDefault(); h.scrollIntoView({ behavior: "smooth", block: "start" }); }; sum.appendChild(a); });
  doc.querySelectorAll("a[href]").forEach(a => { const h = a.getAttribute("href"); if (h && !/^(https?:|#|mailto:)/.test(h)) { a.onclick = e => { e.preventDefault(); const base = caminho.split("/").slice(0, -1).join("/"); abrir(normaliza((base ? base + "/" : "") + h)); }; } else if (/^https?:/.test(h)) a.target = "_blank"; });
}
function normaliza(p) { const out = []; p.split("/").forEach(s => { if (s === "..") out.pop(); else if (s !== "." && s) out.push(s); }); return out.join("/"); }
function fechar() { $("#leitor").hidden = true; document.body.style.overflow = ""; }

/* ---------- markdown enxuto ---------- */
function inline(s) {
  s = esc(s);
  s = s.replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
    .replace(/(^|[^*])\*([^*\n]+)\*/g, "$1<em>$2</em>")
    .replace(/~~([^~]+)~~/g, "<s>$1</s>")
    .replace(/!\[([^\]]*)\]\(([^)]+)\)/g, (m, a, u) => `<img alt="${a}" src="${/^https?:/.test(u) ? u : "/arquivo?p=" + encodeURIComponent(u)}">`)
    .replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2">$1</a>')
    .replace(/\[\[([^\]]+)\]\]/g, '<a href="$1.md">$1</a>');
  return s;
}
function markdown(src) {
  const linhas = src.replace(/\r/g, "").split("\n"); let html = "", i = 0;
  const fecha = [];
  while (i < linhas.length) {
    let l = linhas[i];
    if (/^```/.test(l)) { let b = ""; i++; while (i < linhas.length && !/^```/.test(linhas[i])) b += linhas[i++] + "\n"; i++; html += `<pre><code>${esc(b)}</code></pre>`; continue; }
    if (/^<!--/.test(l.trim())) { while (i < linhas.length && !/-->/.test(linhas[i])) i++; i++; continue; }
    const h = l.match(/^(#{1,6})\s+(.*)/); if (h) { html += `<h${h[1].length}>${inline(h[2])}</h${h[1].length}>`; i++; continue; }
    if (/^\s*[-*_]{3,}\s*$/.test(l)) { html += "<hr>"; i++; continue; }
    if (/^\|/.test(l)) { const rows = []; while (i < linhas.length && /^\|/.test(linhas[i])) rows.push(linhas[i++]); const cel = r => r.replace(/^\||\|$/g, "").split("|").map(c => c.trim()); const head = cel(rows[0]); const body = rows.slice(/^\|\s*:?-+/.test(rows[1] || "") ? 2 : 1); html += `<table><thead><tr>${head.map(c => `<th>${inline(c)}</th>`).join("")}</tr></thead><tbody>${body.map(r => `<tr>${cel(r).map(c => `<td>${inline(c)}</td>`).join("")}</tr>`).join("")}</tbody></table>`; continue; }
    if (/^>/.test(l)) { let b = ""; while (i < linhas.length && /^>/.test(linhas[i])) b += linhas[i++].replace(/^>\s?/, "") + " "; html += `<blockquote>${inline(b)}</blockquote>`; continue; }
    const li = l.match(/^(\s*)([-*+]|\d+[.)])\s+(.*)/);
    if (li) { const ord = /\d/.test(li[2]); html += ord ? "<ol>" : "<ul>"; while (i < linhas.length) { const m = linhas[i].match(/^(\s*)([-*+]|\d+[.)])\s+(.*)/); if (!m) { if (/^\s{2,}\S/.test(linhas[i]) && !/^\s*([-*+]|\d+[.)])\s/.test(linhas[i])) { html = html.replace(/<\/li>$/, " " + inline(linhas[i].trim()) + "</li>"); i++; continue; } break; } let t = m[3], cls = ""; const tk = t.match(/^\[( |x|X)\]\s*(.*)/); if (tk) { cls = ` class="tarefa${tk[1].trim() ? " feita" : ""}"`; t = tk[2]; } html += `<li${cls}>${inline(t)}</li>`; i++; } html += ord ? "</ol>" : "</ul>"; continue; }
    if (!l.trim()) { i++; continue; }
    let p = ""; while (i < linhas.length && linhas[i].trim() && !/^(#{1,6}\s|```|\||>|\s*([-*+]|\d+[.)])\s|\s*[-*_]{3,}\s*$)/.test(linhas[i])) p += linhas[i++] + " ";
    if (p) html += `<p>${inline(p.trim())}</p>`; else i++;
  }
  return html;
}

/* ---------- eventos ---------- */
document.querySelectorAll(".dock [data-ir]").forEach(b => b.onclick = () => { TELA = b.dataset.ir; $("#busca").value = ""; render(); window.scrollTo({ top: 0, behavior: "smooth" }); });
$("#btn-ajuda").onclick = () => {
  const o = el("div", "ajuda", `<div class="ajuda-caixa"><h2>Como usar o Second Brain</h2>
  <ol><li><b>O orbe fala com você.</b> Ao abrir, ele conta o que a empresa está estudando, aprendendo e fazendo, e o que precisa de você. Tudo vem dos arquivos; nada é inventado.</li>
  <li><b>Três portas:</b> o que sabemos fazer, o que estamos aprendendo e o que já fizemos.</li>
  <li><b>Cada cartão tem uma cor na borda:</b> cinza veio com o framework, amarelo veio de fornecedor, azul foi aprendido aqui.</li>
  <li><b>Clique num cartão</b> para ler. O sumário à esquerda leva às partes do texto.</li>
  <li><b>Para operar</b>, fale com a CEO no Claude Code. "Copiar ordem" deixa o pedido pronto para colar lá.</li></ol>
  <button class="chip ativo" id="ajuda-fechar">Entendi</button></div>`);
  document.body.appendChild(o); $("#ajuda-fechar", o).onclick = () => o.remove(); o.onclick = e => { if (e.target === o) o.remove(); };
};
$("#busca").addEventListener("input", () => render());
document.addEventListener("keydown", e => { if (e.key === "Escape") fechar(); if (e.key === "/" && document.activeElement !== $("#busca")) { e.preventDefault(); $("#busca").focus(); } });
document.querySelectorAll("[data-fechar]").forEach(x => x.onclick = fechar);
setInterval(() => { $("#relogio").textContent = new Date().toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" }); }, 1000);
$("#relogio").textContent = new Date().toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" });
function rota() { const h = new URLSearchParams(location.hash.slice(1)); if (h.get("tela")) TELA = h.get("tela"); if (h.get("origem")) FILTRO = h.get("origem"); if (DADOS) render(); if (h.get("doc")) abrir(h.get("doc")); }
window.addEventListener("hashchange", rota);
carregar().then(rota);
setInterval(carregar, 60000);
