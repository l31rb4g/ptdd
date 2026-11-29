# PTDD — Plain Text Driven Development

Especificações em texto puro que precedem o código. O agente implementa a partir delas e não tem permissão para reescrevê-las.

---

## O princípio

Na prática usual, a documentação é escrita depois do código e descreve o que restou. Está desatualizada no instante seguinte e nunca é a referência para decidir o que fazer.

O PTDD inverte a ordem: a spec vem antes, define o comportamento esperado, e o código é ajustado até cumprir o que ela descreve. Quando os dois divergem, **o código muda** — nunca a spec.

| | Convencional | PTDD |
|---|---|---|
| Ordem | código → doc | doc → código |
| Papel da doc | passiva, descreve o resultado | ativa, define o alvo |
| Fonte da verdade | o código | a spec |
| Em caso de divergência | a doc se ajusta | o código se ajusta |

Concretamente, é uma pasta `specs/` na raiz do projeto. Cada arquivo descreve um artefato em bullets curtos: comportamento observável no presente do indicativo, invariantes em forma atemporal. Sem história de usuário, ticket, prazo ou critério de aceite separado — o critério de aceite é a própria spec.

---

## Três fundamentos

### 1. Descritivo, não imperativo

Um prompt é uma ordem: *"quero um botão de exportar"*. É imperativo, vale até ser executado e morre em seguida.

A spec não instrui ninguém. Afirma o que o sistema **é**:

```
- O checkout tem 3 etapas
- NUNCA exibir dados de outra conta
- O usuário informa o e-mail e recebe um código de acesso
```

Nenhum bullet se dirige a uma pessoa ou agente. A diferença não é gramatical: um prompt obriga o agente a inferir o estado final; a spec o declara. É o que permite exigir que ele não altere a spec por conta própria.

| Prompt / tarefa | Spec |
|---|---|
| Descreve o que falta fazer | Descreve o que já é verdade |
| Vale até ser executado | Vale enquanto o sistema existir |
| O agente infere o estado final | O estado final está escrito |
| Cada pedido recomeça a conversa | O diff mostra só o que mudou |

### 2. O documento é o estado, não o histórico

Uma história descreve a passagem de um estado A para um estado B — é um diff, e esse diff já é registrado no backlog, no changelog e no git.

O que costuma faltar é o **todo**: como o sistema funciona hoje, após a aplicação de todos esses deltas. Quem chega depois precisa somá-los de cabeça ou ler o código.

Com spec, o documento é esse todo: o estado corrente descrito por inteiro. O delta continua preservado no `git log` e no `blame`, mas não ganha documento próprio — e por isso não desatualiza.

### 3. A decisão fica registrada

No fluxo convencional, o trabalho mora na conversa. Prompt, planejamento e discussão de implementação desaparecem quando a tarefa termina. Sobra o código, que registra *como* foi feito, e nada sobre o que foi **decidido**.

Na spec, a decisão vira regra, versionada junto com o código. O planejamento vira spec antes de virar código, e o contexto fica no repositório em vez da conversa.

Continuam sendo conversa o **como** implementar, a escolha de bibliotecas e a ordem dos passos.

---

## Instalação

```bash
# 1. a regra, na raiz do projeto
#    (se já existe AGENTS.md, acrescente o bloco ao final em vez de sobrescrever)
cp -n AGENTS.md ~/meu-projeto/AGENTS.md

# 2. as duas skills
mkdir -p ~/meu-projeto/.claude/skills
cp -r skills/implementar-specs skills/organizar-specs ~/meu-projeto/.claude/skills/

# 3. a primeira spec
mkdir -p ~/meu-projeto/specs
cat > ~/meu-projeto/specs/MeuProduto.spec <<'EOF'
# MeuProduto

## Objetivo
<uma frase: para que o produto existe>

## Regras
- <uma regra verificável>
EOF

# 4. commit — sem baseline não existe verificação
cd ~/meu-projeto && git add -A && git commit -m "spec: primeira regra"
```

