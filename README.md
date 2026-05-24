# Refactor-Arch — Skill de Auditoria e Refatoração para MVC

Entrega do desafio **"Criação de Skills — Refatoração Arquitetural Automatizada"**. A skill `refactor-arch` é um engine agnóstico de tecnologia projetado para auditar codebases legadas, detectar anti-patterns de segurança, arquitetura e qualidade de código com base em princípios **MVC e SOLID**, gerar relatórios estruturados com severidade, solicitar validação humana e executar refatoração automatizada de forma segura e determinística.

## Features

- Engine de auditoria arquitetural multi-stack (Python/Flask + Node/Express)
- Pipeline completo de refatoração MVC (detectar → reportar → transformar)
- Sistema de detecção de anti-patterns com foco em segurança
- Análise de conformidade arquitetural baseada em SOLID e MVC
- Relatórios estruturados com classificação de severidade (CRITICAL → LOW)
- Ponto de aprovação humana antes de qualquer alteração no código (human-in-the-loop)
- Camada de análise estática agnóstica de tecnologia
- Detecção de APIs depreciadas em diferentes ecossistemas
- Separação automática de camadas (Routes, Controllers, Services, Repositories)
- Playbook de refatoração baseado em transformações determinísticas

A skill foi validada e executada com sucesso em 3 cenários distintos fornecidos no repositório base:
1. **`code-smells-project`**
2. **`ecommerce-api-legacy`**
3. **`task-manager-api`**

---

## Resumo Executivo

O sistema refactor-arch foi projetado como um pipeline determinístico para analisar e modernizar backends legados, transformando-os em uma arquitetura MVC limpa e consistente.

O engine opera através de:

1. Análise da estrutura do projeto e inferência de stack
2. Fase de auditoria de segurança e arquitetura
3. Fase de transformação automática para MVC

O sistema foi validado em 3 sistemas legados propositalmente vulneráveis e conseguiu identificar de forma consistente:

- SQL Injection
- Falhas de controle de autenticação
- Implementações criptográficas fracas
- God Classes (classes excessivamente centralizadas)
- Padrões de N+1 queries
- Inconsistências transacionais
- Uso de APIs depreciadas
- Violações de limites arquiteturais

No total, foram identificados 43 achados, incluindo 15 vulnerabilidades classificadas como CRÍTICAS.

---

## Princípios de Design

O sistema foi construído com base nos seguintes princípios de engenharia:

- **Detecção determinística em vez de inferência heurística**
- **Análise estática agnóstica de stack, sem regras específicas de framework**
- **eparação estrita entre análise, relatório e mutação (sem efeitos colaterais durante a detecção)**
- **Ponto de aprovação humana antes de qualquer operação destrutiva**
- **Refatoração baseada em transformações, em vez de reescrita completa do sistema**

---

## Threat Model

O engine refactor-arch assume um ambiente legado de confiança zero (zero-trust), onde:

- Os códigos podem conter vulnerabilidades intencionais ou acidentais
- Nenhuma confiança é atribuída a autenticação, validação de entrada ou camada de persistência
- Segredos podem estar expostos no código-fonte ou em variáveis de ambiente
- APIs são consideradas expostas publicamente por padrão (premissa zero-trust)
- O sistema opera sem conhecimento prévio da integridade arquitetural

---

## Limitações

- Não realiza profiling de performance em tempo de execução
- Análise exclusivamente estática (sem execução dinâmica do código)
- Possível classificação incorreta de regras de negócio específicas do domínio
- Refatoração baseada em arquitetura MVC convencional
- Suporte limitado a sistemas altamente distribuídos ou orientados a eventos

---

## Melhorias Futuras

- Introdução de análise semântica baseada em AST além de regex
- Suporte nativo para detecção de topologias de microserviços
- Expansão do playbook para arquiteturas orientadas a eventos (Kafka, RabbitMQ)
- Pré-visualização automática de diffs antes da fase de mutação
- Implementação de score de risco de segurança (índice de 0 a 100)

---

## A) Análise Manual dos Projetos

