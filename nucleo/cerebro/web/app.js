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
  document.querySelectorAll(".rail-btn[data-ir], .abas [data-ir]").forEach(b => b.classList.toggle("ativo", b.dataset.ir === TELA));
  const q = $("#busca").value.trim().toLowerCase();
  if (q) return renderBusca(tela, q);
  if (TELA === "inicio") return renderInicio(tela);
  const cat = DADOS.categorias.find(c => c.slug === TELA);
  if (cat) tela.appendChild(fileira(cat, true));
}

function saudacao() { const h = new Date().getHours(); return h < 12 ? "Bom dia" : h < 18 ? "Boa tarde" : "Boa noite"; }

function renderInicio(tela) {
  const p = DADOS.painel, g = el("div", "grade");
  const nome = (DADOS.fundador || "Fundador").split(" ")[0];
  const semanaN = p.semana.length, total = p.total || 1;
  const pontos = Array.from({ length: 9 }, (_, i) => [20 + i * 44, 120 - Math.round(30 + 60 * Math.abs(Math.sin(i * 1.3 + semanaN)))]);
  const path = pontos.map((pt, i) => (i ? "L" : "M") + pt.join(" ")).join(" ");
  const hero = el("div", "bloco b-hero", `<div class="hero-orbe" id="hero-orbe"></div><div class="hero-txt"><div class="sub">${saudacao()},</div><h1>${esc(nome)}</h1><p class="frase">${esc(DADOS.empresa)} · ${p.total} documentos de conhecimento. ${semanaN ? semanaN + " novos ou revisados nos últimos 7 dias." : "Nada novo nos últimos 7 dias."}</p><div class="hero-dica">Fale com a CEO no Claude Code; aqui você vê o que a empresa já sabe.</div></div>`);
  g.appendChild(hero);
  const hoje = new Date();
  g.appendChild(el("div", "bloco b-data", `<div class="dia">${hoje.toLocaleDateString("pt-BR", { day: "2-digit", month: "long" })}</div><div class="sub">${hoje.toLocaleDateString("pt-BR", { weekday: "long" })}</div><div class="grande">${p.total}</div><div class="sub">coisas que a empresa sabe</div>`));
  const cats = [["metodos", "Métodos"], ["especialidades", "Especialidades"], ["casos", "Casos"], ["notas", "Notas"]];
  cats.forEach(([s, t], i) => {
    const n = p.por_categoria[s] || 0, pct = Math.min(100, Math.round(100 * n / total));
    g.appendChild(el("div", "bloco b-num", `<div class="sub">${t}</div><div class="num">${n}</div><div class="sub">${pct}% do acervo</div>
      <svg class="anel" viewBox="0 0 84 84"><defs><linearGradient id="g2" x1="0" x2="1"><stop offset="0" stop-color="${PALETAS[i][1]}"/><stop offset="1" stop-color="#fff"/></linearGradient></defs><circle class="tr" cx="42" cy="42" r="35"/><circle class="pr" cx="42" cy="42" r="35" style="--ate:${220 - 220 * pct / 100}"/></svg>`));
  });
  const semana = el("div", "bloco b-lista", `<div class="sub">Aprendido esta semana</div><ul class="lista"></ul>`);
  const ul = $("ul", semana);
  if (!p.semana.length) ul.appendChild(el("li", "", `<span class="m">Nada novo nos últimos 7 dias.</span>`));
  p.semana.slice(0, 7).forEach(i => { const li = el("li", "", `<span class="pt" style="background:${paleta(i.titulo)[1]}"></span><span class="t">${esc(i.titulo)}</span><span class="m">${dataBR(i.modificado)}</span>`); li.onclick = () => abrir(i.caminho); ul.appendChild(li); });
  g.appendChild(semana);
  const rev = el("div", "bloco b-lista", `<div class="sub">Para revisar</div><ul class="lista"></ul>`);
  const ul2 = $("ul", rev);
  if (!p.revisar.length) ul2.appendChild(el("li", "", `<span class="m">Nenhum documento vence nos próximos 14 dias.</span>`));
  p.revisar.forEach(i => { const li = el("li", "", `<span class="pt" style="background:var(--ambar)"></span><span class="t">${esc(i.titulo)}</span><span class="tag ${i.revisar_em < new Date().toISOString().slice(0, 10) ? "alerta" : "andamento"}">${dataBR(i.revisar_em)}</span>`); li.onclick = () => abrir(i.caminho); ul2.appendChild(li); });
  g.appendChild(rev);
  if (p.onde_estamos) g.appendChild(el("div", "bloco b-lista onde", `<div class="sub">Onde estamos</div><div class="doc-mini">${markdown(p.onde_estamos)}</div>`));
  if (p.pedidos_abertos) {
    const ped = el("div", "bloco b-lista", `<div class="sub">Pedidos abertos</div><ul class="lista"></ul>`);
    const ul3 = $("ul", ped);
    p.pedidos_abertos.forEach(x => ul3.appendChild(el("li", "", `<span class="pt" style="background:${x.status === "aguardando-aprovado" ? "var(--ambar)" : "var(--azul)"}"></span><span class="t">${esc(x.titulo)}</span><span class="m">${esc(x.dono)}</span>`)));
    g.appendChild(ped);
  }
  const porDia = {}; p.semana.forEach(i => { porDia[i.modificado.slice(0, 10)] = (porDia[i.modificado.slice(0, 10)] || 0) + 1; });
  const dias = Array.from({ length: 7 }, (_, k) => { const d = new Date(); d.setDate(d.getDate() - (6 - k)); return d.toISOString().slice(0, 10); });
  const mx = Math.max(1, ...dias.map(d => porDia[d] || 0));
  g.appendChild(el("div", "bloco b-cheio", `<div class="sub">Atividade da semana</div><div class="barras">${dias.map((d, k) => `<div class="barra"><i style="--h:${Math.max(8, 100 * (porDia[d] || 0) / mx)}px;animation-delay:${k * .08}s"></i>${["dom", "seg", "ter", "qua", "qui", "sex", "sáb"][new Date(d + "T12:00").getDay()]}</div>`).join("")}</div>`));
  tela.appendChild(g);
  requestAnimationFrame(() => { const o = $("#hero-orbe"); if (o && typeof montarOrbe === "function") montarOrbe(o, { colors: ["#9c43fe", "#4cc2e9", "#101499"], hoverIntensity: 1, trail: 1, rotateOnHover: true, followCursor: true, backgroundColor: "#121a2c" }); });
  DADOS.categorias.filter(c => c.itens.length).forEach(c => tela.appendChild(fileira(c, false)));
}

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
  f.appendChild(topo);
  const t = el("div", "trilho" + (toda ? " grade-toda" : ""));
  if (!cat.itens.length) t.appendChild(el("div", "vazio", "Ainda não há nada aqui. Vai aparecer conforme a empresa aprender."));
  const itens = agrupar(cat);
  (toda ? itens : itens.slice(0, 12)).forEach((i, k) => t.appendChild(cartao(i, cat, k)));
  f.appendChild(t);
  return f;
}

