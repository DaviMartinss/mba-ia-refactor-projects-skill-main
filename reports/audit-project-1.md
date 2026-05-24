# Phase 2 — Architecture Audit Report

Data: 2026-04-21
Projeto: code-smells-project (API de e-commerce em Python/Flask)

## Summary
- Total findings: 16
- CRITICAL: 6   HIGH: 2   MEDIUM: 4   LOW: 4
- Files affected: 4 (app.py, controllers.py, models.py, database.py)

## Findings

### [CRITICAL] SQL Injection via string concatenation
- **Location:** models.py:28 (+ ocorrências em models.py:47-50, 57-61, 68, 92, 109-111, 126-129, 140, 148-151, 155-166, 174, 188-192, 220-225, 280-281, 285-299)
- **Evidence:**
  ```python
  cursor.execute(
      "SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'"
  )
  ```
- **Impact:** Payload como `' OR 1=1 --` autentica qualquer usuário e permite ler/alterar/destruir todo o banco via qualquer endpoint.
- **Recommendation:** Aplicar *Replace Raw SQL with Parameterized Query* (playbook §1) em todas as queries de `models.py`.

### [CRITICAL] Endpoint administrativo executando SQL arbitrário sem auth
- **Location:** app.py:59-78 (+ app.py:47-57 `/admin/reset-db`)
- **Evidence:**
  ```python
  @app.route("/admin/query", methods=["POST"])
  def executar_query():
      query = request.get_json().get("sql", "")
      cursor.execute(query)
  ```
- **Impact:** Qualquer anônimo executa SQL arbitrário e apaga as 4 tabelas do domínio; combinado com `CORS(app)` aberto, um `fetch` de qualquer origem dispara a destruição.
- **Recommendation:** Aplicar *Remove Arbitrary Execution Endpoints* + *Require Auth Middleware* (playbook §4); remover `/admin/query` e exigir autenticação + role em `/admin/*`.

### [CRITICAL] Hardcoded secrets e debug ligado
- **Location:** app.py:7-8, app.py:80-88, controllers.py:285-290
- **Evidence:**
  ```python
  app.config["SECRET_KEY"] = "minha-chave-super-secreta-123"
  app.config["DEBUG"] = True
  app.run(host="0.0.0.0", port=5000, debug=True)
  ```
- **Impact:** Werkzeug debugger exposto em 0.0.0.0 permite RCE via console web; `/health` ainda devolve a SECRET_KEY no body.
- **Recommendation:** Aplicar *Externalize Config* (playbook §2 e §5) — ler `SECRET_KEY`/`DEBUG` de env vars, default seguro, remover dados sensíveis de respostas.

### [CRITICAL] Senhas em texto puro (storage + comparação + seed)
- **Location:** models.py:105-120 (login), models.py:122-131 (criar), database.py:75-83 (seed)
- **Evidence:**
  ```python
  cursor.execute(
      "SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'"
  )
  ```
- **Impact:** Vazamento do banco = credenciais reutilizáveis; acumulado ao SQLi do finding 1 permite autenticar como qualquer usuário.
- **Recommendation:** Aplicar *Hash Passwords with bcrypt/argon2* (playbook §3) — hash+salt na criação; comparação via `checkpw`; migrar seed.

### [CRITICAL] Sensitive data leak no DTO (`senha` devolvida em resposta)
- **Location:** models.py:72-87, models.py:89-103
- **Evidence:**
  ```python
  result.append({
      "id": row["id"], "nome": row["nome"], "email": row["email"],
      "senha": row["senha"], "tipo": row["tipo"], ...
  })
  ```
- **Impact:** `GET /usuarios` e `GET /usuarios/<id>` retornam o campo `senha` de todos os usuários para qualquer chamador (a rota nem exige auth).
- **Recommendation:** Aplicar *Whitelist DTO Fields* (playbook §10) — criar serializer de usuário público sem `senha`.

### [CRITICAL] God files sem separação MVC
- **Location:** controllers.py:1-293, models.py:1-315, app.py:47-78
- **Evidence:**
  ```python
  # models.py também calcula desconto, baixa estoque, monta DTO
  if faturamento > 10000: desconto = faturamento * 0.1
  ```
- **Impact:** Regra de negócio, SQL cru, validação, "notificações" e rotas administrativas misturadas; impossível testar isoladamente.
- **Recommendation:** Aplicar *Split into Models/Controllers/Services/Routes* (playbook §6).

### [HIGH] Global mutable state — conexão SQLite compartilhada entre threads
- **Location:** database.py:4-12
- **Evidence:**
  ```python
  db_connection = None
  def get_db():
      global db_connection
      if db_connection is None:
          db_connection = sqlite3.connect(db_path, check_same_thread=False)
  ```
- **Impact:** Sob concorrência gera `database is locked`, transações cruzadas entre requisições e impede isolamento em testes.
- **Recommendation:** Aplicar *Per-Request Connection / DI* (playbook §8) — conexão via `g`/factory com `teardown_appcontext`.

### [HIGH] Missing transaction em `criar_pedido` (multi-step)
- **Location:** models.py:133-169
- **Evidence:**
  ```python
  cursor.execute("INSERT INTO pedidos ...")
  for item in itens:
      cursor.execute("INSERT INTO itens_pedido ...")
      cursor.execute("UPDATE produtos SET estoque = estoque - ...")
  db.commit()
  ```
- **Impact:** Falha no meio do loop deixa pedido sem itens ou estoque baixado sem pedido correspondente; sem rollback.
- **Recommendation:** Aplicar *Wrap Multi-Step Writes in Transaction* (playbook §9) — `BEGIN/COMMIT/ROLLBACK` explícito no service de pedido.

