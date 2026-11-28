---
name: controlar-navegador
description: Controla um navegador Chromium headless próprio da skill (via Playwright) — lista abas, lê o conteúdo, clica, digita, navega e roda JavaScript. Use quando o usuário pedir para "abrir/ler uma página", "clicar em algo no navegador", "preencher um campo", "navegar até tal site", "pesquisar tal coisa" ou invocar /controlar-navegador. Não usa o navegador pessoal do usuário; abre uma sessão headless dedicada e persistente.
allowed-tools: Bash(${CLAUDE_SKILL_DIR}/env/bin/python ${CLAUDE_SKILL_DIR}/navegador.py:*), Bash(bash ${CLAUDE_SKILL_DIR}/setup.sh:*)
---

# Controlar o navegador headless

Opera um **Chromium headless próprio da skill**, controlado por **Playwright**.
Não encosta no navegador pessoal do usuário: perfil dedicado, `headless=True`,
sem abas reais na tela.

O navegador sobe sozinho na primeira chamada e **continua vivo em segundo plano**
(o daemon em `controle.py`). Por isso cookies, login e abas abertas sobrevivem de
um comando para o outro. Para encerrá-lo de vez, use `stop`.

## Instalação (uma vez)

Pré-requisitos:

- Python 3.9 ou mais novo, com o módulo `venv` (`python3-venv` no Debian/Ubuntu).
- Linux ou macOS. O daemon usa socket Unix; **Windows não é suportado**.

```bash
bash ${CLAUDE_SKILL_DIR}/setup.sh
```

O script cria o venv em `env/` e baixa o Chromium do Playwright (centenas de MB,
só na primeira vez). Se o download reclamar de bibliotecas do sistema, rode
`${CLAUDE_SKILL_DIR}/env/bin/python -m playwright install --with-deps chromium`.

Se as dependências não estiverem instaladas, os comandos respondem com um erro
pedindo para rodar o setup.

## Comandos

Todos rodam no venv próprio da skill e usam `${CLAUDE_SKILL_DIR}` — que o Claude
Code substitui pelo caminho absoluto onde a skill está instalada (funciona em
`~/.claude/skills/`, num plugin ou em qualquer outro lugar):

```bash
${CLAUDE_SKILL_DIR}/env/bin/python ${CLAUDE_SKILL_DIR}/navegador.py <comando> [opções]
```

Tudo numa linha só — quebra de linha com `\` também quebra o casamento do prefixo.

A própria skill libera esse prefixo em `allowed-tools` (no topo deste arquivo),
então **não pede confirmação**. Três coisas quebram a regra e fazem voltar a pedir
permissão:

- **Variável de ambiente ou `cd`:** `ROOT=...; $ROOT/...` não casa, porque a regra
  é por prefixo literal.
- **Quebra de linha com `\`:** a linha tem que ser única.
- **Comando composto:** ao encadear com `&&`, `;` ou `|`, o Claude Code valida
  **cada pedaço** contra as regras. `cmd | head -50`, `cmd && sleep 4 && cmd` e
  `cmd 2>&1` caem no prompt por causa do `head`/`sleep`/redirecionamento.

Então: **uma invocação por chamada, sem pipe e sem encadeamento.** Se a saída for
longa, não use `| head` — o resultado já vem truncado. Se precisar esperar uma
página carregar, faça uma chamada separada (ex.: `js "document.readyState"`) em vez
de `sleep`.

| Comando | O que faz |
| --- | --- |
| `tabs` | Lista as abas abertas (título + URL) |
| `snapshot [--aba TRECHO]` | Conteúdo da página, com uma ref `[n]` por elemento acionável |
| `click REF [--aba TRECHO]` | Clica no elemento da ref |
| `type REF TEXTO [--aba TRECHO]` | Digita texto no elemento da ref |
| `abrir URL` | Abre uma URL numa aba nova e passa a controlá-la |
| `nav URL [--aba TRECHO]` | Navega na aba atual |
| `js EXPRESSÃO [--aba TRECHO]` | Executa JavaScript e imprime o resultado |
| `screenshot [CAMINHO] [--aba TRECHO]` | Salva um PNG da página (padrão: diretório de estado) |
| `start` / `stop` / `status` | Sobe / encerra / consulta o navegador em segundo plano |

`--aba TRECHO` escolhe a aba por trecho da URL ou do título (ex.: `--aba exemplo`).
Sem `--aba`, usa a aba que já estava sendo controlada ou, na falta dela, a primeira.

`abrir` e `nav` aceitam URL sem esquema (`exemplo.com` vira `https://exemplo.com`);
esquemas como `data:` e `file:` são preservados. Caminhos relativos em `screenshot`
valem a partir do diretório atual de quem chamou.

## Fluxo típico

1. Veja o que está aberto:

   ```bash
   ${CLAUDE_SKILL_DIR}/env/bin/python ${CLAUDE_SKILL_DIR}/navegador.py tabs
   ```