O `AGENTS.md` é curto de propósito — é a regra, não o manual. Ele proíbe o agente de editar `specs/`, com uma exceção: a skill `organizar-specs` pode mudar a **estrutura** da spec, nunca o texto de um bullet. O projeto pode acrescentar regras próprias depois desse bloco, mas não reescrevê-lo.

`verificar.py` **precisa** ficar em `<projeto>/.claude/skills/organizar-specs/verificar.py`: ele calcula a raiz do projeto subindo três níveis a partir do próprio arquivo. Em outro lugar, verifica o diretório errado. Para manter as skills atualizadas, prefira um submódulo git em `.claude/ptdd` com symlink para `.claude/skills/`; copiar à mão é aceitável, mas cada projeto fica com a sua versão.

Depois: edite a spec, rode `/implementar-specs` e o agente atualiza o código.

---

## A pasta `specs/`

É a fonte da verdade do projeto; o código é a implementação dela. Regra de negócio não mora em README, wiki nem comentário.

```
specs/
├── <Produto>.spec                  # spec mestra
├── paginas/<area>/<NomePagina>.spec
├── componentes/<NomeComponente>.spec
└── <area>/<Nome>.spec              # outros agrupamentos
```

- **Um artefato, um arquivo.** Cada página, componente ou painel tem o seu.
- **No máximo dois níveis de pasta.** `specs/paginas/monitoramento/Worker.spec` se lê; `specs/paginas/a/b/c/x.spec` não.
- **A mestra** leva o nome do produto e concentra o que é global: objetivo, fora do escopo, comportamento e regras gerais, API, temas transversais.
- **Nunca duplique regra.** Se vale para o sistema todo, fica na mestra; o arquivo do artefato só repete o que é específico dele.
- **Nome do arquivo = nome do artefato**, em PascalCase, sem acentos: `EditarPagina.spec`, `CardPaginas.spec`. O H1 é o mesmo nome (`# Página`) e é o único `#` do arquivo. O nome é o que o artefato tem **no sistema**, não o do arquivo de código.

### Exemplo

```
# Pagina

## Objetivo
Monitorar o estado de uma página.

## Comportamento
- Ao clicar em uma página, a lightbox de edição é exibida

## Regras
- Todas as labels devem estar visíveis na linha da página
- Cores dos labels:
  - Verde: valor dentro do esperado
  - Amarelo: valor quase fora do esperado
  - Vermelho: valor fora do esperado

## Dados / API
- GET /api/v1/paginas/<id>
```

### Seções

Só o nível `##` é canônico; `###` é livre, dentro da seção. Todas as canônicas são opcionais, mas as que existirem seguem esta ordem:

| Seção | O que entra |
|---|---|
| `## Objetivo` | Uma frase: para que o artefato existe |
| `## Fora do escopo` | O que ele **não** cobre |
| `## Comportamento` | O que acontece quando, em que ordem, em reação a quê |
| `## Regras` | Obrigações, proibições e invariantes |
| `## Interface` | O que aparece na tela: layout, elementos, estados, variações |
| `## Status` | Estados do domínio e o que cada um significa |
| `## Dados / API` | Endpoints, payloads, persistência, formatos |
| `## Implementação` | Restrições técnicas que a solução precisa respeitar |

Seções próprias (`## <Assunto>`) são permitidas quando o artefato tem um assunto que não cabe nas canônicas. Elas moram em duas faixas: **assunto**, depois de `## Status` e antes de `## Dados / API`; **verificação**, depois de `## Implementação`. Seções guarda-chuva vagas (`## Observações`, `## Diversos`) não valem.

`## Objetivo` é a exceção que usa infinitivo, por descrever um propósito.

### Como escrever os bullets

- **Um bullet = uma regra verificável.** Sem destinatário. Comportamento observável no presente do indicativo ("A lightbox é exibida"); invariante absoluta em forma atemporal ("NUNCA exibir dados de outra conta").
- **Caixa alta para invariantes fortes**: SEMPRE, NUNCA, TODOS, TUDO, APENAS. Se tudo está em caixa alta, nada está.
- **Recuo de 2 espaços por nível, sempre com `-`.** Listas numeradas e `*` não são verificadas e passam batido numa reorganização.
- **Números explícitos**: prazos, limites e tamanhos sempre com valor concreto. "Em até 2 segundos" é regra; "resposta rápida" não.
- **Regra, não solução**: nomes de classe, tabela e função ficam de fora — exceto em `## Dados / API` e `## Implementação`, onde a restrição técnica é o próprio requisito.
- **Bullet curto.** Regra longa com "e" no meio costuma ser duas regras — separe.

