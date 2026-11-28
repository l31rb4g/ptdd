# Formato da pasta `specs/`

Como a pasta se organiza, o que vai em cada arquivo e como escrever os bullets. Nada aqui é específico de um produto.

## Papel da pasta

- `specs/` é a **fonte da verdade** do projeto: o código é a implementação dela
- Quando código e spec divergem, o que muda é o **código**. Spec não se "ajusta" ao que foi implementado
- A spec diz **o que** o sistema faz e **quais regras valem** — o *como* só aparece nas seções que existem justamente para isso (`## Dados / API`, `## Implementação`)
- Spec é versionada junto com o código: o diff das specs mostra a intenção antes da implementação

## Organização dos arquivos

```
specs/
├── <Produto>.spec                  # spec mestra
├── paginas/<area>/<NomePagina>.spec
├── componentes/<NomeComponente>.spec
└── <area>/<Nome>.spec              # outros agrupamentos (ex. admin/, checkout/)
```

- **Um artefato, um arquivo.** Cada página, componente ou painel tem o seu.
- **Um nível de pasta, no máximo dois.** `specs/paginas/monitoramento/Worker.spec` ainda se lê; `specs/paginas/a/b/c/x.spec` não.
- **A pasta é o lugar do artefato na aplicação**: páginas agrupadas por área (pastas em minúsculas), componentes num diretório só.
- **A mestra** leva o nome do produto e concentra o que é global: objetivo, fora do escopo, comportamento e regras gerais, interface geral, API, e os temas transversais (contas, assinatura, login, integrações, testes).
- Regra de negócio não mora em README, wiki nem comentário: mora em `.spec`.
- **Nunca duplique regra.** Se vale para todo o sistema, fica na mestra; o arquivo do artefato só repete o que é específico dele.

## Nomes

- **Nome do arquivo = nome do artefato**, em PascalCase, sem espaços: `EditarPagina.spec`, `CardPaginas.spec`, `ReguaEmails.spec`.
- Nome do arquivo e H1 do arquivo contam a mesma história: `Pagina.spec` tem `# Página`. Acento no H1 é livre; no nome do arquivo, evite.
- Nome do artefato é o nome que ele tem **no sistema**, não o nome do arquivo de código dele. `specs/componentes/Pagina.spec` governa a linha da página monitorada — não `front/js/componentes/Pagina.js`.
- Arquivo que governa um conjunto (não um artefato único) usa nome no plural: `ReguaEmails.spec`, `Listagem de contas` na mestra.

## Anatomia de um arquivo

- A **primeira linha** é `# <Nome do artefato>`, o único H1 do arquivo
- Depois, só seções `##` com títulos do vocabulário (abaixo) ou seções próprias justificadas
- Subdivisões usam `###` dentro da seção — nunca um arquivo novo só para subdividir
- Um arquivo com só `## Objetivo` é uma spec válida
- Seção vazia (só o título) funciona como "ainda não especificado" — use com parcimônia, e nunca em spec recém-criada

## Vocabulário canônico

Só o nível `##` é canônico. `###` é livre.

| Seção | O que entra |
|---|---|
| `## Objetivo` | Uma frase: para que o artefato existe |
| `## Fora do escopo` | O que ele **não** cobre (evita suposição de quem lê) |
| `## Comportamento` | Dinâmica: o que acontece quando, em que ordem, em reação a quê |
| `## Regras` | Obrigações, proibições e invariantes |
| `## Interface` | O que aparece na tela: layout, elementos, estados, variações |
| `## Status` | Enumerações de estado do domínio e o que cada uma significa |
| `## Dados / API` | Endpoints, payloads, persistência, formatos |
| `## Implementação` | Restrições técnicas que a solução precisa respeitar |

### Ordem

```
Objetivo → Fora do escopo → Comportamento → Regras → Interface → Status
→ seções próprias de assunto
→ Dados / API → Implementação
→ seções próprias de verificação
```

Todas as canônicas são opcionais; as que existirem precisam respeitar essa ordem.

### Perfis

O tipo de arquivo define o vocabulário esperado. O `verificar.py` usa isso para saber o que cobrar:

| Perfil | Onde | Vocabulário |
|---|---|---|
| `mestre` | `<Produto>.spec` na raiz | todas as canônicas + `## Testes` |
| `pagina` | `specs/paginas/**`, `specs/admin/**` | canônicas (com `## Status`) |
| `componente` | `specs/componentes/**` | canônicas + `## Propriedades` e `## Labels` |

## Seções próprias

Seções `## <Assunto>` são bem-vindas quando o artefato tem um assunto que não cabe em nenhuma canônica. Elas moram em **duas faixas**:

- **Faixa de assunto** — depois de `## Status` e antes de `## Dados / API`: o domínio do artefato
- **Faixa de verificação** — depois de `## Implementação`: o que prova e o que limita o artefato

O que não vale é enfiar seção própria entre `## Dados / API` e `## Implementação`, ou criar guarda-chuva vago (`## Observações`, `## Geral`, `## Diversos`).

### Catálogo

Seções que já aparecem em pelo menos um projeto em uso — nenhuma delas é hipótese.

