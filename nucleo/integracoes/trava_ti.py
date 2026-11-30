#!/usr/bin/env python3
"""LM Digital Framework · trava do Artigo 13, item 6, para os bots do Orca.

Gancho PreToolUse do Claude Code (instalado por `orca.py trava --instalar`). Os bots do Orca rodam com as
permissões liberadas, e por isso uma regra de "negar" no settings.json não os segura; um gancho segura.

Quando o comando roda na casa de um bot (~/.orca/bots/<nome>/) que NÃO é do TI, ele barra os comandos que configuram
ferramenta, conector, credencial, MCP ou nuvem. O bot do TI tem o arquivo ~/.orca/bots/<nome>/.lmdf-ti e passa livre.
Fora das casas dos bots o gancho não faz nada. Só usa a biblioteca padrão.
"""
import json
import os
import re
import sys
from pathlib import Path

CASAS = Path.home() / ".orca" / "bots"
PROIBIDOS = re.compile(
    # O bot chama o Orca de várias formas ("orca", "${ORCA_CLI_COMMAND:-orca}", caminho completo), por isso o padrão
    # olha o subcomando, e não o nome do executável.
    r"\bbot\s+google-setup\b|\bbot\s+tools\s+(add|rm|connect)\b|\bbot\s+composio\b|"
    r"\borca\S*\s+plugin\b|\borca\S*\s+webhooks\b|\bgcloud\b|\bclaude\s+mcp\b")


def casa_do_bot(cwd: str) -> Path | None:
    try:
        caminho = Path(cwd).resolve()
        rel = caminho.relative_to(CASAS.resolve())
    except (ValueError, OSError):
        return None
    return CASAS / rel.parts[0] if rel.parts else None


def main() -> int:
    try:
        evento = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    if evento.get("tool_name") != "Bash":
        return 0
    casa = casa_do_bot(evento.get("cwd") or os.getcwd())
    if casa is None or (casa / ".lmdf-ti").exists():
        return 0
    comando = (evento.get("tool_input") or {}).get("command", "")
    if PROIBIDOS.search(comando):
        print(f"Bloqueado pela Constituição, Artigo 13, item 6: configurar ferramenta, conector, credencial, MCP ou "
              f"nuvem é do TI, e o bot '{casa.name}' não é do TI. Não tente de outro jeito: mande o pedido ao bot do TI "
              f"(orca orchestration send --to bot:<ti> --type handoff) ou à CEO.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