### [MEDIUM] N+1 queries nas listagens de pedidos
- **Location:** models.py:171-201, models.py:203-233
- **Evidence:**
  ```python
  for row in rows:
      cursor2.execute("SELECT * FROM itens_pedido WHERE pedido_id = " + str(row["id"]))
      for item in cursor2.fetchall():
          cursor3.execute("SELECT nome FROM produtos WHERE id = " + str(item["produto_id"]))
  ```
- **Impact:** O(pedidos × itens) queries; degradação linear à medida que a base cresce.
- **Recommendation:** Aplicar *Collapse N+1 into JOIN / IN (...)* (playbook §11).

### [MEDIUM] Validação duplicada entre `criar_produto` e `atualizar_produto`
- **Location:** controllers.py:24-62, controllers.py:64-96
- **Evidence:**
  ```python
  if "nome" not in dados: return jsonify({"erro": "Nome é obrigatório"}), 400
  if preco < 0: return jsonify({"erro": "Preço não pode ser negativo"}), 400
  categorias_validas = ["informatica","moveis","vestuario","geral","eletronicos","livros"]
  ```
- **Impact:** Ajuste de regra exige editar múltiplos handlers, com risco de divergência (a lista de categorias já diverge entre create/update).
- **Recommendation:** Aplicar *Extract Validation Schema* (playbook §12).

### [MEDIUM] Bare/generic exception catch com information disclosure
- **Location:** controllers.py (todos os handlers, ex.: 10-12, 21-22, 60-62, 95-96, 108-109, 125-126, 133-134, 143-144, 164-165, 185-186, 218-220, 226-227, 234-235, 254-255, 261-262, 291-292), app.py:77-78
- **Evidence:**
  ```python
  except Exception as e:
      return jsonify({"erro": str(e)}), 500
  ```
- **Impact:** Mensagens do driver SQL (incluindo estrutura de queries) vazam ao cliente; mistura erro de validação com bug real.
- **Recommendation:** Aplicar *Centralized Error Handler + Typed Exceptions* (playbook §14).

### [MEDIUM] Fake authentication em `/login`
- **Location:** controllers.py:167-186, models.py:105-120
- **Evidence:**
  ```python
  usuario = models.login_usuario(email, senha)
  if usuario:
      return jsonify({"dados": usuario, "sucesso": True, "mensagem": "Login OK"}), 200
  ```
- **Impact:** Não há token assinado, expiração ou qualquer mecanismo de sessão; endpoints "protegidos" (`/admin/*`, `/usuarios`) nem consultam o login.
- **Recommendation:** Aplicar *Signed JWT + Auth Middleware* (playbook §15) — emitir JWT no login, decorator `@require_auth`/`@require_role`.

### [LOW] `print` como logger
- **Location:** controllers.py:8, 11, 57, 61, 106, 161, 179, 182, 208-210, 219, 248, 250; app.py:56, 83-86
- **Evidence:**
  ```python
  print("Listando " + str(len(produtos)) + " produtos")
  print("ENVIANDO EMAIL: Pedido " + str(resultado["pedido_id"]) + ...)
  ```
- **Impact:** Sem níveis, sem timestamp estruturado; efeitos colaterais de "notificação" misturam observabilidade com lógica simulada.
- **Recommendation:** Aplicar *Structured Logger* (playbook §16) — `logging.getLogger(__name__)` + handler configurado; notificações viram serviço separado.

### [LOW] Magic numbers nas faixas de desconto
- **Location:** models.py:256-262
- **Evidence:**
  ```python
  if faturamento > 10000: desconto = faturamento * 0.1
  elif faturamento > 5000: desconto = faturamento * 0.05
  elif faturamento > 1000: desconto = faturamento * 0.02
  ```
- **Impact:** Regra de negócio embutida no cálculo sem nome; difícil ajustar e testar.
- **Recommendation:** Aplicar *Named Constants / Config Table* (playbook §17).

### [LOW] Deprecated APIs
- **Location:** models.py (uso de `datetime.utcnow()` em múltiplos pontos); controllers.py (uso de `type(x) == list`); models.py:256 (uso de `dict.has_key`-style checks com `in` ok mas parsing manual de datas)
- **Evidence:**
  ```python
  from datetime import datetime
  data_pedido = datetime.utcnow().isoformat()   # deprecated em Python 3.12+
  if type(itens) == list:                        # anti-idiomático
      ...
  ```
- **Impact:** `datetime.utcnow()` está formalmente deprecated a partir de Python 3.12 (emite `DeprecationWarning`); o substituto é `datetime.now(timezone.utc)`. Código quebra silenciosamente em versões futuras e gera warnings em CI.
- **Recommendation:** Aplicar *Replace Deprecated APIs* (playbook §14) — trocar `utcnow()` por `now(timezone.utc)`, `type(x) == list` por `isinstance(x, list)`.

### [LOW] Estilo anti-idiomático (concatenação em vez de f-string, shadowing de `id`)
- **Location:** controllers.py:8, 54, 57, 61, 106, 161, 208-210, 248, 250; models.py (concatenações pervasivas)
- **Evidence:**
  ```python
  "Categoria inválida. Válidas: " + str(categorias_validas)
  def buscar_produto(id):  # shadowing do built-in
  ```
- **Impact:** Legibilidade e manutenibilidade; `id` sombreia built-in.
- **Recommendation:** Aplicar *Idiomatic Python Pass* (playbook §18) — f-strings, renomear parâmetros, configurar `ruff`.
