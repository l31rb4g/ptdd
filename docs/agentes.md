# Instalação e uso por agentes

## `AGENTS.md`

Na raiz de cada projeto. É curto de propósito — é a regra, não o manual:

```markdown
# AGENTS
Instruções para agentes de AI

## Regras
- A fonte da verdade é `./specs`
- NUNCA edite a fonte da verdade
- A exceção é a skill `organizar-specs`, que pode mudar a estrutura da spec
  (headings, ordem, indentação, em que seção cada bloco mora), nunca o texto
  de um bullet
```

O projeto pode acrescentar regras próprias **depois** desse bloco — restrições de container, diretório que não se mexe, subdomínio etc. O que não pode é reescrever as três primeiras linhas: elas são a razão de a pasta existir.

O `CLAUDE.md`, quando existe, complementa: descreve o projeto, aponta a mestra, diz onde cada tipo de spec governa o código. É documentação de repositório, não a fonte da verdade.

## Instalação

As skills moram em `.claude/skills/` — uma pasta por skill, cada uma com seu `SKILL.md`. Neste repositório elas ficam em `skills/`; é de lá que se copia para o projeto:

```
.claude/skills/
├── implementar-specs/SKILL.md
└── organizar-specs/
    ├── SKILL.md
    └── verificar.py
```

Três formas de manter isso dentro do projeto, em ordem de preferência:

1. **Submódulo git** em `.claude/ptdd`, com symlink de `skills/<skill>` para `.claude/skills/` — atualiza com `git submodule update --remote` e o projeto registra em qual versão está
2. **Cópia versionada** — `cp -r <repo>/skills/* .claude/skills/`; simples, mas cada projeto fica com a sua versão (foi o que aconteceu: um dos projetos já tem um `verificar.py` mais novo que o deste repositório)
3. **Clone do repositório inteiro dentro de `.claude/skills/`** — traz `README.md` e `docs/` junto, e o `.git` aninhado confunde `git status` e `git clean`

`verificar.py` **precisa** ficar em `<projeto>/.claude/skills/organizar-specs/verificar.py`: ele calcula a raiz do projeto subindo três níveis a partir do próprio arquivo. Fora desse lugar, ele verifica o diretório errado e o erro que aparece é enganoso (*"o repositório não tem nenhum commit em HEAD"*).

## `implementar-specs`

Fluxo Spec-Driven: a spec é a fonte da verdade; o código é a implementação dela.

1. **Ver o que mudou** — `git status --short specs` primeiro (pega arquivo novo não rastreado), depois `git diff specs`. Vazio? Tenta `--cached`, `HEAD`, e os últimos commits. Tudo vazio = não há nada para implementar: **avise e pergunte**
2. **Ler a spec inteira** — o diff diz *o que* mudou, o arquivo diz o *contexto*. `-` é o comportamento antigo (a remover), `+` é o requisito novo
3. **Achar o código governado** — não presuma caminho: o nome do arquivo é o nome do artefato; `## Dados / API` e `## Implementação` costumam nomear arquivos, rotas, tabelas. Repositório sem código correspondente? Pergunte
4. **Implementar** — só o que a spec pede, seguindo os padrões que já existem no arquivo e nos vizinhos
5. **Verificar** — descubra o comando no manifesto do projeto (`Makefile`, `package.json`, `pyproject.toml`); rode e reporte o resultado real. Teste falhando = tarefa não concluída
6. **Reportar** — spec mudou (o quê) → código mudou (onde, `arquivo:linha`) → verificação (o que passou/falhou), e as ambiguidades resolvidas por conta própria

## `organizar-specs`

Arruma a **estrutura**: vocabulário de seções, nível de heading, ordem, indentação, em que seção cada bloco mora. O **texto** dos bullets é intocável.

> Esta skill **edita `specs/`** — é a única exceção ao `implementar-specs`.

A unidade de movimento é o **bloco**: um bullet mais tudo que está aninhado abaixo dele. O bloco anda inteiro ou não anda. Nunca desaninha um filho do pai — `- Cores dos labels:` sem os filhos não quer dizer nada.

1. **Baseline** — `python3 .claude/skills/organizar-specs/verificar.py`. Se acusar bloco alterado ou arquivo fora da baseline, **pare**: a árvore já estava suja antes
2. **Um arquivo por vez** — leia inteiro, monte o plano, e na dúvida entre `## Comportamento` e `## Regras`, pergunte
3. **Escrever** — reconstrua o arquivo copiando cada bloco **verbatim**, mudando só headings, ordem e indentação
4. **Verificar** — o script é a prova. Nunca reportar concluído com o verificador vermelho
5. **Reportar** — quais arquivos mudaram, quantos blocos mudaram de seção, quais decisões de taxonomia foram tomadas, e os typos/ambiguidades que **não** foram consertados