2. Abra a página alvo (se ainda não estiver aberta) e leia o conteúdo — cada
   elemento acionável recebe uma ref:

   ```bash
   ${CLAUDE_SKILL_DIR}/env/bin/python ${CLAUDE_SKILL_DIR}/navegador.py abrir https://exemplo.com
   ${CLAUDE_SKILL_DIR}/env/bin/python ${CLAUDE_SKILL_DIR}/navegador.py snapshot
   ```

   A saída é indentada por hierarquia e cada linha acionável sai como
   `[3] button "Salvar"` (o `(editável)` marca campos de entrada).

3. Aja sobre a ref:

   ```bash
   ${CLAUDE_SKILL_DIR}/env/bin/python ${CLAUDE_SKILL_DIR}/navegador.py click 3
   ${CLAUDE_SKILL_DIR}/env/bin/python ${CLAUDE_SKILL_DIR}/navegador.py type 5 "admin"
   ```

4. Rode `snapshot` de novo para conferir o resultado.

## Refs ficam inválidas

As refs `[n]` são gravadas na página no momento do snapshot. Qualquer coisa que
mude o DOM — clique, navegação, abrir outra aba — invalida tudo. **Rode `snapshot`
de novo antes de cada ação.** Se uma ref morreu, o erro diz "ref N nao existe
mais — rode snapshot de novo".

## Exemplos

```bash
# ler o título de uma aba (TRECHO = pedaço do título ou da URL)
${CLAUDE_SKILL_DIR}/env/bin/python ${CLAUDE_SKILL_DIR}/navegador.py js "document.title" --aba TRECHO

# abrir uma aba nova e ler o conteúdo dela
${CLAUDE_SKILL_DIR}/env/bin/python ${CLAUDE_SKILL_DIR}/navegador.py abrir https://news.ycombinator.com
${CLAUDE_SKILL_DIR}/env/bin/python ${CLAUDE_SKILL_DIR}/navegador.py snapshot

# salvar um print da página
${CLAUDE_SKILL_DIR}/env/bin/python ${CLAUDE_SKILL_DIR}/navegador.py screenshot /tmp/pagina.png

# encerrar o navegador de fundo
${CLAUDE_SKILL_DIR}/env/bin/python ${CLAUDE_SKILL_DIR}/navegador.py stop
```

## Configuração

Lidas pelo daemon na subida. Depois de mudar, rode `stop` e use a skill de novo.
Defina no perfil do shell (`~/.bashrc`, `~/.zshrc`, …) — **não** como prefixo do
comando, porque isso quebra a regra de permissão por prefixo.

| Variável | Efeito | Padrão |
| --- | --- | --- |
| `NAVEGADOR_ESTADO` | Diretório do perfil, socket, pid, log e screenshot padrão | `${XDG_STATE_HOME:-~/.local/state}/controlar-navegador` |
| `NAVEGADOR_LOCALE` | `locale` do contexto do navegador (ex.: `pt-BR`) | `en-US` |
| `NAVEGADOR_UA` | User-Agent enviado pelo navegador | Chrome desktop da plataforma, com a versão do Chromium instalado |

## Estado e privacidade

- O perfil do Chromium guarda **cookies, localStorage e logins**. Fica fora do
  diretório da skill justamente para não ser versionado; trate-o como segredo e
  não o copie para repositórios nem compartilhe.
- Para zerar tudo (sair de todas as contas), rode `stop` e apague o diretório de
  estado (`NAVEGADOR_ESTADO` ou o padrão acima).
- O socket do daemon é um arquivo Unix local, acessível só ao seu usuário.
- `daemon.log`, no diretório de estado, tem o erro completo se algo não responder.
- Uma versão anterior que guardava o perfil em `<skill>/perfil/` é migrada
  automaticamente na primeira execução.

## Solução de problemas

- **"o navegador headless não subiu"** — veja `daemon.log` no diretório de estado.
  Normalmente é o Chromium do Playwright ausente: rode o `setup.sh` de novo.
- **Comando trava ou socket velho** — rode `stop` e tente outra vez.
- **Site bloqueia o acesso** — o UA padrão do headless ("HeadlessChrome") é
  barrado por alguns sites; por isso o contexto usa um UA de Chrome desktop
  comum. Se ainda assim bloquear, ajuste `NAVEGADOR_UA`.
- **Sem tela** — como o navegador é headless, use `screenshot` quando precisar
  *ver* a página.

## Observações

- O Chromium é o do Playwright, instalado no venv da skill
  (`playwright install chromium`) e rodando com `headless=True` — nada aparece na
  tela. Não há pré-requisito de ligar remote debugging nem conflito com outras
  ferramentas.
- `navegador.py` e `controle.py` são autocontidos; o venv em `env/` só fornece o
  `playwright`. Nada fora deste diretório é necessário.
