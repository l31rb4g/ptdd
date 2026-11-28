# controlar-navegador

Skill para o [Claude Code](https://claude.com/claude-code) que controla um
**Chromium headless dedicado**, via Playwright: listar abas, ler o conteúdo da
página, clicar, digitar, navegar, executar JavaScript e tirar screenshots.

O navegador é próprio da skill: perfil separado, `headless=True`, sem tocar no
navegador pessoal do usuário. Ele sobe sozinho na primeira chamada e continua
vivo em segundo plano, então cookies, login e abas abertas persistem entre
comandos.

## Instalação

Pré-requisitos: Python 3.9+ com `venv` (no Debian/Ubuntu, `python3-venv`).
Funciona em **Linux e macOS**; o daemon usa socket Unix e não roda no Windows.

```bash
git clone <URL_DO_REPOSITORIO> ~/.claude/skills/controlar-navegador
bash ~/.claude/skills/controlar-navegador/setup.sh
```

O `setup.sh` cria o venv em `env/`, instala o Playwright e baixa o Chromium
(centenas de MB, só na primeira vez). Para conferir:

```bash
~/.claude/skills/controlar-navegador/env/bin/python ~/.claude/skills/controlar-navegador/navegador.py status
```

Também dá para instalar em outro lugar (um plugin, por exemplo): os comandos da
skill se referenciam com `${CLAUDE_SKILL_DIR}`, então o caminho se ajusta sozinho.

## Uso

Com a skill instalada, basta pedir ao Claude Code — por exemplo, *"abra
exemplo.com e me diga o que tem na página"* — ou invocar `/controlar-navegador`.
A referência completa de comandos, fluxo e configuração está em
[`SKILL.md`](SKILL.md).

## Configuração

| Variável | Efeito | Padrão |
| --- | --- | --- |
| `NAVEGADOR_ESTADO` | Diretório do perfil, socket, log e screenshots | `${XDG_STATE_HOME:-~/.local/state}/controlar-navegador` |
| `NAVEGADOR_LOCALE` | `locale` do navegador | `en-US` |
| `NAVEGADOR_UA` | User-Agent enviado | Chrome desktop com a versão do Chromium instalado |

## Privacidade e estado

O perfil do Chromium (cookies, logins, localStorage) fica **fora** do diretório
da skill, em `NAVEGADOR_ESTADO`, para não ser versionado nem publicado. Ele é
estado local: não copie para repositórios nem compartilhe. Para resetar, rode
`stop` e apague esse diretório.

`env/`, `perfil/` e `__pycache__/` estão no `.gitignore`.

## Estrutura

```
SKILL.md        instruções que o Claude Code carrega
navegador.py    CLI (um comando por chamada)
controle.py     daemon persistente + operações no navegador
setup.sh        criação do venv e download do Chromium
requirements.txt
```

## Antes de publicar

O `.gitignore` já exclui `env/`, `perfil/` e `__pycache__/`. Se uma versão antiga
guardou o perfil em `perfil/` (com cookies e logins), ele **não** pode ir para o
repositório: a primeira execução do código novo o move para o diretório de
estado automaticamente, mas vale conferir antes do commit.