Conforme os requisitos do desafio, antes da execução da automação, foi realizada uma auditoria manual detalhada de cada projeto. Os relatórios completos contendo classificação por severidade, evidências e impacto encontram-se nos respectivos arquivos:

*   [`code-smells-project/README.md`](./code-smells-project/README.md#análise-manual) — API de e-commerce Python/Flask
*   [`ecommerce-api-legacy/README.md`](./ecommerce-api-legacy/README.md#análise-manual) — LMS API Node/Express com fluxo de checkout
*   [`task-manager-api/README.md`](./task-manager-api/README.md#análise-manual) — Task Manager Python/Flask

Abaixo está o resumo dos principais achados utilizados como base para calibrar o engine:

### 1. code-smells-project (Python/Flask, monolítico)

| Problema | Severidade | Impacto |
|---|---|---|
| SQL Injection via string concatenation em todas as queries | **CRITICAL** | Payload `' OR 1=1 --` permite bypass total de autenticação e manipulação destrutiva do banco |
| `/admin/query` executa SQL arbitrário sem autenticação | **CRITICAL** | Execução remota de queries administrativas sem controle de acesso |
| `SECRET_KEY` hardcoded + `debug=True` em `0.0.0.0` | **CRITICAL** | Exposição do console Werkzeug com potencial RCE |
| Senhas armazenadas em texto puro | **CRITICAL** | Exposição total de credenciais em caso de vazamento |
| `to_dict()` expõe campo `senha` | **CRITICAL** | Exfiltração de credenciais via API pública |
| God files sem separação MVC | **CRITICAL** | Violação estrutural completa de separação de responsabilidades |
| SQLite global sem isolamento por thread | **HIGH** | Corrupção de dados sob concorrência |
| `criar_pedido` sem transação | **HIGH** | Inconsistência de estado em falhas parciais |
| N+1 queries em listagens | **MEDIUM** | Degradação linear de performance em escala |
| Validação duplicada entre endpoints | **MEDIUM** | Violação de consistência de regras de negócio |
| Exception handling expondo erros internos | **MEDIUM** | Vazamento de detalhes internos do sistema |
| Fake authentication em `/login` | **MEDIUM** | Bypass de autenticação real |
| Logging com `print` | **LOW** | Baixa observabilidade operacional |
| Magic numbers em regras de negócio | **LOW** | Baixa manutenibilidade |
| Uso de `datetime.utcnow()` | **LOW** | API legada com depreciação futura |

### 2. ecommerce-api-legacy (Node/Express, callback-heavy architecture)

| Problema | Severidade | Impacto |
|---|---|---|
| Credenciais de produção hardcoded (`pk_live_`) | **CRITICAL** | Exposição direta de segredos financeiros |
| Algoritmo `badCrypto` sem salt | **CRITICAL** | Criptografia reversível por ataques de dicionário |
| Endpoints sem autenticação | **CRITICAL** | Acesso irrestrito a dados sensíveis e operações destrutivas |
| God Class `AppManager` | **CRITICAL** | Baixa testabilidade e acoplamento extremo |
| Checkout logic no controller | **HIGH** | Violação de separação de responsabilidades |
| Ausência de transações | **HIGH** | Registros inconsistentes em falhas parciais |
| Global mutable state | **HIGH** | Inconsistência em ambiente concorrente |
| N+1 queries manuais | **MEDIUM** | Ineficiência em consultas agregadas |
| Campos abreviados sem validação | **MEDIUM** | Entrada de dados não confiável |
| Respostas inconsistentes | **MEDIUM** | Integração instável com clientes |
| Logging de cartão de crédito | **LOW** | Violação de conformidade PCI-DSS |

### 3. task-manager-api (Flask + SQLAlchemy, parcialmente estruturado)

| Problema | Severidade | Impacto |
|---|---|---|
| Credenciais hardcoded | **CRITICAL** | Exposição de segredos de infraestrutura |
| MD5 sem salt para senhas | **CRITICAL** | Hashing criptograficamente quebrado |
| Falta de autenticação em rotas destrutivas | **CRITICAL** | Exclusão não autorizada de dados |
| Debug mode exposto | **CRITICAL** | Risco de execução remota de código |
| DTO vazando hashes | **CRITICAL** | Exfiltração de dados sensíveis |
| Business logic em handlers | **HIGH** | Baixa testabilidade e reutilização |
| JWT forjado por concatenação | **HIGH** | Identidade não confiável |
| Remoção sem transação | **HIGH** | Inconsistência de dados |
| Validações duplicadas | **HIGH** | Complexidade acoplada |
| N+1 via ORM lazy loading | **MEDIUM** | Ineficiência de consultas |
| Bare exception handling | **MEDIUM** | Mascaramento de falhas críticas |

---

## Como a Skill Funciona Internamente

O sistema opera como um pipeline determinístico em 3 fases:

### Phase 1 — Fase 1 — Análise do Projeto

- Detecção da linguagem
- Inferência de framework
- Identificação do banco de dados
- Classificação da arquitetura

### Phase 2 — Auditoria de Arquitetura
- Detecção de anti-patterns de segurança
- Validação de limites do MVC
- Análise de qualidade de código
- Identificação de APIs depreciadas

Geração de achados estruturados contendo:
- nível de severidade
- evidência em nível de arquivo
- impacto de negócio
- recomendação de correção

### Fase 3 — Refatoração Automatizada
Aplica transformações determinísticas como:
- separação de camadas MVC
- extração de serviços (Service Layer)
- injeção de middleware de autenticação
- sanitização de DTOs
- aplicação de limites transacionais
- abstração de repositórios
- centralização do tratamento de erros

---

## B) Construção da Skill

### Arquitetura da skill

```
.claude/skills/refactor-arch/
├── SKILL.md                            # prompt — fluxo de 3 fases
└── references/
    ├── project-analysis.md             # heurísticas de detecção (Fase 1)
    ├── anti-patterns.md                # 18 anti-patterns com sinais (Fase 2)
    ├── report-template.md              # formato do relatório (Fase 2)
    ├── mvc-guidelines.md               # alvo arquitetural + layouts por stack (Fase 3)
    └── refactor-playbook.md            # 14 transformações antes/depois (Fase 3)
```

O `SKILL.md` atua apenas como orchestrator. Cada referência é carregada sob demanda por fase. A Fase 2 termina com um checkpoint explícito de aprovação humana antes da mutação.


### Catálogo de Anti-patterns (18)

- **CRÍTICO (6):** SSQL Injection, Segredos hardcoded, Hashing de senha fraco, Falta de autenticação em endpoints críticos, Debug mode exposto, God File
- **ALTO (4):** Lógica de negócio no controller, Estado global mutável, Falta de transação, Vazamento de dados sensíveis
- **MÉDIO (5):** Consultas N+1, Validação duplicada, APIs depreciadas (por ecossistema), Exception handling inadequado, Fake authentication
- **BAIXO (3):** Logging inadequado, Magic numbers, Anti-padrões de estilo/idiomáticos

---
Playbook de Transformação (14 padrões)

Inclui refactors determinísticos como:
- parameterized queries
- migração para bcrypt
- extração de service layer
- encapsulamento de transações
- sanitização de DTOs
- introdução de repository pattern
- centralização de tratamento de erros
- remoção de god objects

Ordem de execução prioriza: segurança → arquitetura → performance → qualidade → legacy cleanup.

### Como a skill se tornou agnóstica

1. **Detection-first approach:** análise baseada em evidência estrutural (imports, configs, patterns)
2. **Schema-driven architecture rules:** MVC definido como contrato conceitual, não framework específico
3. **Cross-language transformation parity:** padrões aplicados igualmente em Python e JavaScript

---

### Desafios resolvidos

- Reclassificação de missing auth como CRITICAL em endpoints destrutivos
- Separação formal de deprecated APIs como categoria própria
- Adaptação para projetos parcialmente estruturados sem quebrar heurísticas de MVC

---

## C) Resultados

### Resumo dos relatórios de auditoria

| Projeto | Total | CRITICAL | HIGH | MEDIUM | LOW | Relatório |
|---|---:|---:|---:|---:|---:|---|
| code-smells-project | 16 | 6 | 2 | 4 | 4 | [`reports/audit-project-1.md`](./reports/audit-project-1.md) |
| ecommerce-api-legacy | 13 | 4 | 3 | 3 | 3 | [`reports/audit-project-2.md`](./reports/audit-project-2.md) |
| task-manager-api | 14 | 5 | 4 | 2 | 3 | [`reports/audit-project-3.md`](./reports/audit-project-3.md) |

### Resumo consolidado

| Métrica | Valor |
|---|---:|
| Projetos analisados | 3 |
| Findings totais | 43 |
| Vulnerabilidades CRITICAL | 15 |
| Taxa de detecção de falhas graves | 100% |

### Antes / depois

**Projeto 1 — code-smells-project:**
```
antes                         depois
app.py                        app.py                  ← composition root
controllers.py (293 LoC)      config.py               ← env vars
models.py (315 LoC)           controllers/            ← Blueprints por domínio
database.py                   services/               ← regra de negócio
                              repositories/           ← acesso a dados
                              db/connection.py        ← factory por request
                              middleware/             ← auth + error_handler
                              utils/
```

**Projeto 2 — ecommerce-api-legacy:**
```
antes                         depois
src/app.js                    src/app.js              ← buildApp() composition root
src/AppManager.js (God Class) src/config.js           ← process.env
src/utils.js (badCrypto)      src/controllers/
                              src/services/           ← checkout/report/user
                              src/repositories/       ← 6 repos por agregado
                              src/routes/
                              src/middleware/         ← errorHandler + auth
                              src/db/                 ← connection + migrations
                              src/utils/logger.js
```

**Projeto 3 — task-manager-api:**
```
antes                         depois
app.py                        app.py (create_app)
routes/*                      controllers/            ← antes routes/ "gordos"
services/notification_service services/{task,report,user,auth,notification}
models/{task,user,category}   models/ (mantido)
utils/                        repositories/           ← NOVO
                              schemas/                ← Marshmallow
                              middleware/             ← auth + error_handler
                              utils/time.py           ← helper para evitar utcnow() deprecated
```

### Checklist de validação (preenchido nos 3 projetos)

| | P1 | P2 | P3 |
|---|:-:|:-:|:-:|
| **Fase 1** Linguagem detectada | ✅ | ✅ | ✅ |
| **Fase 1** Framework detectado | ✅ | ✅ | ✅ |
| **Fase 1** Domínio descrito | ✅ | ✅ | ✅ |
| **Fase 1** Nº de arquivos condiz | ✅ | ✅ | ✅ |
| **Fase 2** Segue template | ✅ | ✅ | ✅ |
| **Fase 2** Arquivo+linha em cada finding | ✅ | ✅ | ✅ |
| **Fase 2** Ordenado CRITICAL → LOW | ✅ | ✅ | ✅ |
| **Fase 2** ≥5 findings | ✅ (16) | ✅ (13) | ✅ (14) |
| **Fase 2** Deprecated APIs | ✅ | ✅ | ✅ |
| **Fase 2** Pausa com `[y/n]` | ✅ | ✅ | ✅ |
| **Fase 3** Diretórios em MVC | ✅ | ✅ | ✅ |
| **Fase 3** Config extraída (sem hardcoded) | ✅ | ✅ | ✅ |
| **Fase 3** Models abstraem dados | ✅ | ✅ | ✅ |
| **Fase 3** Routes separadas | ✅ | ✅ | ✅ |
| **Fase 3** Controllers concentram fluxo | ✅ | ✅ | ✅ |
| **Fase 3** Error handling centralizado | ✅ | ✅ | ✅ |
| **Fase 3** Entry point claro | ✅ | ✅ | ✅ |
| **Fase 3** App inicia sem erros | ✅ | ✅ | ✅ |
| **Fase 3** Endpoints respondem | ✅ | ✅ | ✅ |


### Logs dos smoke tests

```
# Projeto 1 — code-smells-project (Flask 3.1, porta 5055)
INFO werkzeug 127.0.0.1 - - "GET /health HTTP/1.1" 200 -
INFO werkzeug 127.0.0.1 - - "GET /produtos HTTP/1.1" 200 -
INFO werkzeug 127.0.0.1 - - "GET /usuarios HTTP/1.1" 401 -   ← auth exigida, como esperado
INFO werkzeug 127.0.0.1 - - "GET /pedidos HTTP/1.1" 401 -    ← auth exigida

# Projeto 2 — ecommerce-api-legacy (Express 4, porta 3055)
{"ts":"2026-04-22T00:22:08.759Z","level":"info","msg":"server.started","port":3055}
GET /health   → 200                                            ← logger estruturado funcionando

# Projeto 3 — task-manager-api (Flask 3.0, porta 5067)
INFO werkzeug 127.0.0.1 - - "GET /health HTTP/1.1" 200 -
INFO werkzeug 127.0.0.1 - - "GET /tasks HTTP/1.1" 200 -
INFO werkzeug 127.0.0.1 - - "GET /users HTTP/1.1" 200 -
INFO werkzeug 127.0.0.1 - - "GET /categories HTTP/1.1" 200 -
```

### Observações sobre agnosticidade

A skill executou as 3 fases em uma stack síncrona (Flask), uma assíncrona callback-based (Express/sqlite3) e uma parcialmente organizada (Flask + SQLAlchemy). Em todos os casos detectou stack, produziu ≥13 findings com pelo menos 1 CRITICAL, e entregou refatoração com boot limpo. O playbook precisou de adaptação mínima: no Node, "transação" virou `db.transaction()` do better-sqlite3; em Flask, `with db.session.begin()`. A responsabilidade de cada camada se manteve idêntica.

## D) Como Executar

## ⚙️ Requisitos

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) instalado e autenticado
- Python 3.11+ (para projetos Flask) com `venv`
- Node.js 18+ (para projeto Node/Express)

---

## 🚀 Executando a Skill

Execute o motor de refatoração dentro de cada projeto:

### 🐍 Projeto 1 — Flask Monólito (code-smells-project)

```bash
cd code-smells-project

python -m venv .venv
.venv/bin/pip install -r requirements.txt

claude "/refactor-arch"

# Projeto 2 — ecommerce-api-legacy
cd ecommerce-api-legacy

npm install

claude "/refactor-arch"

# Projeto 3 — task-manager-api
cd task-manager-api

python -m venv .venv
.venv/bin/pip install -r requirements.txt

claude "/refactor-arch"

🔄 Fluxo de execução

A skill executa um pipeline determinístico em 3 fases:

1. Análise do projeto (stack e estrutura)
2. Auditoria de segurança e arquitetura
3. Refatoração automática para MVC

⚠️ O processo pausa após a Fase 2 para aprovação humana (y/n) antes de qualquer alteração no código.

O relatório gerado na Fase 2 pode ser salvo em:

reports/audit-project-N.md

### Validar que a refatoração funcionou

```bash
# Projeto 1
cd code-smells-project && PORT=5055 .venv/bin/python app.py &
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:5055/health       # → 200
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:5055/produtos     # → 200
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:5055/usuarios     # → 401 (auth ativa)

# Projeto 2
cd ../ecommerce-api-legacy && PORT=3055 node src/app.js &
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:3055/health       # → 200

# Projeto 3
cd ../task-manager-api && SECRET_KEY=test .venv/bin/python app.py &
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:5000/health       # → 200
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:5000/tasks        # → 200
```

Critério de sucesso: todos os endpoints originais continuam respondendo com status coerente (`2xx` nos públicos, `401/403` nos que ganharam proteção de auth).

## Estrutura do repositório

```
mba-ia-refactor-projects-skill/
├── README.md                               ← este arquivo
├── consolidated-audit-report.md            ← relatório consolidado final
├── reports/
│   ├── audit-project-1.md
│   ├── audit-project-2.md
│   └── audit-project-3.md
├── code-smells-project/                    ← refatorado + skill
│   ├── .claude/skills/refactor-arch/
│   └── ... (MVC)
├── ecommerce-api-legacy/                   ← refatorado + skill
│   ├── .claude/skills/refactor-arch/
│   └── src/ (MVC)
└── task-manager-api/                       ← refatorado + skill
    ├── .claude/skills/refactor-arch/
    └── ... (MVC)
```
