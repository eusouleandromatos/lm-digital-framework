#!/usr/bin/env python3
"""CRM de prospecção da empresa: a base única do kanban de http://localhost:4321/crm.

Os agentes (pela linha de comando) e o Fundador (pela tela) gravam no MESMO arquivo,
escritorio/dados/crm.json, sempre por este módulo. Assim as regras valem para todos
e uma edição na tela já vale para o time inteiro. Parte do núcleo (.lmdf/escritorio/);
os dados ficam na pasta da empresa (escritorio/dados/) e nunca são trocados na atualização.

Ajustes da empresa (opcional): escritorio/config.json com as chaves
  agenda_dias (ex.: [2,3,4,5] = terça a sexta), agenda_horas (ex.: ["10:00","14:00"]),
  palavras_proibidas (ex.: ["tu","teu","tua"]) e origens.

Uso:
  python3 .lmdf/escritorio/crm.py etapas
  python3 .lmdf/escritorio/crm.py migrar                   (converte etapas antigas para a régua de cadência)
  python3 .lmdf/escritorio/crm.py listar [--etapa ETAPA]
  python3 .lmdf/escritorio/crm.py ver @perfil
  python3 .lmdf/escritorio/crm.py existe @perfil          (sai com código 0 se já existe)
  python3 .lmdf/escritorio/crm.py novo @perfil --nome "..." --nicho "..." [--seguidores N] [--bio "..."]
         [--post URL] [--diagnostico "..."] [--angulo "..."] [--mensagem "..."] [--etapa pronta] [--por sdr]
         [--origem Instagram|Threads|WhatsApp|Indicação|Site|Outro]   (padrão: Instagram)
         [--site URL] [--whatsapp "+55 ..."] [--threads @perfil]   (viram os ícones clicáveis do card)
  python3 .lmdf/escritorio/crm.py mover @perfil ETAPA --texto "o que aconteceu" [--por cro]
         [--proximo "próximo passo"] [--em AAAA-MM-DD] [--reuniao "AAAA-MM-DDTHH:MM"]
  python3 .lmdf/escritorio/crm.py nota @perfil "texto" [--por cro]
  python3 .lmdf/escritorio/crm.py campo @perfil CAMPO "valor"   (nome, nicho, whatsapp, mensagem, angulo...)
  python3 .lmdf/escritorio/crm.py campo @perfil horarios_propostos "2026-12-01T10:00,2026-12-01T14:00"
"""
import argparse
import fcntl
import json
import os
import re
import sys
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from pathlib import Path

# Onde está a empresa: este código mora em .lmdf/escritorio/ (núcleo) ou em escritorio/ (instalações antigas).
_AQUI = Path(__file__).resolve().parent
RAIZ = _AQUI.parent.parent if _AQUI.parent.name == ".lmdf" else _AQUI.parent
PASTA_DADOS = RAIZ / "escritorio" / "dados"
# CRM_ARQUIVO só existe para os testes rodarem numa cópia, sem tocar na base real.
ARQUIVO = Path(os.environ.get("CRM_ARQUIVO") or PASTA_DADOS / "crm.json")


def ler_config():
    """Ajustes da empresa em escritorio/config.json (opcional)."""
    arq = Path(os.environ.get("CRM_CONFIG") or RAIZ / "escritorio" / "config.json")
    try:
        return json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {}
    except json.JSONDecodeError:
        return {}


CONFIG = ler_config()


def _frontmatter(texto):
    m = re.match(r"---\n(.*?)\n---", texto, re.S)
    dados = {}
    if m:
        for linha in m.group(1).splitlines():
            if ":" in linha and not linha.startswith(" "):
                k, v = linha.split(":", 1)
                dados[k.strip()] = v.split("#")[0].strip().strip('"')
    return dados


