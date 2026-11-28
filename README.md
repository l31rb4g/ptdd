# PTDD — Plain Text Driven Development

**Especificações em texto puro que o agente lê, implementa e não pode reescrever.**

## O que é

Uma pasta `specs/` na raiz do projeto. Cada arquivo descreve um artefato do sistema em bullets curtos, no presente do indicativo. O agente lê o diff das specs e implementa; o código é a implementação da spec, nunca o contrário.

Sem história de usuário, sem ticket, sem prazo, sem critério de aceite.

> Em produção em 3 projetos: **28 specs, 537 regras** escritas à mão e implementadas por agentes.

### A documentação é ativa

No fluxo tradicional a documentação vem **depois** da implementação: o código é escrito primeiro, dita as regras, e a doc corre atrás para descrever o que sobrou. Ela é passiva — reflexo do código, sempre um passo atrás, e desatualizada no minuto seguinte.

Aqui a ordem inverte. A spec vem antes, dita as regras, e o código corre atrás para cumpri-las. A documentação é ativa — é ela que dirige.

Isso **rebaixa o código**. Ele deixa de ser o dono da verdade: quem manda é a spec, e o código é quem segue. Quando os dois divergem, não se ajusta a doc ao código — ajusta-se o código à doc.

| | Tradicional | PTDD |
|---|---|---|
| Ordem | código → doc | doc → código |
| Papel da doc | passiva: descreve o que sobrou | ativa: dirige o que será feito |
| Dono da verdade | o código | a spec |
| Quando divergem | a doc se ajusta | o código se ajusta |

## Por quê?

### Para quem é

- Para quem já usa um agente de código (Claude Code, Codex, Cursor) e já viu o agente "consertar" a spec para ela bater com o que ele fez
- Para quem escreve spec e ela envelhece: vira documentação de algo que o sistema não faz mais
- Para quem quer saber **o que** o sistema deve fazer sem ler o código

### Descritivo, não imperativo

O esquema antigo é o prompt em formato de história ou de tarefa: *"como administrador, quero um botão de exportar para..."*, *"implemente a validação de CPF"*. É imperativo e descartável — descreve o que alguém deve fazer, e deixa de valer no instante em que é feito.

A spec não manda fazer nada. Descreve o que o sistema **é agora**, no presente do indicativo:

```
- O checkout tem 3 etapas
- NUNCA exibir dados de outra conta
- O usuário informa o e-mail e recebe um código de acesso
```

Não "implemente 3 etapas", não "lembre-se de filtrar por conta", não "crie o fluxo de login". Se a regra, lida em voz alta, soa como pedido, está escrita errado.

| Prompt em história ou tarefa | Spec |
|---|---|
| Descreve o que falta fazer | Descreve o que já é verdade |
| Vale até ser executado | Vale enquanto o sistema existir |
| O agente infere o estado final | O estado final está escrito |
| Cada pedido recomeça a conversa | O diff mostra só o que mudou |
| "Pronto" encerra | Não tem fim: tem versão |

Não é preciosismo gramatical. Um prompt imperativo obriga o agente a decidir o estado final; uma spec no presente já o declara — e é por isso que dá para cobrar dele que não mude sozinho.

### A história é um diff

Uma história bem escrita descreve o sistema indo de um estado A para um estado B: "hoje é assim, depois passa a ser assado". É, na prática, um diff — e isso até fica documentado, no quadro de histórias, no backlog, no changelog.

O que nunca é escrito é o **todo**: como o sistema funciona hoje, depois de dez, cem, mil histórias aplicadas. Quem chega depois soma os deltas de cabeça — ou lê o código.

Com spec, a lógica é inversa: o documento é o **estado corrente do sistema, descrito por inteiro**.

| | Documentado formalmente | Sem documento próprio |
|---|---|---|
| História, ticket, backlog | o delta: A → B | o todo |
| Spec | o todo: o presente, completo | o delta |

O delta não se perde: continua no `git log`, no `blame`, no histórico de commits. Só não ganha documento próprio — e é por isso que não desatualiza.

### A decisão não se perde

No método tradicional, o trabalho mora na conversa: prompt imperativo, às vezes um planning, discussão de como implementar — e quando a tarefa fecha, tudo isso evapora. Sobra o código, que conta *como* foi feito, e nada sobre o que havia sido decidido.

Na spec, o que era conversa vira regra: escrita e versionada junto com o código, sem ata, sem documento paralelo, sem cópia do diff.

O planejamento vira spec antes de virar código, e não precisa ser refeito na próxima tarefa nem reexplicado para o próximo agente: o contexto está no repositório, não na conversa.

O que continua sendo conversa — e está tudo bem: **como** implementar (a spec não manda), qual biblioteca usar (a menos que seja restrição), em que ordem atacar os passos.

## Como funciona

### Comece em 5 minutos

```bash
# 1. a regra, na raiz do projeto
#    (se o projeto já tem AGENTS.md, acrescente o bloco ao final em vez de sobrescrever)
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

Daqui em diante: edite a spec, rode `/implementar-specs`, e o agente atualiza o código. O detalhamento está em [instalação](docs/agentes.md).

### Como é uma spec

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

Uma frase por regra, indentação de 2 espaços, `###` para subdividir. É markdown comum — lê-se no GitHub, no editor, no `git diff` e no agente.

