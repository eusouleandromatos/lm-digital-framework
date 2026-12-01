# Como instalar (repositório público, instalação com código)

> Até a 1.8.1 o acesso era por convite no GitHub. Desde a 2.0.0 o repositório é público para leitura e a instalação
> pede um código, que quem recebe o framework ganha de LM Digital Makers. O guia antigo segue abaixo, com os passos
> ajustados.


> Decisão do Fundador em 2026-11-26: nesta fase (testadores e alunos), o acesso ao framework é por convite no GitHub,
> como no MegaBrain Premium. Quem não foi convidado não consegue baixar. A chave de licença online fica para a venda em escala.

## Para o Fundador: convidar e remover

Cada pessoa precisa de uma conta no GitHub (gratuita). Peça o nome de usuário dela.

| Ação | Comando |
|---|---|
| Convidar (só leitura) | `gh api -X PUT repos/eusouleandromatos/lm-digital-framework/collaborators/USUARIO -f permission=pull` |
| Ver quem tem acesso | `gh api repos/eusouleandromatos/lm-digital-framework/collaborators --jq '.[].login'` |
| Ver convites pendentes | `gh api repos/eusouleandromatos/lm-digital-framework/invitations --jq '.[].invitee.login'` |
| Remover o acesso | `gh api -X DELETE repos/eusouleandromatos/lm-digital-framework/collaborators/USUARIO` |

A permissão `pull` deixa a pessoa baixar e atualizar, mas não alterar o repositório.

## Para quem foi convidado: instalar

1. Aceite o convite que chegou por e-mail (ou em github.com/notifications).
2. Instale a ferramenta do GitHub e entre na sua conta (uma vez só):
   ```bash
   brew install gh      # no Mac; em outros sistemas: cli.github.com
   gh auth login
   ```
3. Baixe e instale:
   ```bash
   gh repo clone eusouleandromatos/lm-digital-framework ~/.lmdf-fonte
   python3 ~/.lmdf-fonte/lmdf.py instalar ~/minha-empresa   # pede o código de instalação
   O instalador começa conferindo o que a máquina precisa (git, Claude Code, gh e, para a skill `metodo`, yt-dlp,
   ffmpeg, whisper e pdftotext). O que falta aparece com o comando de instalação; ele oferece instalar pelo brew.
   Para conferir depois: `python3 ~/minha-empresa/.lmdf/lmdf.py requisitos --instalar`.
   ```
4. Para atualizar depois:
   ```bash
   git -C ~/.lmdf-fonte pull
   python3 ~/minha-empresa/.lmdf/lmdf.py atualizar
   ```

## Limites desta opção

- Quem perde o acesso continua com a cópia que já baixou. Ele só deixa de receber atualizações.
- Os arquivos instalados são texto: a proteção do conteúdo vem da licença e do acesso às atualizações, e não de travas técnicas.
- Antes de vender, o repositório precisa de um arquivo `LICENSE` proprietário, revisado por advogado.