def ler_responsaveis():
    """Quem pode ser dono de um card: os agentes ativos (pasta em agentes/) e o Fundador."""
    r = {}
    pasta = RAIZ / "agentes"
    if pasta.is_dir():
        for p in sorted(pasta.iterdir()):
            f = p / "ficha.md"
            if p.name.startswith("_") or not f.exists():
                continue
            d = _frontmatter(f.read_text(encoding="utf-8"))
            if d.get("status", "ativo") != "ativo":
                continue
            nome = (d.get("nome") or p.name).split(" ")[0]
            r[p.name] = f"{nome} ({d.get('sigla') or d.get('cargo') or p.name})"
    fundador = "Fundador"
    cad = RAIZ / "empresa" / "cadastro.md"
    if cad.exists():
        m = re.search(r"\*\*Fundador e Presidente:\*\*\s*(.+)", cad.read_text(encoding="utf-8"))
        if m and "a definir" not in m.group(1):
            fundador = m.group(1).strip().split(" ")[0]
    r["fundador"] = f"{fundador} (Fundador)"
    if "ceo" not in r:
        r = {"ceo": "CEO", **r}
    return r
TRAVA = ARQUIVO.with_suffix(".lock")

# Fluxo de cadência (régua oficial de toques, decisão do Fundador de 27/11/2026)
ETAPAS = [
    ("pronta", "A contatar / Pronta", "Raio-X feito, pronta para envio"),
    ("d1_abertura", "D1 · Abertura", "Primeira abordagem enviada"),
    ("d2_follow", "D2 · Follow (48h)", "Toque 2 amigável depois de 48h"),
    ("d3_valor", "D3 · Valor (72h)", "Toque 3 com gancho de dor depois de 72h"),
    ("d7_breakup", "D7 · Despedida (7d)", "Último toque, despedida elegante"),
    ("respondeu", "Respondeu", "Respondeu em qualquer momento; a régua para"),
    ("reuniao_proposta", "Reunião proposta", "Horários oferecidos"),
    ("reuniao_marcada", "Reunião marcada", "Dia e hora fechados"),
    ("cliente", "Virou cliente", "Fechado 🏆"),
    ("perdido", "Perdido", "Sem resposta depois do D7 ou descartado"),
]
IDS = [e[0] for e in ETAPAS]
CADENCIA = ["d1_abertura", "d2_follow", "d3_valor", "d7_breakup"]
# Etapas antigas → novas. Vale para a base gravada e para comandos antigos dos agentes.
LEGADO = {"abordado": "d1_abertura", "conversa": "respondeu", "reuniao_feita": "reuniao_marcada"}
NOME_LEGADO = {"abordado": "Abordado", "conversa": "Em conversa", "reuniao_feita": "Reunião feita"}
NOME_ETAPA = {**NOME_LEGADO, **{i: n for i, n, _ in ETAPAS}}
# Ao entrar numa etapa da régua: em quantos dias vence o próximo toque e qual é ele
PRAZOS = {
    "d1_abertura": (2, "Enviar D2 · follow amigável (48h)"),
    "d2_follow": (1, "Enviar D3 · gancho de valor (72h)"),
    "d3_valor": (4, "Enviar D7 · despedida (7 dias)"),
    "d7_breakup": (None, "Sem resposta? Mover para Perdido"),
    "respondeu": (None, "Responder e propor reunião"),
    "cliente": (None, ""),
    "perdido": (None, ""),
}
# De onde o lead veio (o ícone em círculo no card)
ORIGENS = CONFIG.get("origens") or ["Instagram", "Threads", "WhatsApp", "Indicação", "Site", "Outro"]
AGENDA_DIAS = CONFIG.get("agenda_dias") or [2, 3, 4, 5]          # 1 = segunda … 7 = domingo
AGENDA_HORAS = CONFIG.get("agenda_horas") or ["10:00", "14:00"]
TEMPERATURAS = ["quente", "morno", "frio"]
RESPONSAVEIS = ler_responsaveis()
CAMPOS_LIVRES = {"nome", "nicho", "seguidores", "bio", "post", "diagnostico", "angulo", "mensagem", "whatsapp",
                 "cidade", "proximo_passo", "proximo_em", "reuniao_em", "responsavel", "horarios_propostos", "origem",
                 "site", "threads", "temperatura", "cliente"}
# Campos que a tela pode mudar (o resto é trabalho dos agentes)
CAMPOS_TELA = {"nome", "nicho", "whatsapp", "site", "threads", "origem", "proximo_passo", "proximo_em", "responsavel",
               "temperatura", "cliente", "reuniao_em", "mensagem"}

