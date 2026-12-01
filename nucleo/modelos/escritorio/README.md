# Escritório virtual e CRM de prospecção

Abra com `python3 .lmdf/lmdf.py escritorio` (http://localhost:4321; o CRM fica em /crm, a agenda em /crm#agenda).

- **Escritório:** quem do time está trabalhando agora (pelo ponto), as rotinas do dia, o que precisa do Fundador e as vagas do catálogo.
- **CRM de prospecção:** kanban com a régua de toques (D1, D2, D3, D7), respostas, reuniões e clientes. Os agentes gravam pela
  linha de comando e o Fundador pela tela, na mesma base.

## O que é de quem

| Onde | O que é | Quem mexe |
|---|---|---|
| `.lmdf/escritorio/` | o código (servidor, `crm.py`, `ponto.py`, telas) | o framework; a atualização troca |
| `escritorio/dados/crm.json` | a tabela de prospecção | agentes (`crm.py`) e a tela; nunca editar à mão |
| `escritorio/dados/ponto.jsonl` | o ponto do time | agentes (`ponto.py`) |
| `escritorio/config.json` | ajustes desta empresa (opcional) | o Fundador, pela CEO |

## Comandos dos agentes

```bash
python3 .lmdf/escritorio/ponto.py entrar ceo "o que vai fazer"      # sair | travado
python3 .lmdf/escritorio/crm.py etapas
python3 .lmdf/escritorio/crm.py existe @perfil                       # sai com 0 se já está no CRM: não aborde duas vezes
python3 .lmdf/escritorio/crm.py novo @perfil --nome "..." --nicho "..." --mensagem "..." --origem Instagram --por sdr
python3 .lmdf/escritorio/crm.py mover @perfil d1_abertura --texto "D1 enviado" --por sdr
python3 .lmdf/escritorio/crm.py nota @perfil "o que aconteceu" --por cro
python3 .lmdf/escritorio/crm.py listar --etapa respondeu
```

## config.json (opcional)

```json
{
  "agenda_dias": [2, 3, 4, 5],
  "agenda_horas": ["10:00", "14:00"],
  "palavras_proibidas": ["tu", "teu", "tua"],
  "origens": ["Instagram", "Threads", "WhatsApp", "Indicação", "Site", "Outro"]
}
```

`agenda_dias` usa 1 = segunda … 7 = domingo. Sem o arquivo, valem os padrões acima (sem palavras proibidas).