## O que o `verificar.py` prova

Compara o estado atual de `specs/` com uma baseline (`HEAD` por padrão) e falha se **um único bullet** foi criado, removido ou teve o texto alterado. Bullets podem mudar de seção — isso sai como "movido", não como erro.

| Saída | Significado |
|---|---|
| `0` | Nenhum bullet mudou de texto; estrutura dentro do vocabulário |
| `1` | Violação: bullet alterado/criado/removido, ou seção fora da taxonomia |
| `2` | Não deu para verificar (sem commit, sem `*.spec`, arquivo fora do projeto) |

`2` não é aprovação. Sem baseline não existe prova — commite antes de reorganizar.

Flags: `--base <ref>` (outra baseline), `--so-conteudo` (ignora taxonomia, só o congelamento dos bullets), e caminhos específicos para verificar um arquivo.

### O que ele **não** prova

Limites conhecidos da versão em uso — documentados para ninguém confiar demais:

- **Só `- ` é bullet.** Item com `1.` ou `*` não é congelado: mudar o texto dele passa como `OK`
- **Lista numerada logo abaixo de um bullet, sem linha em branco**, é engolida como continuação do bullet pai — e aí o script acusa um "bloco alterado" que não existiu
- **Blocos cercados por ``` são ignorados** por inteiro (protege JSON de virar estrutura falsa, mas também esconde qualquer coisa dentro deles)
- **Prosa e tabelas fora de bullets não são verificadas**
- **Arquivo novo não existe na baseline** e é reprovado por definição — spec nova precisa de commit antes de ser reorganizada
- **Taxonomia:** a versão deste repositório tem uma lista única e um `EXTENSAO = '.pt'`; a versão em uso nos projetos tem perfis (`mestre`/`pagina`/`componente`) e procura `.spec`. Divergência a resolver — ver [status](../README.md#status)

## Adotar num projeto que já existe

O método começa pequeno: uma mestra, um artefato, e a regra no `AGENTS.md`. Não é preciso especificar o sistema inteiro antes de ganhar algo com ele.

- [ ] `AGENTS.md` na raiz, com o bloco canônico
- [ ] `specs/` na raiz, com a mestra `<Produto>.spec` — `Objetivo`, `Fora do escopo`, `Comportamento`, `Regras`. Curta: cinco bullets bons valem mais que cinquenta vagos
- [ ] `.claude/skills/` com as duas skills e o `verificar.py`
- [ ] primeiro commit de `specs/` — sem ele não existe baseline, e sem baseline não existe verificação
- [ ] um artefato especificado de ponta a ponta, como piloto
- [ ] README e wiki passam a **apontar** para `specs/` em vez de duplicar regra

Ordem que funciona: **spec primeiro, um artefato por vez, escrito enquanto o código está aberto** — mas descrevendo o comportamento, não a implementação. O que não foi especificado ainda não é dívida; vira dívida quando alguém mexe nele sem spec.

Antes de reorganizar qualquer coisa, commite o estado atual: a ordem está logo abaixo.

O que não fazer: reorganizar sem baseline commitada; "aproveitar" a reorganização para corrigir typos nos bullets; deixar a mestra crescer até virar um segundo repositório.

## Ordem recomendada

```
1. editar a spec              (você)
2. commitar a edição          (git)
3. implementar                (/implementar-specs)
4. verificar                  (testes do projeto)
```

E, quando a spec estiver desarrumada **antes** de qualquer mudança de requisito:

```
1. organizar                  (/organizar-specs + verificar.py verde)
2. commitar a reorganização sozinha
3. editar a spec              (aí sim)
```

## Erros comuns de agente

- **Consertar a spec para ela bater com o código.** É o erro que o método inteiro existe para impedir
- **Inventar requisito** onde a spec é omissa, em vez de perguntar
- **Implementar além do diff** ("aproveitei para ajustar...")
- **Confundir reorganização com mudança de requisito** e misturar as duas no mesmo commit
- **Reportar concluído com o verificador vermelho**, ou tratar `exit 2` como sucesso
- **Presumir caminho de código** pelo nome do repositório em vez de descobrir pela spec