# Palavras que a marca não usa em mensagem (escritorio/config.json → palavras_proibidas). Sem config, nada é barrado.
_PROIBIDAS = [re.escape(p) for p in CONFIG.get("palavras_proibidas") or []]
PROIBIDAS = re.compile(r"(?<![\wÀ-ú])(" + "|".join(_PROIBIDAS) + r")(?![\wÀ-ú])", re.IGNORECASE) if _PROIBIDAS else None


class ErroCRM(ValueError):
    """Pedido recusado pelas regras do CRM. A mensagem explica o porquê, em português."""


def agora():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def etapa_valida(etapa):
    """Aceita o nome novo ou o antigo (abordado, conversa, reuniao_feita) e devolve o novo."""
    etapa = LEGADO.get(etapa, etapa)
    if etapa not in IDS:
        raise ErroCRM(f"Etapa inválida. Use: {', '.join(IDS)}.")
    return etapa


def migrar(dados):
    """Leva cards de etapas antigas para a régua nova. O histórico fica como foi escrito."""
    mudou = 0
    for p in dados.get("prospects", []):
        if p.get("etapa") in LEGADO:
            antiga = p["etapa"]
            p["etapa"] = LEGADO[antiga]
            p.setdefault("historico", []).append({"quando": agora(), "etapa": p["etapa"],
                "texto": f"Etapa antiga '{NOME_LEGADO[antiga]}' convertida para '{NOME_ETAPA[p['etapa']]}' (régua de cadência)", "por": "sistema"})
            mudou += 1
    return mudou


def aplicar_prazo(p, etapa, base=None):
    """Grava o próximo toque da régua ao entrar numa etapa (ex.: D1 → D2 em 2 dias)."""
    if etapa not in PRAZOS:
        return
    dias, passo = PRAZOS[etapa]
    base = base or date.today()
    p["proximo_em"] = (base + timedelta(days=dias)).isoformat() if dias is not None else ""
    p["proximo_passo"] = passo


def carregar():
    if not ARQUIVO.exists():
        return {"prospects": []}
    dados = json.loads(ARQUIVO.read_text(encoding="utf-8"))
    migrar(dados)  # quem ler a base já vê a régua nova, mesmo antes de alguém gravar
    return dados


def salvar(dados):
    ARQUIVO.parent.mkdir(parents=True, exist_ok=True)
    tmp = ARQUIVO.with_suffix(".tmp")
    tmp.write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(ARQUIVO)


@contextmanager
def editar():
    """Trava o arquivo, entrega os dados e grava no fim. Agentes e tela nunca se atropelam."""
    TRAVA.parent.mkdir(parents=True, exist_ok=True)
    with open(TRAVA, "w") as trava:
        fcntl.flock(trava, fcntl.LOCK_EX)
        try:
            dados = carregar()
            yield dados
            salvar(dados)
        finally:
            fcntl.flock(trava, fcntl.LOCK_UN)


def chave(arroba):
    k = (arroba or "").strip().lstrip("@").lower()
    if not re.fullmatch(r"[a-z0-9._]{1,30}", k):
        raise ErroCRM("O @ precisa ser um perfil do Instagram válido (letras, números, ponto e sublinhado).")
    return k


def achar(dados, arroba):
    k = chave(arroba)
    return next((p for p in dados["prospects"] if p["id"] == k), None)


def conferir_texto(texto):
    if not PROIBIDAS:
        return
    achou = sorted({m.group(0).lower() for m in PROIBIDAS.finditer(texto or "")})
    if achou:
        raise ErroCRM(f"Texto com {', '.join(achou)}: palavra que a marca não usa (escritorio/config.json). Reescreva.")


def conferir_campo(campo, valor):
    """Valida um campo antes de gravar. Devolve o valor limpo."""
    if campo not in CAMPOS_LIVRES:
        raise ErroCRM(f"Campo inválido: {campo}.")
    if isinstance(valor, str):
        valor = valor.strip()
        if len(valor) > 2000:
            raise ErroCRM(f"O campo {campo} passou de 2.000 caracteres.")
    if campo == "mensagem":
        conferir_texto(valor)
    if campo == "origem" and valor not in ORIGENS:
        raise ErroCRM(f"Origem inválida. Use: {', '.join(ORIGENS)}.")
    if campo == "temperatura" and valor not in TEMPERATURAS + [""]:
        raise ErroCRM("Temperatura inválida. Use: quente, morno ou frio.")
    if campo == "responsavel" and valor not in RESPONSAVEIS:
        raise ErroCRM("Responsável inválido.")
    if campo == "cliente":
        valor = bool(valor)
    if campo == "proximo_em" and valor:
        try:
            date.fromisoformat(valor)
        except ValueError:
            raise ErroCRM("Data do próximo passo inválida (use AAAA-MM-DD).")
    if campo == "reuniao_em" and valor and not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}", valor):
        raise ErroCRM("Horário da reunião inválido (use AAAA-MM-DDTHH:MM).")
    if campo == "site" and valor and not re.match(r"^https?://", valor, re.I):
        valor = "https://" + valor
    if campo == "threads" and valor:
        valor = "@" + valor.strip().lstrip("@")
    return valor


