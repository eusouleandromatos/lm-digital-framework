#!/usr/bin/env python3
"""Escritório virtual e CRM da empresa, em http://localhost:4321.

Uso:  python3 .lmdf/lmdf.py escritorio [--porta 4321] [--sem-abrir]

Lê as fichas dos agentes, o ponto e o estado da empresa. A única coisa que ele grava é o
CRM (escritorio/dados/crm.json), sempre pelo módulo crm.py, com as mesmas regras dos agentes.
Só aceita conexões deste computador e não fala com a internet. Parte do núcleo (.lmdf/escritorio/).
"""
import json
import re
import sys
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PASTA = Path(__file__).resolve().parent
RAIZ = PASTA.parent.parent if PASTA.parent.name == ".lmdf" else PASTA.parent
PONTO = RAIZ / "escritorio" / "dados" / "ponto.jsonl"
WEB = PASTA / "web"


def _porta():
    for i, arg in enumerate(sys.argv[1:], 1):
        if arg == "--porta" and i < len(sys.argv) - 1 and sys.argv[i + 1].isdigit():
            return int(sys.argv[i + 1])
        if arg.isdigit():
            return int(arg)
    return 4321


PORTA = _porta()
sys.path.insert(0, str(PASTA))
import crm  # noqa: E402  (mesma base e mesmas regras dos agentes)
TIPOS = {".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".svg": "image/svg+xml", ".html": "text/html; charset=utf-8"}
HOSTS_OK = {f"localhost:{PORTA}", f"127.0.0.1:{PORTA}"}
SEM_SINAL = timedelta(minutes=90)  # "entrou" e não saiu há mais que isso: considera ocioso


def ler_ficha(pasta):
    texto = (pasta / "ficha.md").read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---", texto, re.S)
    dados = {}
    if m:
        for linha in m.group(1).splitlines():
            if ":" in linha and not linha.startswith(" "):
                k, v = linha.split(":", 1)
                v = v.split("#")[0].strip().strip('"')
                dados[k.strip()] = v
    entrega = re.search(r"## O que entrega\n(.*?)\n##", texto, re.S)
    dados["entrega"] = re.sub(r"\*\*|`", "", entrega.group(1).strip().splitlines()[0].lstrip("- ").strip()) if entrega else ""
    return dados


def ler_ponto():
    if not PONTO.exists():
        return []
    eventos = []
    for linha in PONTO.read_text(encoding="utf-8").splitlines():
        try:
            eventos.append(json.loads(linha))
        except json.JSONDecodeError:
            pass
    return eventos


def secao(texto, titulo):
    m = re.search(rf"## {titulo}\n(.*?)(\n## |\Z)", texto, re.S)
    if not m:
        return []
    itens = []
    for linha in m.group(1).strip().splitlines():
        linha = linha.strip()
        if linha.startswith("- "):
            itens.append(re.sub(r"\*\*|`", "", linha[2:]))
        elif linha and not itens:
            itens.append(re.sub(r"\*\*|`", "", linha))
    return itens


def montar_estado():
    agora = datetime.now().astimezone()
    eventos = ler_ponto()
    ultimo = {}
    for e in eventos:
        ultimo[e["agente"]] = e

    agentes = []
    for pasta in sorted((RAIZ / "agentes").iterdir()):
        if pasta.name.startswith("_") or not (pasta / "ficha.md").exists():
            continue
        f = ler_ficha(pasta)
        if f.get("status") != "ativo":
            continue
        e = ultimo.get(pasta.name)
        situacao, tarefa, desde = "ocioso", "", None
        if e:
            desde = e["quando"]
            quando = datetime.fromisoformat(e["quando"])
            if e["evento"] == "entrar" and agora - quando < SEM_SINAL:
                situacao, tarefa = "trabalhando", e["texto"]
            elif e["evento"] == "travado":
                situacao, tarefa = "travado", e["texto"]
            else:
                tarefa = e["texto"]
        agentes.append({
            "iniciais": "".join(p[0] for p in f.get("nome", pasta.name).split()[:2]).upper(),
            "id": pasta.name,
            "nome": f.get("nome", pasta.name),
            "cargo": f.get("sigla") or f.get("cargo", ""),
            "cargo_longo": f.get("cargo", ""),
            "area": f.get("area", ""),
            "reporta_a": f.get("reporta_a", ""),
            "entrega": f.get("entrega", ""),
            "situacao": situacao,
            "tarefa": tarefa,
            "desde": desde,
        })

    estado_txt = (RAIZ / "memoria" / "estado.md").read_text(encoding="utf-8") if (RAIZ / "memoria" / "estado.md").exists() else ""
    for a in agentes:
        a["correcoes"] = ler_correcoes(a["id"])
    rotinas, ciclos = rotinas_de_hoje(agentes, eventos, agora)
    return {
        "agora": agora.isoformat(timespec="seconds"),
        "rotinas_hoje": rotinas,
        "ciclos": ciclos,
        "precisa": precisa_de_voce(estado_txt, agentes),
        "vagas": ler_vagas(agentes),
        "agentes": agentes,
        "eventos": list(reversed(eventos[-40:])),
        "pendencias": secao(estado_txt, "Pendências")[:6],
        "proximo_passo": " ".join(secao(estado_txt, "Próximo passo"))[:400],
    }


# ---------- Escritório: rotinas do dia, o que precisa do Fundador, vagas e memória ----------
DIAS_SEMANA = {"segunda": [1], "terça": [2], "terca": [2], "quarta": [3], "quinta": [4], "sexta": [5], "sábado": [6], "domingo": [7]}


def ler_rotinas():
    """Lê a agenda de organizacao/rotinas/README.md (a mesma que as automações seguem)."""
    arq = RAIZ / "organizacao" / "rotinas" / "README.md"
    if not arq.exists():
        return []
    rotinas = []
    for linha in arq.read_text(encoding="utf-8").splitlines():
        cel = [c.strip() for c in linha.strip().strip("|").split("|")]
        if len(cel) < 3 or cel[0] in ("Quando", "") or set(cel[0]) <= set("-: "):
            continue
        quando, nome, quem = cel[0], re.sub(r"\*\*|`", "", cel[1]), cel[2]
        q = quando.lower()
        if q.startswith("seg a sex"):
            dias, mes = [1, 2, 3, 4, 5], None
        elif q.startswith("dia "):
            m = re.match(r"dia (\d+)", q)
            dias, mes = None, int(m.group(1)) if m else 1
        else:
            dias, mes = DIAS_SEMANA.get(q.split(",")[0].strip(), []), None
        ciclo = re.search(r"a cada (\d+) min", q)
        horas = [f"{int(h):02d}:{m or '00'}" for h, m in re.findall(r"(\d{1,2})h(\d{2})?", quando)]
        rotinas.append({"nome": nome, "quem": quem, "dias": dias, "dia_mes": mes, "horas": horas,
                        "ciclo_min": int(ciclo.group(1)) if ciclo else None, "arquivo": cel[3].strip("` ") if len(cel) > 3 else ""})
    return rotinas


def quem_ids(texto, agentes):
    """'CEO, CRO e CMO' → ids dos agentes; 'todos os diretores' → todos os ativos."""
    if "todos" in texto.lower():
        return [a["id"] for a in agentes]
    siglas = set(re.findall(r"[A-Z]{2,5}", texto))
    return [a["id"] for a in agentes if (a["cargo"] in siglas) or (a["id"].upper() in siglas)]


def rotinas_de_hoje(agentes, eventos, agora):
    hoje, dia = agora.date(), agora.isoweekday()
    nomes = {a["id"]: a["nome"].split(" ")[0] for a in agentes}
    trabalhando = {a["id"] for a in agentes if a["situacao"] == "trabalhando"}
    saidas = [(datetime.fromisoformat(e["quando"]), e["agente"]) for e in eventos if e.get("evento") == "sair"]
    itens, ciclos = [], []
    for r in ler_rotinas():
        vale = (r["dias"] and dia in r["dias"]) or (r["dia_mes"] and hoje.day == r["dia_mes"])
        if not vale:
            continue
        ids = quem_ids(r["quem"], agentes)
        quem_txt = ", ".join(nomes[i] for i in ids) or r["quem"]
        if r["ciclo_min"]:
            ini, fim = (r["horas"] + ["08:00", "19:00"])[:2]
            dentro = ini <= agora.strftime("%H:%M") < fim
            feitos = sum(1 for q, a in saidas if q.date() == hoje and a in ids)
            ciclos.append({"nome": r["nome"], "quem": quem_txt, "janela": f"{ini} às {fim}", "a_cada": r["ciclo_min"], "ativo": dentro, "registros_hoje": feitos})
            continue
        for h in r["horas"]:
            inicio = datetime.fromisoformat(f"{hoje.isoformat()}T{h}").astimezone()
            fim = inicio + timedelta(hours=3)
            feito = any(inicio <= q <= fim and a in ids for q, a in saidas)
            if feito:
                st = "feita"
            elif inicio <= agora < fim and (trabalhando & set(ids)):
                st = "agora"
            elif agora > inicio + timedelta(hours=1):
                st = "sem_registro"
            else:
                st = "proxima"
            itens.append({"hora": h, "nome": r["nome"], "quem": quem_txt, "ids": ids, "situacao": st})
    itens.sort(key=lambda x: x["hora"])
    return itens, ciclos


def ler_vagas(agentes):
    """Cargos do catálogo ainda não ativados, por área (no máximo 2 por sala)."""
    arq = RAIZ / "organizacao" / "catalogo-de-cargos.md"
    if not arq.exists():
        return {}
    ativos = {a["nome"] for a in agentes}
    areas = {a["area"] for a in agentes}
    vagas, area = {}, None
    for linha in arq.read_text(encoding="utf-8").splitlines():
        m = re.match(r"## Área · (.+)", linha)
        if m:
            area = m.group(1).strip()
            continue
        cel = [c.strip() for c in linha.strip().strip("|").split("|")]
        if area in areas and len(cel) == 4 and cel[-1] == "disponível" and cel[0] not in ativos:
            if len(vagas.setdefault(area, [])) < 2:
                vagas[area].append(cel[1])
    return vagas


def ler_correcoes(agente_id):
    arq = RAIZ / "agentes" / agente_id / "memoria.md"
    if not arq.exists():
        return []
    m = re.search(r"## Correções do Fundador\n(.*?)(\n## |\Z)", arq.read_text(encoding="utf-8"), re.S)
    linhas = [l[2:].strip() for l in (m.group(1).splitlines() if m else []) if l.startswith("- ")]
    return [re.sub(r"\*\*|`", "", l)[:260] for l in linhas[-3:]][::-1]


def precisa_de_voce(estado_txt, agentes):
    itens = []
    try:
        ps = crm.carregar()["prospects"]
    except Exception:
        ps = []
    hoje = datetime.now().astimezone().date().isoformat()
    prontas = [p for p in ps if p["etapa"] == "pronta"]
    if prontas:
        itens.append({"n": len(prontas), "titulo": "Mensagem esperando seu ok" if len(prontas) == 1 else "Mensagens esperando seu ok",
                      "detalhe": "Caixa de aprovação · " + ", ".join(p.get("nome") or "@" + p["id"] for p in prontas[:2]), "link": "/crm"})
    for p in [p for p in ps if p["etapa"] == "reuniao_proposta"][:2]:
        itens.append({"n": 1, "titulo": f"Confirmar horário · {(p.get('nome') or '@' + p['id']).split(' ')[0]}",
                      "detalhe": p.get("proximo_passo") or "Reunião proposta", "link": "/crm#agenda"})
    atrasados = [p for p in ps if p.get("proximo_em") and p["proximo_em"] < hoje and p["etapa"] in crm.CADENCIA]
    if atrasados:
        itens.append({"n": len(atrasados), "titulo": "Toques atrasados na régua", "detalhe": "Abrir o CRM e ver quem ficou para trás", "link": "/crm"})
    for a in agentes:
        if a["situacao"] == "travado":
            itens.append({"n": 1, "titulo": f"{a['nome'].split(' ')[0]} travou", "detalhe": a["tarefa"] or "Ver o diário", "link": ""})
    for linha in secao(estado_txt, "Aguardando o Fundador")[:3]:
        itens.append({"n": 1, "titulo": linha[:90] + ("…" if len(linha) > 90 else ""), "detalhe": "Do estado da empresa", "link": ""})
    return itens[:6]


def montar_crm():
    dados = crm.carregar()
    agora = datetime.now().astimezone()
    prospects = dados["prospects"]

    # Agenda do Fundador: dias e horas de escritorio/config.json (padrão: terça a sexta, 10h e 14h)
    marcadas = {p.get("reuniao_em", "")[:16]: p for p in prospects if p.get("reuniao_em") and p["etapa"] in ("reuniao_marcada", "cliente")}
    propostos = {}
    for p in prospects:
        if p["etapa"] == "reuniao_proposta":
            for h in filter(None, p.get("horarios_propostos", "").split(",")):
                propostos[h.strip()[:16]] = p
    agenda, dia = [], agora.date()
    while len(agenda) < 16:
        if dia.isoweekday() in crm.AGENDA_DIAS:
            for hora in crm.AGENDA_HORAS:
                inicio = datetime.fromisoformat(f"{dia.isoformat()}T{hora}").astimezone()
                if inicio > agora:
                    chave = f"{dia.isoformat()}T{hora}"
                    p, q = marcadas.get(chave), propostos.get(chave)
                    agenda.append({"quando": chave, "com": f"@{p['id']}" if p else None, "proposto": f"@{q['id']}" if q and not p else None})
        dia += timedelta(days=1)

    conta = {e: sum(1 for p in prospects if p["etapa"] == e) for e in crm.IDS}
    passou = lambda *etapas: sum(conta[e] for e in etapas)
    abordados = passou(*crm.CADENCIA, "respondeu", "reuniao_proposta", "reuniao_marcada", "cliente", "perdido")
    responderam = passou("respondeu", "reuniao_proposta", "reuniao_marcada", "cliente")
    reunioes = passou("reuniao_marcada", "cliente")
    hoje = agora.date().isoformat()
    return {
        "agora": agora.isoformat(timespec="seconds"),
        "etapas": [{"id": i, "nome": n, "desc": d} for i, n, d in crm.ETAPAS],
        "prospects": prospects,
        "numeros": {
            "abordados": abordados, "responderam": responderam, "reunioes": reunioes,
            "aguardando_aprovacao": conta["pronta"],
            "acoes_hoje": sum(1 for p in prospects if p.get("proximo_em") and p["proximo_em"] <= hoje and p["etapa"] not in ("cliente", "perdido")),
        },
        "agenda": agenda,
        "agenda_dias": crm.AGENDA_DIAS,
        "agenda_horas": crm.AGENDA_HORAS,
        "cadencia": crm.CADENCIA,
        "origens": crm.ORIGENS,
        "temperaturas": crm.TEMPERATURAS,
        "responsaveis": [{"id": k, "nome": v} for k, v in crm.RESPONSAVEIS.items()],
    }


def dados_da_empresa():
    """Nome da empresa e do Fundador para a tela (empresa/cadastro.md; senão, o nome da pasta)."""
    empresa, fundador = RAIZ.name, "Fundador"
    cad = RAIZ / "empresa" / "cadastro.md"
    if cad.exists():
        t = cad.read_text(encoding="utf-8")
        m = re.search(r"\*\*Empresa:\*\*\s*(.+)", t)
        if m and "a definir" not in m.group(1):
            empresa = m.group(1).strip()
        m = re.search(r"\*\*Fundador e Presidente:\*\*\s*(.+)", t)
        if m and "a definir" not in m.group(1):
            fundador = m.group(1).strip()
    iniciais = "".join(p[0] for p in re.sub(r"[^\wÀ-ú ]", " ", empresa).split()[:2]).upper() or "LM"
    return {"empresa": empresa, "fundador": fundador.split(" ")[0], "iniciais": iniciais}


def pagina(nome):
    html = (WEB / nome).read_text(encoding="utf-8")
    d = dados_da_empresa()
    for k, v in d.items():
        html = html.replace("{{" + k.upper() + "}}", v.replace("<", "&lt;"))
    return html.encode("utf-8")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def responder(self, corpo, tipo, status=200):
        self.send_response(status)
        self.send_header("Content-Type", tipo)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(corpo)

    def json(self, obj, status=200):
        self.responder(json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8", status)

    def do_GET(self):
        caminho = self.path.split("?")[0]
        if caminho == "/api/escritorio":
            try:
                self.json(montar_estado())
            except Exception as erro:  # mostra o erro em vez de derrubar o servidor
                self.json({"erro": str(erro)}, 500)
        elif caminho == "/api/crm":
            try:
                self.json(montar_crm())
            except Exception as erro:
                self.json({"erro": str(erro)}, 500)
        elif caminho in ("/crm", "/crm.html"):
            self.responder(pagina("crm.html"), "text/html; charset=utf-8")
        elif caminho.startswith("/web/"):
            alvo = (WEB / caminho[len("/web/"):]).resolve()
            if WEB.resolve() in alvo.parents and alvo.is_file() and alvo.suffix in TIPOS:
                self.responder(alvo.read_bytes(), TIPOS[alvo.suffix])
            else:
                self.responder(b"nao encontrado", "text/plain", 404)
        elif caminho in ("/", "/index.html", "/escritorio"):
            self.responder(pagina("escritorio.html"), "text/html; charset=utf-8")
        else:
            self.responder(b"nao encontrado", "text/plain", 404)

    # ---- gravação (só a tela deste computador) ----
    def pedido_seguro(self):
        """Barra pedido de outro site: só aceita JSON vindo da própria página em localhost."""
        if self.headers.get("Host", "") not in HOSTS_OK:
            return "Host não permitido."
        origem = self.headers.get("Origin")
        if origem and origem.split("://", 1)[-1] not in HOSTS_OK:
            return "Origem não permitida."
        if not self.headers.get("Content-Type", "").startswith("application/json"):
            return "Envie JSON."
        if self.headers.get("X-CRM") != "1":
            return "Cabeçalho do CRM ausente."
        return None

    def ler_corpo(self):
        tamanho = int(self.headers.get("Content-Length") or 0)
        if tamanho > 64 * 1024:
            raise crm.ErroCRM("Pedido grande demais.")
        corpo = self.rfile.read(tamanho) if tamanho else b"{}"
        try:
            return json.loads(corpo or b"{}")
        except json.JSONDecodeError:
            raise crm.ErroCRM("JSON inválido.")

    def gravar(self, acao):
        problema = self.pedido_seguro()
        if problema:
            return self.json({"erro": problema}, 403)
        try:
            corpo = self.ler_corpo()
            with crm.editar() as dados:
                p = acao(dados, corpo)
            self.json({"ok": True, "prospect": p})
        except crm.ErroCRM as e:
            self.json({"erro": str(e)}, 400)
        except Exception as e:
            self.json({"erro": f"Falha ao gravar: {e}"}, 500)

    def do_POST(self):
        caminho = self.path.split("?")[0]
        if caminho == "/api/crm/prospects":
            def acao(dados, c):
                campos = {k: c.get(k) for k in ("nome", "nicho", "whatsapp", "site", "threads") if c.get(k)}
                p = crm.novo(dados, c.get("arroba", ""), campos, c.get("etapa") or "pronta", "fundador", c.get("origem") or "Instagram")
                if c.get("responsavel"):
                    p["responsavel"] = crm.conferir_campo("responsavel", c["responsavel"])
                return p
            return self.gravar(acao)
        self.json({"erro": "Rota não encontrada."}, 404)

    def do_PATCH(self):
        caminho = self.path.split("?")[0]
        m = re.fullmatch(r"/api/crm/prospects/([a-z0-9._]{1,30})", caminho)
        if m:
            return self.gravar(lambda dados, c: crm.atualizar(dados, m.group(1), c, "fundador"))
        self.json({"erro": "Rota não encontrada."}, 404)


if __name__ == "__main__":
    servidor = ThreadingHTTPServer(("127.0.0.1", PORTA), Handler)
    print(f"Escritório virtual em http://localhost:{PORTA}  (CRM em /crm; Ctrl+C para parar)")
    if "--sem-abrir" not in sys.argv:
        import webbrowser
        webbrowser.open(f"http://localhost:{PORTA}")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