O formato completo — nomes de arquivo, seções canônicas, perfis, como escrever cada bullet — está em [docs/formato.md](docs/formato.md).

### O ciclo

1. A mudança **começa na spec**: edita-se o `.spec` do artefato
2. O diff de `specs/` é a tarefa — ele diz **o que** mudou
3. O agente implementa só o que a spec pede, até o código bater com ela
4. A verificação roda: os testes do projeto e, quando a spec foi reorganizada, o `verificar.py` prova que nenhum bullet mudou de texto
5. A spec **não** é ajustada depois. Ela é o registro do que foi decidido

Spec nova aparece no `git status`, não no `git diff`:

```bash
git status --short specs   # spec nova, ainda não rastreada
git diff specs             # alteração no working tree
git diff --cached specs    # o que já foi para o index
git diff HEAD -- specs     # staged + working tree
```

Diff vazio = não há nada para implementar: a resposta certa é perguntar, não sair mexendo no código. E reorganizar a spec (estrutura) e alterar a spec (requisito) nunca vão no mesmo commit.

## Regras do método

- A fonte da verdade é `specs/` — e ela **nunca** é editada pelo agente que implementa
- As specs descrevem o funcionamento atual do sistema, no presente do indicativo — nunca o passado, nunca o futuro
- As specs não dão instruções ao agente nem têm formato de história ou de tarefa
- Se o código e a spec divergem, quem muda é o código
- A spec guarda o presente. Diff, histórico e changelog são do git — nunca duplicados na spec

## A prova

`verificar.py` compara `specs/` com o último commit e falha se **um único bullet** mudou de texto durante uma reorganização. É o que impede o agente (ou você, com pressa) de "ajustar" a spec em vez de arrumar o código:

```
$ python3 .claude/skills/organizar-specs/verificar.py
FALHA specs/Pagina.spec  (2 blocos, 0 movidos)

VIOLADO
  specs/Pagina.spec:
         - DESAPARECEU (na baseline): - Não permitir dois nomes iguais
         - APARECEU (não estava na baseline): - Não permitir dois nomes igual

  1 bloco alterado/removido   1 bloco criado   0 problemas de estrutura
  Reverta: um bullet nunca muda de texto, só de lugar.
```

Bullets podem mudar de seção — isso sai como "movido", não como erro.

| Exit code | Significado |
|---|---|
| `0` | Nenhum bullet mudou de texto; estrutura dentro do vocabulário |
| `1` | Violação: bullet alterado, criado ou removido, ou seção fora da taxonomia |
| `2` | Não deu para verificar (sem commit, sem `*.spec`, arquivo fora do projeto) |

`2` não é aprovação: sem baseline não existe prova. E o que o verificador **não** prova está documentado em [limites](docs/agentes.md#o-que-ele-não-prova).

## No que PTDD não é

- **Não é framework nem template de PRD.** Não há schema, CLI de geração nem cerimônia: é markdown, git e duas skills.
- **Não é ticket.** Nada é "fechado" — a regra vale enquanto o sistema existir.
- **Não é documentação gerada.** A spec é escrita à mão, antes do código, e revisada como código.
- **Não é um prompt maior.** O que separa PTDD de "pedir para o agente" é a verificação: sem bullet alterado, sem requisito inventado.

## Quando não usar

- **Exploração e protótipo**: enquanto a forma está sendo descoberta, a spec vira ficção — especifique quando estabilizar
- **Refatoração interna**: se o comportamento observável não muda, não há spec a mudar
- **Projeto de uma pessoa, uma vez**: o custo só se paga quando alguém — humano ou agente — precisa saber o que o sistema deve fazer sem ler o código

## Requisitos

- `git`, e um repositório com pelo menos um commit (o verificador precisa de baseline)
- Python 3.10+ para o `verificar.py` (só biblioteca padrão)
- Um agente que leia `AGENTS.md` e skills no formato `SKILL.md` — Claude Code, por exemplo

## Documentação

| Documento | Assunto |
|---|---|
| [docs/formato.md](docs/formato.md) | Como escrever uma spec: arquivos, nomes, seções, perfis, bullets |
| [docs/agentes.md](docs/agentes.md) | Como instalar e usar: `AGENTS.md`, as duas skills, o que o `verificar.py` prova e o que não prova, adoção num projeto existente |

## Status

Beta, em uso em produção. O que ainda está convergindo:

- **Extensão:** `.spec` é o padrão documentado aqui; o `verificar.py` deste repositório ainda procura `.pt` e vai ser atualizado para `.spec`
- **Taxonomia por perfil:** a versão em uso nos projetos evoluiu para perfis (`mestre`, `pagina`, `componente`) com vocabulário próprio; o `verificar.py` daqui ainda tem uma lista única
- **Nome das skills:** singular (`implementar-spec`) e plural (`implementar-specs`) convivem nos projetos; a documentação usa o plural

## Licença

[MIT](LICENSE).
