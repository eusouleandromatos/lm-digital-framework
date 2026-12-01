#!/usr/bin/env python3
"""LM Digital Framework · travas do Artigo 1 em forma de gancho (PreToolUse do Claude Code).

A Constituição diz que nada é apagado, publicado, enviado ou pago sem o Fundador. Este gancho faz a regra valer
na ferramenta, e não só na memória do modelo:

- Apagar (rm -rf, rm -r, git clean, git reset --hard, trash) é barrado, sempre. Apagar é com o Fundador, à mão.
- Publicar ou enviar (postiz posts:create, gh pr merge, git push, curl/http com POST para fora, envio de e-mail pelo
  Orca) só passa quando o comando começa com `LMDF_APROVADO=1`, que a CEO só escreve depois do "aprovado" do Fundador
  (ou dentro de um atalho da matriz). Fica registrado em memoria/aprovados.log.

Fora da pasta de uma empresa (sem .lmdf/), não faz nada. Só usa a biblioteca padrão.
"""
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

APAGAR = re.compile(r"(^|[\s;&|(])(rm\s+-[a-zA-Z]*r[a-zA-Z]*\s|rm\s+-[a-zA-Z]*f[a-zA-Z]*\s+-[a-zA-Z]*r|git\s+clean\b|git\s+reset\s+--hard|trash\s)")
PUBLICAR = re.compile(r"(^|[\s;&|(])(postiz\s+posts:create|gh\s+pr\s+merge|git\s+push\b|orca\s+gmail\s+send|orca\s+slack\s+post|"
                      r"curl\b[^|;&]*(-X\s*POST|--data|-d\s)|npx\s+wrangler\s+(deploy|pages\s+deploy)|vercel\s+--prod)")


def raiz_da_empresa(cwd: str) -> Path | None:
    for pasta in (Path(cwd), *Path(cwd).parents):
        if (pasta / ".lmdf").is_dir():
            return pasta
    return None


def main() -> int:
    try:
        evento = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    if evento.get("tool_name") != "Bash":
        return 0
    raiz = raiz_da_empresa(evento.get("cwd") or os.getcwd())
    if raiz is None:
        return 0
    comando = (evento.get("tool_input") or {}).get("command", "")
    if APAGAR.search(comando):
        print("Bloqueado pela Constituição, Artigo 1, item 3: apagar é decisão do Fundador. Não tente de outro jeito: "
              "diga a ele o que precisaria ser apagado e por quê.", file=sys.stderr)
        return 2
    if PUBLICAR.search(comando):
        if comando.lstrip().startswith("LMDF_APROVADO=1"):
            log = raiz / "memoria" / "aprovados.log"
            log.parent.mkdir(parents=True, exist_ok=True)
            with log.open("a", encoding="utf-8") as f:
                f.write(f"{dt.datetime.now():%Y-%m-%d %H:%M} · {comando[:200]}\n")
            return 0
        print("Bloqueado pela Constituição, Artigo 1, itens 1 e 2: publicar, enviar ou pagar precisa do \"aprovado\" do "
              "Fundador. Com o aprovado dele no chat (ou dentro de um atalho da matriz), repita o comando começando com "
              "LMDF_APROVADO=1 ; isso fica registrado em memoria/aprovados.log.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
