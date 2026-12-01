#!/usr/bin/env python3
"""Testes do CRM (crm.py) e da API do servidor (servidor.py).

Rodam numa cópia temporária da base (CRM_ARQUIVO), nunca na base real.
Uso: python3 .lmdf/escritorio/testes/test_crm.py
"""
import email.message
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

CODIGO = Path(__file__).resolve().parents[1]
TMP = Path(tempfile.mkdtemp(prefix="crm-teste-"))
os.environ["CRM_ARQUIVO"] = str(TMP / "crm.json")
(TMP / "config.json").write_text(json.dumps({"palavras_proibidas": ["tu", "teu", "tua"]}), encoding="utf-8")
os.environ["CRM_CONFIG"] = str(TMP / "config.json")  # os testes conferem a regra de palavras proibidas
sys.path.insert(0, str(CODIGO))
import crm  # noqa: E402
import servidor  # noqa: E402

HOJE = date.today()
d = lambda n: (HOJE + timedelta(days=n)).isoformat()


def base_antiga():
    return {"prospects": [
        {"id": "lead.antigo", "etapa": "abordado", "origem": "Instagram", "criado_em": "2026-11-26T21:00:00-03:00",
         "responsavel": "cro", "nome": "Lead Antigo", "proximo_em": "2026-11-28",
         "historico": [{"quando": "2026-11-26T21:00:00-03:00", "etapa": "abordado", "texto": "Primeira mensagem", "por": "ceo"}]},
        {"id": "lead.conversa", "etapa": "conversa", "origem": "Instagram", "criado_em": "2026-11-26T21:00:00-03:00",
         "responsavel": "cro", "historico": []},
    ]}


class Base(unittest.TestCase):
    def setUp(self):
        crm.ARQUIVO.write_text(json.dumps(base_antiga()), encoding="utf-8")


class TesteMigracao(Base):
    def test_abordado_vira_d1_sem_perder_historico(self):
        with crm.editar() as dados:
            pass
        dados = json.loads(crm.ARQUIVO.read_text(encoding="utf-8"))
        p = next(x for x in dados["prospects"] if x["id"] == "lead.antigo")
        self.assertEqual(p["etapa"], "d1_abertura")
        self.assertEqual(p["historico"][0]["etapa"], "abordado")        # histórico intacto
        self.assertEqual(p["historico"][0]["texto"], "Primeira mensagem")
        self.assertIn("convertida", p["historico"][-1]["texto"])
        self.assertEqual(p["proximo_em"], "2026-11-28")                  # migração não recalcula prazo
        c = next(x for x in dados["prospects"] if x["id"] == "lead.conversa")
        self.assertEqual(c["etapa"], "respondeu")

    def test_migracao_so_uma_vez(self):
        for _ in range(3):
            with crm.editar():
                pass
        dados = json.loads(crm.ARQUIVO.read_text(encoding="utf-8"))
        p = next(x for x in dados["prospects"] if x["id"] == "lead.antigo")
        self.assertEqual(sum("convertida" in h["texto"] for h in p["historico"]), 1)


class TesteRegua(Base):
    def test_prazos_da_cadencia(self):
        with crm.editar() as dados:
            crm.novo(dados, "@nova.lead", {"nome": "Nova"}, "pronta")
            self.assertEqual(crm.mover(dados, "nova.lead", "d1_abertura")["proximo_em"], d(2))
            self.assertEqual(crm.mover(dados, "nova.lead", "d2_follow")["proximo_em"], d(1))
            self.assertEqual(crm.mover(dados, "nova.lead", "d3_valor")["proximo_em"], d(4))
            p = crm.mover(dados, "nova.lead", "respondeu")
            self.assertEqual(p["proximo_em"], "")                         # resposta limpa o follow-up
            self.assertIn("reunião", p["proximo_passo"])

    def test_novo_ja_em_d1_agenda_d2(self):
        with crm.editar() as dados:
            p = crm.novo(dados, "@direto.d1", {"nome": "Direto"}, "abordado")   # comando antigo dos agentes
        self.assertEqual(p["etapa"], "d1_abertura")
        self.assertEqual(p["proximo_em"], d(2))

    def test_data_explicita_vence_o_automatico(self):
        with crm.editar() as dados:
            p = crm.mover(dados, "lead.antigo", "d2_follow", em=d(5))
        self.assertEqual(p["proximo_em"], d(5))
        with crm.editar() as dados:
            p = crm.atualizar(dados, "lead.antigo", {"etapa": "d3_valor", "campos": {"proximo_em": d(9)}})
        self.assertEqual(p["proximo_em"], d(9))

    def test_tela_move_e_calcula(self):
        with crm.editar() as dados:
            p = crm.atualizar(dados, "lead.antigo", {"etapa": "d3_valor"})
        self.assertEqual(p["proximo_em"], d(4))
        self.assertIn("Movido de D1 · Abertura para D3 · Valor (72h)", p["historico"][-1]["texto"])

    def test_regras_continuam(self):
        with crm.editar() as dados:
            with self.assertRaises(crm.ErroCRM):
                crm.mover(dados, "lead.antigo", "etapa_que_nao_existe")
            with self.assertRaises(crm.ErroCRM):
                crm.atualizar(dados, "lead.antigo", {"campos": {"mensagem": "vi teu post"}})
            with self.assertRaises(crm.ErroCRM):
                crm.novo(dados, "@lead.antigo")


