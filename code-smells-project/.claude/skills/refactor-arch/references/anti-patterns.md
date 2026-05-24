# Anti-Patterns Catalog

Catálogo para a Fase 2. Cada anti-pattern tem: severidade, descrição, **sinais de detecção** agnósticos de stack (com exemplos em Python/Node), impacto e a transformação correspondente do playbook.

Use estes sinais como consultas concretas sobre o código-fonte. Se um sinal aparece, registre um finding.

## Índice

**CRITICAL** (segurança e destruição de dados)
1. SQL Injection por concatenação de string
2. Hardcoded Secrets (credenciais, chaves, tokens)
3. Plain-text Passwords / Weak Hash (MD5, SHA1, custom)
4. Missing Auth em endpoints administrativos/destrutivos
5. Debug Mode / Stack Trace em produção
6. God File / God Class sem separação MVC

**HIGH**
7. Business Logic no Controller
8. Global Mutable State / Singleton abusivo
9. Missing Transaction em fluxo multi-step crítico
10. Sensitive Data Leak no DTO de resposta

**MEDIUM**
11. N+1 Queries
12. Validação Duplicada entre handlers
13. Deprecated APIs (catálogo por stack)
14. Bare / Generic Exception Catch
15. Fake / Homemade Authentication

**LOW**
16. `print` / `console.log` como logger
17. Magic numbers e valores hardcoded
18. `let` indiscriminado em JS / `type(x) ==` em Python / outros estilos anti-idiomáticos

---

## CRITICAL

### 1. SQL Injection por concatenação de string
**Severidade:** CRITICAL
**Sinais de detecção:**
- `cursor.execute("... " + var + " ...")` em Python
- `db.run("..." + var + "...")` ou template literal com interpolação em queries no Node
- `.query(\`SELECT ... \${var} ...\`)` em Node
- `"SELECT ... WHERE x = '" + valor + "'"` em qualquer linguagem
- Strings SQL montadas com `f"..."`, `format()`, `.concat()`, `+` recebendo valor vindo de `request`/`req.body`/`req.params`/`req.query`
**Impacto:** bypass de autenticação, exfiltração ou destruição total do banco.
**Transformação:** Playbook §1 — trocar por queries parametrizadas (`?`/`$1`/`:name`).

### 2. Hardcoded Secrets
**Severidade:** CRITICAL
**Sinais de detecção:**
- `SECRET_KEY = "..."`, `SECRET = "..."`, `API_KEY = "..."` com string literal
- Prefixos reconhecíveis: `pk_live_`, `sk_live_`, `AKIA`, `ghp_`, `xoxb-`
- `password = "..."`, `dbPass: "..."`, `email_password = "..."` em arquivo versionado
- Strings de conexão com senha embutida (`postgres://user:password@...`)
**Impacto:** qualquer commit público vaza o segredo; rotação exige patch de código.
**Transformação:** Playbook §2 — mover para variáveis de ambiente + módulo de config.

### 3. Plain-text Passwords / Weak Hash
**Severidade:** CRITICAL
**Sinais de detecção:**
- Seed/insert de usuário com senha em texto claro.
- Login com `WHERE senha = '<input>'` (comparação direta).
- Uso de `hashlib.md5`, `hashlib.sha1`, `crypto.createHash('md5')` para senha.
- Funções caseiras com nome suspeito (`badCrypto`, `myHash`, `encrypt_pwd`) usando `base64`, XOR, substring, etc.
- Ausência de salt (mesmo digest para a mesma senha sempre).
**Impacto:** vazamento do banco = credenciais reutilizáveis; rainbow tables aplicáveis.
**Transformação:** Playbook §3 — adotar bcrypt/argon2/scrypt com salt por usuário.

### 4. Missing Auth em endpoints administrativos/destrutivos
**Severidade:** CRITICAL
**Sinais de detecção:**
- Rotas em `/admin/*`, `/internal/*`, `DELETE /*`, `/reset*`, `/purge*` sem middleware/decorator de auth.
- Endpoint que executa SQL/shell/comando arbitrário vindo do body (`request.sql`, `req.body.cmd`).
- Endpoint que apaga múltiplas tabelas/coleções.
- CORS `*` + rotas destrutivas.
**Impacto:** destruição total de dados ou escalonamento de privilégio disparável por anônimo.
**Transformação:** Playbook §4 — middleware de autenticação + role check; remover endpoints de execução arbitrária.

### 5. Debug Mode em produção
**Severidade:** CRITICAL
**Sinais de detecção:**
- `DEBUG = True`, `app.run(debug=True)`, `app.config["DEBUG"] = True` no código-fonte.
- `NODE_ENV` não checado ou hardcoded como `development`.
- Middlewares de debugger (Werkzeug debugger, `errorhandler` verboso) ativos por padrão.
- Stack traces completos retornados no body das respostas 500.
- Endpoints de `/health` ou `/status` que retornam `SECRET_KEY`, config completa, variáveis de ambiente.
**Impacto:** RCE via Werkzeug debugger; information disclosure.
**Transformação:** Playbook §5 — flag por env var, default `false`, nunca logar/retornar config sensível.