| Seção | Quando usar |
|---|---|
| `## Glossário` / `## Definições` | O artefato usa termos do domínio que o leitor não conhece, ou dá nome a variáveis de URL/payload |
| `## Como interpretar as specs` | Convenções de escrita que valem no projeto inteiro (ex. `$FOO` = variável de ambiente) |
| `## Fluxo principal` | A dinâmica é longa e sequencial o bastante para virar lista numerada |
| `## Etapas` | O artefato tem passos com regra própria, cada um com seus campos |
| `## Como criar/editar X` | O caminho de uso é o requisito (passo a passo do usuário) |
| `## Contas`, `## Equipe`, `## Assinatura`, `## Planos` | Modelo de negócio multi-tenant na mestra |
| `## Login` | Autenticação e ciclo de sessão, quando não é uma página isolada |
| `## API Keys` | Credenciais de integração por conta |
| `## Propriedades` | Campos editáveis do artefato e o tipo de cada um |
| `## Labels` | Conjunto de indicadores com regra de exibição, cor e limite |
| `## Filtros`, `## Exportação` | Recorte específico de uma listagem |
| `## Avisos` | Quem é notificado, quando e por qual canal |
| `## Fila`, `## Gateway`, `## Tracking`, `## MCP` | Integração ou subsistema com contrato próprio |
| `## Testes` | O que a suíte automatizada precisa cobrir e como roda |
| `## Casos de borda` | O que acontece nas condições incomuns |
| `## Impedimentos` | Condições que bloqueiam o fluxo inteiro |

Duas observações sobre esse catálogo:

- **`## Regras de X`** só se justifica quando existem vários domínios de regra no mesmo arquivo e um `## Regras` viraria catch-all. Prefira `## Regras` com `###` dentro.
- **`## Testes` na mestra** é o combinado mais frequente: o "como testar" é global, o "o que testar" fica no artefato.

## Como escrever os bullets

- **Um bullet = uma regra verificável.** Frase direta, sem destinatário. Comportamento observável no presente do indicativo ("A lightbox é exibida", "O sistema não permite dois nomes iguais"); invariante absoluta em infinitivo atemporal ("NUNCA exibir dados de outra conta", "SEMPRE validar o CPF antes de salvar").
- **Idioma único** no projeto inteiro, com o vocabulário do domínio.
- **Caixa alta para invariantes fortes**: SEMPRE, NUNCA, TODOS, TUDO, APENAS. Se tudo está em caixa alta, nada está.
- **Recuo de 2 espaços por nível**, sempre com `-`.
- **Só `-`.** Listas numeradas (`1.`) e `*` quebram a verificação de estrutura — não são verificadas e passam batido numa reorganização.
- Use sub-listas para alternativas e condições:

  ```
  - Se o plano for X:
    - Exibe o botão A
    - Oculta o botão B
  ```

- **Números explícitos**: prazos, limites, tamanhos e quantidades sempre com valor concreto. "Resposta rápida" não é regra; "em até 2 segundos" é.
- **Comportamento observável, não a solução**: nomes de classe, tabela e função ficam de fora — exceto em `## Dados / API` e `## Implementação`, onde a restrição técnica é o próprio requisito.
- Ao citar outro artefato, cite **pelo nome dele**, não pelo caminho do arquivo de código.
- Bullets curtos. Regra longa com "e" no meio costuma ser duas regras — separe.
- Linha de continuação existe e é permitida (bullet que quebra em duas linhas é **um** bullet), mas o bullet que precisa de três linhas provavelmente são três.

## Exemplos

Mínimo — só o que o artefato precisa:

```
# Relatorio

## Objetivo
Oferecer uma página com o resumo de vendas do período.

## Regras
- Deve aceitar um período de no máximo 90 dias
- NUNCA exibir dados de outra conta

## Interface
- Deve exibir o total vendido e a quantidade de pedidos
- Se não houver venda no período, exibe estado vazio com o texto "Sem vendas"

## Dados / API
- GET /api/v1/relatorio?de=&ate=

## Implementação
- Deve ser somente leitura
```

Componente com `###` e regra de exibição:

```
# LabelSsl

## Objetivo
Indicar quantos dias faltam para o certificado SSL da página expirar.

## Comportamento
- Só aparece se a página monitorada for https

## Regras
- Deve exibir o tempo restante em dias
- Cores:
  - Verde: 30 dias ou mais
  - Amarelo: de 3 a 30 dias
  - Vermelho: menos de 3 dias
  - Cinza: não medido

### Valor esperado
- Não tem valor esperado editável — o limite é fixo

## Propriedades
- Nenhuma (somente leitura)
```

## Erros comuns

- Descrever a solução (bibliotecas, SQL, nomes de classes) em vez da regra
- Deixar regra implícita só no código
- Criar seção guarda-chuva (`## Observações`) em vez de usar os títulos canônicos
- Título do arquivo diferente do nome do artefato, ou nome do artefato diferente do que existe no sistema
- Bullet com duas regras juntas: não dá para marcar como cumprida
- Repetir na página uma regra que já está na mestra
- Variante de nome canônico por descuido (`## Fora de escopo` em vez de `## Fora do escopo`) — passa na leitura e reprova na verificação
- Especificar no futuro ("vai exibir"), no condicional ("poderia exibir") ou como tarefa ("implementar X")