function cartao(i, cat, k) {
  const [a, b] = paleta(i.titulo);
  const c = el("article", "cartao");
  c.style.animationDelay = (k * 0.04) + "s";
  const capa = i.capa ? `<img src="/arquivo?p=${encodeURIComponent(i.capa)}" alt="">` : "";
  c.innerHTML = `<div class="capa" style="--cor-a:${a};--cor-b:${b}">${capa}<div class="ico">${ICONES[cat.icone] || ""}</div><span class="cat">${esc(cat.titulo)}${i.nucleo ? " · núcleo" : ""}</span></div>
    <div class="cartao-corpo"><h3>${esc(i.titulo)}</h3><p>${esc(i.resumo)}</p>
    <div class="rodape"><span>${i.estado ? `<span class="tag ${classeEstado(i.estado)}">${esc(i.estado)}</span>` : esc(i.dono)}</span><span>${dataBR(i.data)}</span></div></div>`;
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
document.querySelectorAll(".rail-btn[data-ir], .abas [data-ir]").forEach(b => b.onclick = () => { TELA = b.dataset.ir; $("#busca").value = ""; render(); window.scrollTo({ top: 0, behavior: "smooth" }); });
$("#btn-atualizar").onclick = carregar;
$("#busca").addEventListener("input", () => render());
document.addEventListener("keydown", e => { if (e.key === "Escape") fechar(); if (e.key === "/" && document.activeElement !== $("#busca")) { e.preventDefault(); $("#busca").focus(); } });
document.querySelectorAll("[data-fechar]").forEach(x => x.onclick = fechar);
setInterval(() => { $("#relogio").textContent = new Date().toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" }); }, 1000);
$("#relogio").textContent = new Date().toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" });
function rota() { const h = new URLSearchParams(location.hash.slice(1)); if (h.get("tela")) TELA = h.get("tela"); if (DADOS) render(); if (h.get("doc")) abrir(h.get("doc")); }
window.addEventListener("hashchange", rota);
carregar().then(rota);
setInterval(carregar, 60000);
