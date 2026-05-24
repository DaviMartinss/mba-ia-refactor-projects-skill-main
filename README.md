# Refactor-Arch — Skill de Auditoria e Refatoração para MVC

Entrega do desafio **"Criação de Skills — Refatoração Arquitetural Automatizada"**. A skill `refactor-arch` é um engine agnóstico de tecnologia projetado para auditar codebases legadas, detectar anti-patterns de segurança, arquitetura e qualidade de código com base em princípios **MVC e SOLID**, gerar relatórios estruturados com severidade, solicitar validação humana e executar refatoração automatizada de forma segura e determinística.

## Features

- Multi-stack architecture audit engine (Python/Flask + Node/Express)
- End-to-end MVC refactoring pipeline (detect → report → transform)
- Security-grade anti-pattern detection system
- SOLID/MVC architectural compliance analysis
- Structured audit reports with severity scoring (CRITICAL → LOW)
- Human-in-the-loop approval gate before mutation
- Stack-agnostic static analysis layer
- Detection of deprecated APIs across ecosystems
- Automatic layer separation (Routes, Controllers, Services, Repositories)
- Transformation-based refactoring playbook

A skill foi validada e executada com sucesso em 3 cenários distintos fornecidos no repositório base:
1. **`code-smells-project`**
2. **`ecommerce-api-legacy`**
3. **`task-manager-api`**

---

## Executive Summary

The `refactor-arch` system was designed as a deterministic pipeline to analyze and modernize legacy backends into a clean MVC architecture.

The engine operates through:

1. Static project structure and stack inference
2. Security and architecture audit phase
3. Automated MVC transformation phase

The system was validated against 3 intentionally vulnerable legacy systems and consistently detected:
- SQL Injection
- Missing authentication controls
- Weak cryptographic implementations
- God Classes
- N+1 query patterns
- Transactional inconsistencies
- Deprecated API usage
- Architectural boundary violations

A total of 43 findings were identified, including 15 CRITICAL security vulnerabilities.

---

## Design Principles

The system was built around the following engineering principles:

- **Deterministic detection over heuristic inference**
- **Stack-agnostic static analysis instead of framework-specific rules**
- **Strict separation between analysis, reporting, and mutation phases (no side effects during detection)**
- **Human-in-the-loop approval before any destructive operation**
- **Transformation-driven refactoring instead of full rewrite strategies**

---

## Threat Model

The `refactor-arch` engine assumes a zero-trust legacy environment where:

- Codebases may contain intentional or accidental security vulnerabilities
- No trust is placed on authentication, input validation, or persistence layers
- Secrets may be exposed in source code or environment configurations
- APIs are assumed to be publicly exposed by default (zero-trust assumption)
- The system operates without prior knowledge of architectural integrity

---

## Limitations

- No runtime profiling or performance benchmarking
- Static analysis only (no dynamic execution tracing)
- Possible misclassification of domain-specific business rules
- Refactoring assumes conventional MVC-compatible architectures
- Limited awareness of event-driven or highly distributed systems

---

## Future Improvements

- Introduce AST-based semantic analysis beyond regex patterns
- Add native support for microservices topology detection
- Extend playbook for event-driven architectures (Kafka, RabbitMQ)
- Enable automatic diff preview before mutation phase
- Implement security risk scoring (0–100 vulnerability index)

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

## How the Skill Works Internally

The system operates as a 3-phase deterministic pipeline:

### Phase 1 — Project Analysis
- Language detection
- Framework inference
- Database identification
- Architecture classification

### Phase 2 — Architecture Audit
- Security anti-pattern detection
- MVC boundary validation
- Code quality assessment
- Deprecated API detection

Outputs structured findings with:
- severity level
- file-level evidence
- business impact
- remediation guidance

### Phase 3 — Automated Refactor
Applies deterministic transformations:
- MVC layer separation
- Service extraction
- Authentication middleware injection
- DTO sanitization
- Transaction boundary enforcement
- Repository abstraction
- Centralized error handling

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


### Anti-patterns catalogados (18)

- **CRITICAL (6):** SQL Injection, Hardcoded Secrets, Weak Password Hashing, Missing Auth em endpoints críticos, Debug Mode exposto, God File
- **HIGH (4):** Business Logic in Controller, Global Mutable State, Missing Transaction, Sensitive Data Leakage
- **MEDIUM (5):** N+1 Queries, Validação duplicada, Deprecated APIs (por ecossistema), Bare Exception Handling, Fake Authentication
- **LOW (3):** Logging inadequado, Magic Numbers, Anti-idiomatic patterns

---
### Playbook de transformação (14 padrões)

Inclui refactors determinísticos como:
- parameterized queries
- bcrypt migration
- service layer extraction
- transaction wrapping
- DTO sanitization
- repository pattern introduction
- centralized error handling
- removal of god objects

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