class FalsoHandler(servidor.Handler):
    """Chama a API sem abrir porta de rede."""
    def __init__(self, metodo, caminho, corpo=None, cabecalhos=None):
        bruto = json.dumps(corpo).encode() if corpo is not None else b""
        h = {"Host": "localhost:4321", "Content-Type": "application/json", "X-CRM": "1", "Content-Length": str(len(bruto))}
        h.update(cabecalhos or {})
        self.headers = email.message.Message()
        for k, v in h.items():
            if v is not None:
                self.headers[k] = v
        self.path, self.command = caminho, metodo
        self.rfile, self.wfile = io.BytesIO(bruto), io.BytesIO()
        self.status = None
        getattr(self, "do_" + metodo)()

    def send_response(self, code, message=None): self.status = code
    def send_header(self, *a): pass
    def end_headers(self): pass

    @property
    def json_resposta(self):
        return json.loads(self.wfile.getvalue() or b"{}")


class TesteServidor(Base):
    def test_get_crm(self):
        r = FalsoHandler("GET", "/api/crm")
        self.assertEqual(r.status, 200)
        j = r.json_resposta
        self.assertEqual([e["id"] for e in j["etapas"]], crm.IDS)
        self.assertEqual(j["numeros"]["abordados"], 2)
        self.assertTrue(all(p["etapa"] in crm.IDS for p in j["prospects"]))

    def test_patch_move_com_prazo(self):
        r = FalsoHandler("PATCH", "/api/crm/prospects/lead.antigo", {"etapa": "d2_follow"})
        self.assertEqual(r.status, 200, r.json_resposta)
        self.assertEqual(r.json_resposta["prospect"]["proximo_em"], d(1))

    def test_post_novo(self):
        r = FalsoHandler("POST", "/api/crm/prospects", {"arroba": "@teste.api", "etapa": "d1_abertura", "origem": "Threads"})
        self.assertEqual(r.status, 200, r.json_resposta)
        self.assertEqual(r.json_resposta["prospect"]["proximo_em"], d(2))

    def test_recusas(self):
        self.assertEqual(FalsoHandler("PATCH", "/api/crm/prospects/lead.antigo", {"etapa": "xyz"}).status, 400)
        self.assertEqual(FalsoHandler("PATCH", "/api/crm/prospects/lead.antigo", {"etapa": "d2_follow"}, {"X-CRM": None}).status, 403)
        self.assertEqual(FalsoHandler("PATCH", "/api/crm/prospects/lead.antigo", {"etapa": "d2_follow"}, {"Origin": "https://site-estranho.com"}).status, 403)
        self.assertEqual(FalsoHandler("PATCH", "/api/crm/prospects/lead.antigo", {"etapa": "d2_follow"}, {"Host": "evil.com"}).status, 403)

    def test_paginas(self):
        for caminho in ("/crm", "/web/crm.js", "/web/crm.css", "/"):
            self.assertEqual(FalsoHandler("GET", caminho).status, 200, caminho)
        self.assertEqual(FalsoHandler("GET", "/web/../crm.py").status, 404)


if __name__ == "__main__":
    try:
        unittest.main(verbosity=2)
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