---

## O ciclo

1. A mudança começa na spec: edita-se o `.spec` do artefato.
2. O diff de `specs/` é a tarefa — ele determina **o que** mudou.
3. O agente implementa apenas o que a spec descreve, até o código convergir, seguindo os padrões do arquivo e dos vizinhos.
4. A verificação roda os testes do projeto e, quando a spec foi reorganizada, o `verificar.py`.
5. A spec não é ajustada depois. Ela é o registro do que foi decidido.

Spec nova aparece no `git status`, não no `git diff`:

```bash
git status --short specs   # spec nova, ainda não rastreada
git diff specs             # alteração no working tree
git diff --cached specs    # o que já foi para o index
git diff HEAD -- specs     # staged + working tree
```

Diff vazio significa que não há nada para implementar — nesse caso, **perguntar**, não alterar o código.

Reorganizar a spec (estrutura) e alterar a spec (requisito) nunca vão no mesmo commit. Se a spec estiver desarrumada, a ordem é: rodar `/organizar-specs`, commitar a reorganização sozinha, e só então editar o requisito.

### A skill `organizar-specs`

Arruma a estrutura — vocabulário de seções, nível de heading, ordem, indentação, em que seção cada bloco mora. É a única skill autorizada a editar `specs/`, e não toca o texto dos bullets.

A unidade de movimento é o **bloco**: um bullet mais tudo que está aninhado abaixo dele. O bloco anda inteiro ou não anda; nunca se desaninha um filho do pai. Antes de começar, a baseline precisa estar limpa — se o verificador acusar bloco alterado, pare.

---

## Regras do método

- A fonte da verdade é `specs/`, e ela nunca é editada pelo agente que implementa.
- As specs descrevem o funcionamento atual: presente do indicativo para comportamento, forma atemporal para invariantes. Nunca passado, nunca futuro.
- As specs não dão instruções ao agente e não têm formato de história ou tarefa.
- Se o código e a spec divergem, o código muda.
- A spec guarda o presente. Histórico, changelog e diff pertencem ao git.

---

## Verificação

`verificar.py` compara `specs/` com o último commit e falha se um único bullet mudou de texto durante uma reorganização. É o que impede que a spec seja "ajustada" em vez de o código ser corrigido:

```
$ python3 .claude/skills/organizar-specs/verificar.py
FALHA specs/Pagina.spec  (2 blocos, 0 movidos)

VIOLADO
  specs/Pagina.spec:
         - DESAPARECEU (na baseline): - NUNCA permitir dois nomes iguais
         - APARECEU (não estava na baseline): - NUNCA permitir dois nomes igual

  1 bloco alterado/removido   1 bloco criado   0 problemas de estrutura
  Reverta: um bullet nunca muda de texto, só de lugar.
```

Bullets podem mudar de seção; isso é reportado como "movido", não como erro.

| Exit code | Significado |
|---|---|
| `0` | Nenhum bullet mudou de texto; estrutura dentro do vocabulário |
| `1` | Violação: bullet alterado, criado ou removido, ou seção fora da taxonomia |
| `2` | Não foi possível verificar (sem commit, sem `*.spec`, arquivo fora do projeto) |

`2` não é aprovação: sem baseline não existe prova. Commite antes de reorganizar.

Flags: `--base <ref>` (outra baseline), `--so-conteudo` (ignora taxonomia, só o congelamento dos bullets) e caminhos específicos.

### O que ele não prova