# ---------- Operações (usadas pela linha de comando e pela tela) ----------

def novo(dados, arroba, campos=None, etapa="pronta", por="ceo", origem="Instagram"):
    campos = campos or {}
    k = chave(arroba)
    if achar(dados, k):
        raise ErroCRM(f"@{k} já está no CRM. Não aborde duas vezes.")
    etapa = etapa_valida(etapa)
    p = {"id": k, "origem": conferir_campo("origem", origem or "Instagram"), "etapa": etapa, "criado_em": agora(),
         "responsavel": por if por in RESPONSAVEIS else next(iter(RESPONSAVEIS)), "historico": []}
    for campo, valor in campos.items():
        if valor not in (None, ""):
            p[campo] = conferir_campo(campo, valor)
    p["historico"].append({"quando": agora(), "etapa": etapa, "texto": "Entrou no CRM", "por": por})
    if etapa in PRAZOS and not campos.get("proximo_em"):
        aplicar_prazo(p, etapa)
    dados["prospects"].append(p)
    return p


def mover(dados, arroba, etapa, texto="", por="ceo", proximo=None, em=None, reuniao=None):
    p = achar(dados, arroba)
    if not p:
        raise ErroCRM(f"@{chave(arroba)} não está no CRM.")
    etapa = etapa_valida(etapa)
    if etapa != p["etapa"]:
        aplicar_prazo(p, etapa)
    p["etapa"] = etapa
    if proximo is not None: p["proximo_passo"] = conferir_campo("proximo_passo", proximo)
    if em is not None: p["proximo_em"] = conferir_campo("proximo_em", em)
    if reuniao is not None: p["reuniao_em"] = reuniao
    p["historico"].append({"quando": agora(), "etapa": etapa, "texto": texto, "por": por})
    return p


def nota(dados, arroba, texto, por="ceo"):
    p = achar(dados, arroba)
    if not p:
        raise ErroCRM(f"@{chave(arroba)} não está no CRM.")
    texto = (texto or "").strip()
    if not texto:
        raise ErroCRM("A nota está vazia.")
    p["historico"].append({"quando": agora(), "etapa": p["etapa"], "texto": texto[:2000], "por": por})
    return p


def atualizar(dados, arroba, mudancas, por="fundador"):
    """Aplica uma edição feita na tela: campos, troca de etapa e nota, tudo validado antes de gravar."""
    p = achar(dados, arroba)
    if not p:
        raise ErroCRM(f"@{chave(arroba)} não está no CRM.")
    limpos = {}
    for campo, valor in (mudancas.get("campos") or {}).items():
        if campo not in CAMPOS_TELA:
            raise ErroCRM(f"O campo {campo} não pode ser editado pela tela.")
        limpos[campo] = conferir_campo(campo, valor)
    etapa = mudancas.get("etapa")
    if etapa is not None:
        etapa = etapa_valida(etapa)
    texto_nota = (mudancas.get("nota") or "").strip()
    # tudo validado: agora grava
    alterados = [c for c, v in limpos.items() if p.get(c) != v]
    p.update(limpos)
    if limpos.get("cliente") and (etapa or p["etapa"]) != "cliente":
        etapa = "cliente"
    if etapa and etapa != p["etapa"]:
        de = NOME_ETAPA[p["etapa"]]
        # o prazo automático só vale se a pessoa não escolheu uma data na mesma edição
        if "proximo_em" not in limpos:
            aplicar_prazo(p, etapa)
        p["etapa"] = etapa
        p["historico"].append({"quando": agora(), "etapa": etapa, "texto": mudancas.get("motivo") or f"Movido de {de} para {NOME_ETAPA[etapa]}", "por": por})
    if alterados:
        nomes = ", ".join(c.replace("_", " ") for c in alterados)
        p["historico"].append({"quando": agora(), "etapa": p["etapa"], "texto": f"Editou: {nomes}", "por": por})
    if texto_nota:
        nota(dados, arroba, texto_nota, por)
    return p