### 6. God File / God Class
**Severidade:** CRITICAL
**Sinais de detecção:**
- Arquivo único com 200+ linhas misturando acesso a dados, regra de negócio, roteamento, validação, formatação.
- Classe com nome genérico (`AppManager`, `Main`, `Service`, `Handler`) fazendo init de DB + registro de rotas + orquestração.
- Funções que fazem I/O de banco, validação e formatação de DTO juntas.
**Impacto:** impossível testar em isolamento, qualquer mudança cascateia.
**Transformação:** Playbook §6 — separar em Models / Views-Routes / Controllers / Services.

## HIGH

### 7. Business Logic no Controller
**Severidade:** HIGH
**Sinais de detecção:**
- Handler HTTP com loops de agregação (soma, contagem, filtro condicional).
- Cálculo de status derivado dentro do handler (`if due_date < now: overdue = True`).
- Cálculo de faixa/desconto/taxa dentro do handler.
- Cascade delete manual em loop no handler.
**Impacto:** regra não reutilizável, não testável sem subir o framework web.
**Transformação:** Playbook §7 — mover lógica para Service; Controller só faz parse/chamar/responder.

### 8. Global Mutable State / Singleton abusivo
**Severidade:** HIGH
**Sinais de detecção:**
- Variável de módulo como objeto mutável (`globalCache = {}`, `db_connection = None` com setter global).
- `check_same_thread=False` em SQLite compartilhado entre threads.
- Contadores globais (`totalRevenue = 0`) mutados por handlers.
**Impacto:** testes poluídos, race conditions, memory leak.
**Transformação:** Playbook §8 — Dependency Injection; conexão por request/context.

### 9. Missing Transaction em fluxo multi-step
**Severidade:** HIGH
**Sinais de detecção:**
- Sequência de `INSERT`/`UPDATE` em tabelas relacionadas (ex.: `orders` + `order_items` + `stock`) sem `BEGIN/COMMIT/ROLLBACK`.
- Callbacks aninhados em Node com múltiplos `db.run(...)` sem `db.serialize` ou `BEGIN`.
- Chamadas a gateway externo seguidas de writes locais sem rollback em caso de falha.
**Impacto:** estado inconsistente, cobrança sem matrícula, estoque zerado sem pedido.
**Transformação:** Playbook §9 — transação explícita ou unit-of-work.

### 10. Sensitive Data Leak no DTO
**Severidade:** HIGH
**Sinais de detecção:**
- `to_dict()` / `toJSON()` / serializer incluindo `password`, `senha`, `token`, `secret`, `ssn`, `cc_number`.
- `SELECT * FROM users` devolvido cru no response.
- Log (`print`, `console.log`) de body contendo dados sensíveis.
**Impacto:** exfiltração passiva de credenciais por endpoint autenticado.
**Transformação:** Playbook §10 — DTO explícito, whitelist de campos públicos.

## MEDIUM

### 11. N+1 Queries
**Severidade:** MEDIUM
**Sinais de detecção:**
- Loop iterando sobre resultado de query, com nova query dentro do loop.
- `for pedido in pedidos: cursor.execute("SELECT ... WHERE pedido_id = ...")`
- `results.forEach(r => db.get("SELECT ... WHERE id = ?", [r.fk]))`
- Relação ORM resolvida por `.get(fk)` em loop em vez de `joinedload`/`include`.
**Impacto:** degradação linear; O(n·m) em relacionamentos aninhados.
**Transformação:** Playbook §11 — `JOIN`, `WHERE id IN (...)`, `joinedload`, `.populate()`.

### 12. Validação Duplicada entre handlers
**Severidade:** MEDIUM
**Sinais de detecção:**
- Mesmo bloco de `if not x: return 400` em dois ou mais handlers.
- Listas de valores válidos (`['pending','in_progress','done']`) embutidas inline em múltiplos lugares.
- Regex de email duplicada entre `create` e `update`.
**Impacto:** ajuste de regra exige editar N lugares, com risco de divergência.
**Transformação:** Playbook §12 — extrair para função de validação / schema (Pydantic, zod, Marshmallow).

### 13. Deprecated APIs

**Severidade:** MEDIUM

APIs obsoletas por ecossistema. A Fase 1 indica qual sub-seção aplicar.

#### Python / Flask
- `@app.before_first_request` — removido no Flask 2.3. Usar `with app.app_context()` + inicialização explícita.
- `flask.json` direto — preferir `flask.current_app.json` ou `jsonify`.
- `werkzeug.security.safe_str_cmp` — removido. Usar `hmac.compare_digest`.
- `flask_script` — deprecado; usar `flask` CLI.

