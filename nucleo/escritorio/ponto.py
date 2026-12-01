#!/usr/bin/env python3
"""Ponto do escritório virtual.

Cada agente bate o ponto quando começa e quando termina um trabalho. O escritório
(.lmdf/escritorio/servidor.py) lê estes registros para mostrar quem está trabalhando.

Uso:
  python3 .lmdf/escritorio/ponto.py entrar <agente> "o que vai fazer"
  python3 .lmdf/escritorio/ponto.py sair <agente> "o que entregou"
  python3 .lmdf/escritorio/ponto.py travado <agente> "o que travou"

<agente> é o nome da pasta em agentes/ (ceo, cro, cmo, chro, sdr...).
"""
import json
import sys
from datetime import datetime
from pathlib import Path

# Onde está a empresa: este código mora em .lmdf/escritorio/ (núcleo) ou em escritorio/ (instalações antigas).
_AQUI = Path(__file__).resolve().parent
RAIZ = _AQUI.parent.parent if _AQUI.parent.name == ".lmdf" else _AQUI.parent
PASTA_DADOS = RAIZ / "escritorio" / "dados"
ARQUIVO = PASTA_DADOS / "ponto.jsonl"
EVENTOS = {"entrar", "sair", "travado"}


def main(argv):
    if len(argv) < 3 or argv[1] not in EVENTOS:
        print(__doc__)
        return 1
    evento, agente = argv[1], argv[2].strip().lower()
    if not (RAIZ / "agentes" / agente / "ficha.md").exists():
        print(f"Agente '{agente}' não existe em agentes/.")
        return 1
    texto = " ".join(argv[3:]).strip()
    registro = {
        "quando": datetime.now().astimezone().isoformat(timespec="seconds"),
        "agente": agente,
        "evento": evento,
        "texto": texto[:200],
    }
    ARQUIVO.parent.mkdir(parents=True, exist_ok=True)
    with ARQUIVO.open("a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")
    print(f"Ponto registrado: {agente} · {evento}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