# ---------- Linha de comando (agentes) ----------

def erro(msg):
    print(msg)
    sys.exit(1)


def main():
    ap = argparse.ArgumentParser(description="CRM de prospecção")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("etapas")
    sub.add_parser("migrar")
    l = sub.add_parser("listar"); l.add_argument("--etapa")
    v = sub.add_parser("ver"); v.add_argument("arroba")
    e = sub.add_parser("existe"); e.add_argument("arroba")
    n = sub.add_parser("novo"); n.add_argument("arroba")
    for c in ("nome", "nicho", "seguidores", "bio", "post", "diagnostico", "angulo", "mensagem", "cidade", "site", "whatsapp", "threads"):
        n.add_argument("--" + c, default="")
    n.add_argument("--etapa", default="pronta"); n.add_argument("--por", default="ceo")
    n.add_argument("--origem", default="Instagram", help="De onde veio: " + ", ".join(ORIGENS))
    m = sub.add_parser("mover"); m.add_argument("arroba"); m.add_argument("etapa")
    m.add_argument("--texto", default=""); m.add_argument("--por", default="ceo")
    m.add_argument("--proximo"); m.add_argument("--em"); m.add_argument("--reuniao")
    t = sub.add_parser("nota"); t.add_argument("arroba"); t.add_argument("texto"); t.add_argument("--por", default="ceo")
    c = sub.add_parser("campo"); c.add_argument("arroba"); c.add_argument("campo"); c.add_argument("valor")
    a = ap.parse_args()

    try:
        if a.cmd == "etapas":
            for i, nome, desc in ETAPAS:
                print(f"{i:18} {nome} · {desc}")
            return
        if a.cmd == "migrar":
            with editar() as dados:
                pass  # carregar() já migra; editar() grava
            print("Base conferida: etapas antigas convertidas para a régua de cadência.")
            return
        if a.cmd in ("listar", "existe", "ver"):
            dados = carregar()
            if a.cmd == "listar":
                filtro = LEGADO.get(a.etapa, a.etapa) if a.etapa else None
                for p in dados["prospects"]:
                    if not filtro or p["etapa"] == filtro:
                        print(f"@{p['id']:28} {p['etapa']:17} [{p.get('origem','?')}] {p.get('nome','')} · {p.get('nicho','')} · próximo: {p.get('proximo_passo','')} {p.get('proximo_em','')}")
            elif a.cmd == "existe":
                sys.exit(0 if achar(dados, a.arroba) else 1)
            else:
                p = achar(dados, a.arroba) or erro("Não existe no CRM.")
                print(json.dumps(p, ensure_ascii=False, indent=1))
            return
        with editar() as dados:
            if a.cmd == "novo":
                campos = {c: getattr(a, c) for c in ("nome", "nicho", "seguidores", "bio", "post", "diagnostico", "angulo", "mensagem", "cidade", "site", "whatsapp", "threads")}
                p = novo(dados, a.arroba, campos, a.etapa, a.por, a.origem)
                print(f"@{p['id']} entrou no CRM em '{a.etapa}'.")
            elif a.cmd == "mover":
                p = mover(dados, a.arroba, a.etapa, a.texto, a.por, a.proximo, a.em, a.reuniao)
                print(f"@{p['id']} → {a.etapa}")
            elif a.cmd == "nota":
                p = nota(dados, a.arroba, a.texto, a.por)
                print(f"Nota registrada em @{p['id']}")
            elif a.cmd == "campo":
                p = achar(dados, a.arroba)
                if not p:
                    raise ErroCRM(f"@{chave(a.arroba)} não está no CRM.")
                p[a.campo] = conferir_campo(a.campo, a.valor)
                print(f"@{p['id']}: {a.campo} atualizado")
    except ErroCRM as e:
        erro(str(e))


if __name__ == "__main__":
    main()