#### Python geral
- `distutils` — removido no Python 3.12. Usar `setuptools` / `packaging`.
- `asyncio.get_event_loop()` fora de coroutine — deprecado. Usar `asyncio.new_event_loop()` ou `asyncio.run()`.
- `collections.Mapping` / `Iterable` — movidos para `collections.abc`.
- `hashlib.md5`/`sha1` para senha — não é API deprecated, mas criptograficamente quebrado (ver item 3).

#### Node.js / Express
- `body-parser` como dependência separada — integrado ao Express 4.16+ (`express.json()`, `express.urlencoded()`).
- `new Buffer(...)` — deprecado em favor de `Buffer.from(...)` / `Buffer.alloc(...)`.
- `require('crypto').createCipher(...)` — deprecado; usar `createCipheriv`.
- `url.parse` — deprecado; usar `new URL(...)`.
- `fs.exists` — deprecado; usar `fs.access` ou `fs.stat`.
- `process.on('unhandledRejection')` sem handler — Node 15+ derruba o processo.

#### SQL / SQLAlchemy
- `Query.get(pk)` legacy API — SQLAlchemy 2.0 recomenda `session.get(Model, pk)`.
- `db.engine.execute(...)` — removido no SQLAlchemy 2.0; usar `session.execute(text(...))`.

#### JavaScript geral
- `var` em escopo de bloco — usar `let`/`const`.
- `substr()` — deprecado; usar `substring()` ou `slice()`.
- `Date.parse` sem formato ISO — comportamento imprevisível; usar bibliotecas dedicadas.

**Transformação:** Playbook §13 — substituir pela API moderna equivalente; atualizar import/versão se necessário.

### 14. Bare / Generic Exception Catch
**Severidade:** MEDIUM
**Sinais de detecção:**
- `except:` sem tipo em Python.
- `except Exception as e: return jsonify({"erro": str(e)})` em todo handler.
- `catch (e) { res.status(500).send(e.message) }` devolvendo mensagem bruta.
- `try/except` envolvendo blocos enormes sem tratamento específico.
**Impacto:** mascara `KeyboardInterrupt`/`SystemExit`; vaza detalhes internos; mistura validação com bug real.
**Transformação:** Playbook §14 — error handler central + exceções específicas tipadas.

### 15. Fake / Homemade Authentication
**Severidade:** MEDIUM
**Sinais de detecção:**
- "Token" formado por concatenação simples (`"fake-jwt-" + user_id`, `btoa(user_id)`).
- Login que devolve flag `isAdmin` no body sem assinatura.
- `request.headers['x-user']` lido diretamente sem verificação.
- Ausência de `exp`, `iat`, assinatura em qualquer forma de token.
**Impacto:** escalonamento de privilégio trivial.
**Transformação:** Playbook §15 — JWT assinado com `HS256`/`RS256`, expiração, middleware de verificação.

## LOW

### 16. `print` / `console.log` como logger
**Severidade:** LOW
**Sinais de detecção:**
- Múltiplos `print(...)` / `console.log(...)` em controllers/services sem uso de logger estruturado.
- Ausência de `import logging` em Python ou `winston`/`pino`/`bunyan` em Node.
- Logs em stdout com dados sensíveis (cartão, senha, token, chave).
**Impacto:** observabilidade fraca; impossível controlar níveis/rotação; risco de compliance se logar PII.
**Transformação:** Playbook §16 — adotar logger estruturado; redação de campos sensíveis.

### 17. Magic numbers e valores hardcoded
**Severidade:** LOW
**Sinais de detecção:**
- Números soltos em cálculos (`if faturamento > 10000: desconto = faturamento * 0.1`).
- Limites numéricos inline (`if len(password) < 4`, `if priority > 5`).
- Listas de valores válidos inline em múltiplos lugares.
**Impacto:** difícil ajustar regras; legibilidade ruim.
**Transformação:** Playbook §17 — constantes nomeadas em módulo de config.

### 18. Estilo anti-idiomático
**Severidade:** LOW
**Sinais de detecção por linguagem:**
- Python: `type(x) == list` em vez de `isinstance(x, list)`; `except:` nu (já coberto no item 14); strings com concatenação em vez de f-string.
- JavaScript: `let` em variáveis nunca reatribuídas (deveria ser `const`); callbacks aninhados onde `async/await` seria natural; `var` em código moderno.
- Imports não utilizados em qualquer linguagem.
- Nomes de parâmetros abreviados (`usr`, `pwd`, `eml`) em APIs públicas.
**Impacto:** legibilidade e manutenibilidade.
**Transformação:** Playbook §18 — ajustar ao idioma da linguagem; configurar linter (ruff/eslint).