- **Só `- ` é bullet.** Item com `1.` ou `*` não é congelado; mudar o texto dele passa como `OK`.
- **Lista numerada logo abaixo de um bullet, sem linha em branco**, é lida como continuação do pai e acusa um bloco alterado que não existiu.
- **Blocos cercados por ``` são ignorados** por inteiro — protegem JSON, mas escondem qualquer coisa dentro deles.
- **Prosa e tabelas fora de bullets não são verificadas.**
- **Arquivo novo não existe na baseline** e é reprovado por definição: commite a spec antes de reorganizá-la.

---

## Adotando num projeto existente

O método começa pequeno: uma mestra, um artefato, e a regra no `AGENTS.md`. Não é preciso especificar o sistema inteiro antes de ganhar algo com ele.

- [ ] `AGENTS.md` na raiz, com o bloco canônico
- [ ] `specs/` na raiz, com a mestra `<Produto>.spec` curta — cinco bullets bons valem mais que cinquenta vagos
- [ ] `.claude/skills/` com as duas skills e o `verificar.py`
- [ ] primeiro commit de `specs/` — sem ele não existe baseline nem verificação
- [ ] um artefato especificado de ponta a ponta, como piloto
- [ ] README e wiki passam a **apontar** para `specs/` em vez de duplicar regra

Ordem que funciona: **spec primeiro, um artefato por vez, escrito enquanto o código está aberto** — descrevendo o comportamento, não a implementação. O que ainda não foi especificado não é dívida; vira dívida quando alguém mexe nele sem spec.

---

## Erros comuns

- **Consertar a spec para ela bater com o código.** É o erro que o método inteiro existe para impedir.
- **Inventar requisito** onde a spec é omissa, em vez de perguntar.
- **Implementar além do diff** ("aproveitei para ajustar...").
- **Misturar reorganização e mudança de requisito** no mesmo commit.
- **Reportar concluído com o verificador vermelho**, ou tratar `exit 2` como sucesso.
- **Descrever a solução** (bibliotecas, SQL, nomes de classes) em vez da regra.
- **Duas regras num bullet**, o que impede marcá-lo como cumprido.
- **Variante de nome canônico por descuido** (`## Fora de escopo` em vez de `## Fora do escopo`) — passa na leitura e reprova na verificação.
- **Escrever no futuro** ("vai exibir"), no condicional ("poderia exibir") ou como tarefa ("implementar X").

---

## O que o PTDD não é

- **Não é framework nem template de PRD.** Não há schema, CLI de geração ou cerimônia: é markdown, git e duas skills.
- **Não é ticket.** Nada é "fechado" — a regra vale enquanto o sistema existir.
- **Não é documentação gerada.** A spec é escrita à mão, antes do código, e revisada como código.
- **Não é um prompt maior.** O que separa PTDD de simplesmente pedir ao agente é a verificação.

---

## Quando não usar

- **Exploração e protótipo**: enquanto a forma está em descoberta, a spec vira ficção. Especifique quando estabilizar.
- **Refatoração interna**: se o comportamento observável não muda, não há spec a mudar.
- **Projeto individual e pontual**: o custo só se paga quando alguém — humano ou agente — precisa saber o que o sistema deve fazer sem ler o código.

---

## Requisitos

- `git` e um repositório com ao menos um commit (o verificador precisa de baseline)
- Python 3.10+ para o `verificar.py` (apenas biblioteca padrão)
- Um agente que leia `AGENTS.md` e skills no formato `SKILL.md` — Claude Code, por exemplo

---

## Status

Beta, em uso em produção. Pontos ainda em convergência:

- **Extensão:** `.spec` é o padrão documentado; o `verificar.py` deste repositório ainda procura `.pt` e será atualizado.
- **Taxonomia por perfil:** a versão em uso evoluiu para perfis — `mestre` (`<Produto>.spec`, todas as canônicas + `## Testes`), `pagina` (`specs/paginas/**`, `specs/admin/**`), `componente` (`specs/componentes/**`, canônicas + `## Propriedades` e `## Labels`) — com vocabulário próprio; o `verificar.py` daqui ainda usa uma lista única.
- **Nome das skills:** singular (`implementar-spec`) e plural (`implementar-specs`) convivem nos projetos; a documentação usa o plural.

---

## Licença

[MIT](LICENSE).
