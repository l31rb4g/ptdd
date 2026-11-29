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

Depois disso: edite a spec, rode `/implementar-specs` e o agente atualiza o código. Detalhes em [docs/agentes.md](docs/agentes.md).

---

## Formato de uma spec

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

Uma frase por regra, indentação de 2 espaços, `###` para subdividir. É markdown comum: lê-se no GitHub, no editor, no `git diff` e pelo agente.

`## Objetivo` é a exceção que usa infinitivo, por descrever um propósito em vez de uma regra. Fora dela, comportamento observável exige sujeito e tempo (`A lightbox é exibida`); invariantes absolutas ficam atemporais (`NUNCA exibir dados de outra conta`).

O formato completo está em [docs/formato.md](docs/formato.md).

---

## O ciclo

1. A mudança começa na spec: edita-se o `.spec` do artefato.
2. O diff de `specs/` é a tarefa — ele determina **o que** mudou.
3. O agente implementa apenas o que a spec descreve, até o código convergir.
4. A verificação roda os testes do projeto e, quando a spec foi reorganizada, o `verificar.py`.
5. A spec não é ajustada depois. Ela é o registro do que foi decidido.

Spec nova aparece no `git status`, não no `git diff`:

```bash
git status --short specs   # spec nova, ainda não rastreada
git diff specs             # alteração no working tree
git diff --cached specs    # o que já foi para o index
git diff HEAD -- specs     # staged + working tree
```

Diff vazio significa que não há nada para implementar — nesse caso, **perguntar**, não alterar o código. Reorganizar a spec (estrutura) e alterar a spec (requisito) nunca vão no mesmo commit.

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

`2` não é aprovação: sem baseline não existe prova. O que o verificador não cobre está em [docs/agentes.md](docs/agentes.md#o-que-ele-não-prova).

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

## Documentação

| Documento | Assunto |
|---|---|
| [docs/formato.md](docs/formato.md) | Como escrever uma spec: arquivos, nomes, seções, perfis, bullets |
| [docs/agentes.md](docs/agentes.md) | Instalação e uso: `AGENTS.md`, skills, limites do `verificar.py`, adoção em projeto existente |

---

## Status

Beta, em uso em produção. Pontos ainda em convergência:

- **Extensão:** `.spec` é o padrão documentado; o `verificar.py` deste repositório ainda procura `.pt` e será atualizado.
- **Taxonomia por perfil:** a versão em uso evoluiu para perfis (`mestre`, `pagina`, `componente`) com vocabulário próprio; o `verificar.py` daqui ainda usa uma lista única.
- **Nome das skills:** singular (`implementar-spec`) e plural (`implementar-specs`) convivem nos projetos; a documentação usa o plural.

---

## Licença

[MIT](LICENSE).
