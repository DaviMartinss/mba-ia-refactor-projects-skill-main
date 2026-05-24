# Refactor Playbook — Transformações Antes/Depois

Padrões concretos de transformação. Cada entrada resolve um ou mais anti-patterns do catálogo. Os exemplos estão em Python/Flask e Node/Express — adaptar ao idioma real da stack detectada na Fase 1.

---

## 1. Replace Raw SQL with Parameterized Query

**Resolve:** SQL Injection (CRITICAL).

### Antes (Python, sqlite3 direto)
```python
def buscar_produto(nome):
    query = "SELECT * FROM produtos WHERE nome = '" + nome + "'"
    return db.execute(query).fetchall()
```

### Depois
```python
def buscar_produto(nome):
    return db.execute(
        "SELECT * FROM produtos WHERE nome = ?",
        (nome,)
    ).fetchall()
```

### Antes (Node/sqlite3)
```js
db.get("SELECT * FROM users WHERE email = '" + email + "'", cb);
```

### Depois
```js
db.get("SELECT * FROM users WHERE email = ?", [email], cb);
```

Regra: nenhum valor de input deve aparecer concatenado em string SQL. Se o ORM for SQLAlchemy/Sequelize/Prisma, usar a API de query builder; nunca `text()` com f-string/template literal.

---

## 2. Extract Config to Environment

**Resolve:** Hardcoded Secrets (CRITICAL).

### Antes
```python
# app.py
SECRET_KEY = "sua-chave-super-secreta-aqui-12345"
DB_PASSWORD = "admin"
```

### Depois
```python
# config.py
import os

class Config:
    SECRET_KEY = os.environ["SECRET_KEY"]
    DB_PASSWORD = os.environ["DB_PASSWORD"]
    DEBUG = os.environ.get("DEBUG", "false").lower() == "true"

# app.py
from config import Config
app.config.from_object(Config)
```

```bash
# .env.example (commitado)
SECRET_KEY=change-me
DB_PASSWORD=change-me
DEBUG=false
```

Em Node, equivalente com `dotenv` + `process.env.*`. Em Spring, `@Value("${...}")` + `application.yml`. A regra é: segredo não entra no git, fallback de desenvolvimento é explícito e inseguro-por-design.

---

## 3. Replace Weak Hash with bcrypt/argon2

**Resolve:** Plain-text ou MD5/SHA1 password (CRITICAL).

### Antes (Python)
```python
import hashlib

def set_password(self, pwd):
    self.password = hashlib.md5(pwd.encode()).hexdigest()

def check_password(self, pwd):
    return self.password == hashlib.md5(pwd.encode()).hexdigest()
```

### Depois
```python
import bcrypt

def set_password(self, pwd):
    self.password_hash = bcrypt.hashpw(pwd.encode(), bcrypt.gensalt()).decode()

def check_password(self, pwd):
    return bcrypt.checkpw(pwd.encode(), self.password_hash.encode())
```

### Antes (Node)
```js
function badCrypto(pwd) {
    let hash = "";
    for (let i = 0; i < 10000; i++) {
        hash += Buffer.from(pwd).toString('base64').substring(0, 2);
    }
    return hash.substring(0, 10);
}
```

### Depois
```js
import bcrypt from "bcrypt";

async function hashPassword(pwd) {
    return bcrypt.hash(pwd, 12);
}

async function verifyPassword(pwd, hash) {
    return bcrypt.compare(pwd, hash);
}
```

Renomear coluna para `password_hash` torna explícito que nunca será o plaintext. Migração de hashes legados: verificar no login, se senha bate contra MD5, re-hashear com bcrypt e gravar.

---

## 4. Hide Sensitive Fields in DTO

**Resolve:** Sensitive Data Leak in DTO (HIGH).

### Antes
```python
def to_dict(self):
    return {
        "id": self.id,
        "email": self.email,
        "password": self.password_hash,  # vaza
        "role": self.role,
    }
```

### Depois
```python
# models/user.py
def to_dict(self):
    return {
        "id": self.id,
        "email": self.email,
        "role": self.role,
    }

def to_dict_internal(self):
    """Uso interno (auth, logs). Nunca serializar via HTTP."""
    return {**self.to_dict(), "password_hash": self.password_hash}
```

O DTO público é o default; qualquer coisa sensível fica em método separado com nome que grita "não é pra sair daqui". Se houver biblioteca de serialização (Marshmallow, Pydantic, class-transformer), usar `exclude`/`@Exclude()`.

---

## 5. Add Authentication Middleware

**Resolve:** Missing Auth, Fake Authentication (CRITICAL/HIGH).

### Antes (token fake)
```python
# login handler
return jsonify({"token": "fake-jwt-token-" + str(user.id)}), 200

# outras rotas: sem verificação nenhuma
@app.route("/users/<id>", methods=["PUT"])
def update_user(id): ...
```

### Depois
```python
# services/auth_service.py
import jwt, datetime

def issue_token(user):
    payload = {
        "sub": user.id,
        "role": user.role,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=2),
    }
    return jwt.encode(payload, Config.SECRET_KEY, algorithm="HS256")

def verify_token(token):
    return jwt.decode(token, Config.SECRET_KEY, algorithms=["HS256"])

# middleware/auth.py
from functools import wraps
from flask import request, jsonify, g

def require_auth(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        if not header.startswith("Bearer "):
            return jsonify({"error": "missing token"}), 401
        try:
            payload = verify_token(header[7:])
            g.user_id = payload["sub"]
            g.role = payload["role"]
        except jwt.PyJWTError:
            return jsonify({"error": "invalid token"}), 401
        return f(*args, **kwargs)
    return wrapper

def require_role(role):
    def deco(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if g.role != role:
                return jsonify({"error": "forbidden"}), 403
            return f(*args, **kwargs)
        return wrapper
    return deco

# controllers/user_controller.py
@bp.route("/users/<id>", methods=["PUT"])
@require_auth
def update_user(id):
    # role só muda se admin
    ...

@bp.route("/admin/reset-db", methods=["POST"])
@require_auth
@require_role("admin")
def reset_db(): ...
```

Em Express, equivalente: middleware `authMiddleware` aplicado via `router.use(authMiddleware)` e `requireRole("admin")` nos endpoints destrutivos.

---

## 6. Move Business Logic to Service

**Resolve:** Business Logic in Controller (HIGH).

### Antes
```python
@task_bp.route("/tasks", methods=["GET"])
def get_tasks():
    tasks = Task.query.all()
    result = []
    for t in tasks:
        data = {"id": t.id, "title": t.title, "status": t.status}
        if t.due_date and t.due_date < datetime.utcnow():
            if t.status not in ("done", "cancelled"):
                data["overdue"] = True
        user = User.query.get(t.user_id) if t.user_id else None
        data["user"] = user.name if user else None
        result.append(data)
    return jsonify(result)
```

### Depois
```python
# services/task_service.py
def list_tasks_with_status():
    tasks = (Task.query
             .options(joinedload(Task.user))
             .all())
    return [_present(t) for t in tasks]

def _present(task):
    return {
        "id": task.id,
        "title": task.title,
        "status": task.status,
        "user": task.user.name if task.user else None,
        "overdue": task.is_overdue(),
    }

# models/task.py
class Task(db.Model):
    def is_overdue(self):
        if not self.due_date or self.status in ("done", "cancelled"):
            return False
        return self.due_date < datetime.utcnow()

# controllers/task_controller.py
@task_bp.route("/tasks", methods=["GET"])
def get_tasks():
    return jsonify(task_service.list_tasks_with_status())
```

Controller reduz a uma linha. `is_overdue` virou método do model (invariante puro). N+1 some com `joinedload`.

---

## 7. Eliminate N+1 with Eager Load or Join

**Resolve:** N+1 Queries (MEDIUM).

### Antes (SQLAlchemy)
```python
tasks = Task.query.all()
for t in tasks:
    user = User.query.get(t.user_id)
    category = Category.query.get(t.category_id)
```

### Depois
```python
from sqlalchemy.orm import joinedload

tasks = (Task.query
         .options(joinedload(Task.user), joinedload(Task.category))
         .all())
# acesso a t.user / t.category é zero-query
```

### Antes (Node/callback hell para relatório)
```js
courses.forEach(c => {
    db.all("SELECT * FROM enrollments WHERE course_id = ?", [c.id], (err, enrs) => {
        enrs.forEach(e => {
            db.get("SELECT * FROM users WHERE id = ?", [e.user_id], ...);
            db.get("SELECT * FROM payments WHERE enrollment_id = ?", [e.id], ...);
        });
    });
});
```

### Depois
```js
db.all(`
    SELECT c.id AS course_id, c.name, u.email,
           p.amount, p.status
    FROM courses c
    LEFT JOIN enrollments e ON e.course_id = c.id
    LEFT JOIN users u ON u.id = e.user_id
    LEFT JOIN payments p ON p.enrollment_id = e.id
`, [], (err, rows) => {
    // agregar em memória, uma passagem
});
```

Uma única query com JOIN substitui N+M+K queries e remove o contador manual de callbacks.

---

## 8. Wrap Multi-Write Operations in Transaction

**Resolve:** Missing Transaction (HIGH).

### Antes (Node/sqlite3 callback)
```js
db.run("INSERT INTO enrollments ...", [...], function() {
    db.run("INSERT INTO payments ...", [...], function() {
        db.run("INSERT INTO audit_logs ...", [...], () => {
            res.json({ ok: true });
        });
    });
});
```

Qualquer falha no meio deixa o banco inconsistente.

### Depois (better-sqlite3, transação síncrona)
```js
const checkout = db.transaction((userId, courseId, amount) => {
    const enrollmentId = db.prepare(
        "INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)"
    ).run(userId, courseId).lastInsertRowid;

    db.prepare(
        "INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, 'paid')"
    ).run(enrollmentId, amount);

    db.prepare(
        "INSERT INTO audit_logs (user_id, action) VALUES (?, 'checkout')"
    ).run(userId);

    return enrollmentId;
});

// controller
try {
    const id = checkout(userId, courseId, amount);
    res.json({ enrollmentId: id });
} catch (e) {
    next(e); // middleware de erro responde
}
```

### Equivalente SQLAlchemy
```python
with db.session.begin():
    enrollment = Enrollment(user_id=uid, course_id=cid)
    db.session.add(enrollment)
    db.session.flush()
    db.session.add(Payment(enrollment_id=enrollment.id, amount=a, status="paid"))
    db.session.add(AuditLog(user_id=uid, action="checkout"))
```

Regra: qualquer fluxo com ≥2 INSERTs/UPDATEs que representem uma unidade de negócio → transação.

---

## 9. Centralize Error Handling

**Resolve:** Bare Exception Catch (MEDIUM), respostas de erro inconsistentes (LOW).

### Antes
```python
try:
    ...
except:
    return jsonify({"error": "Erro interno"}), 500
```

### Depois
```python
# middleware/error_handler.py
import logging
from werkzeug.exceptions import HTTPException

log = logging.getLogger(__name__)

def register(app):
    @app.errorhandler(HTTPException)
    def handle_http(e):
        return jsonify({"error": {"code": e.name, "message": e.description}}), e.code

    @app.errorhandler(ValueError)
    def handle_validation(e):
        return jsonify({"error": {"code": "validation_error", "message": str(e)}}), 400

    @app.errorhandler(Exception)
    def handle_unexpected(e):
        log.exception("unhandled error")
        return jsonify({"error": {"code": "internal_error", "message": "unexpected"}}), 500
```

```python
# app.py
from middleware.error_handler import register as register_errors
register_errors(app)
```

Handlers individuais deixam de ter `try/except`. Quando precisam falhar com mensagem específica, usam `abort(400, "título obrigatório")` ou levantam `ValueError`.

Express equivalente: `app.use((err, req, res, next) => { ... })` como último middleware.

---

## 10. Break Up God File / God Class

**Resolve:** God File (CRITICAL/HIGH).

Estratégia incremental:

1. Identificar os "domínios" dentro do arquivo inchado (usuário, produto, pedido, pagamento…).
2. Para cada domínio, criar `models/<domain>.py`, `controllers/<domain>_controller.py`, `services/<domain>_service.py`.
3. Mover a entidade ORM para `models/`, os handlers HTTP para `controllers/` (Blueprint por domínio), e a regra para `services/`.
4. O arquivo original vira o entry point com `register_blueprint` apenas.

### Exemplo: `AppManager.js` de 400 linhas vira

```
src/
├── app.js                       # 20 linhas: express() + middlewares + routers
├── controllers/
│   ├── courseController.js
│   ├── checkoutController.js
│   └── adminController.js
├── services/
│   ├── checkoutService.js
│   └── auditService.js
├── repositories/
│   ├── courseRepo.js
│   └── paymentRepo.js
└── db/
    ├── connection.js
    └── migrations.js
```

Cada arquivo novo resolve uma responsabilidade. Callback hell vira `async/await` com try/catch delegando ao middleware de erro.

---

## 11. Replace Global Mutable State with Bounded Cache

**Resolve:** Global Mutable State (HIGH).

### Antes
```js
// utils.js
export const globalCache = {};
export let totalRevenue = 0;

export function logAndCache(key, value) {
    globalCache[key] = value;       // nunca expira
    totalRevenue += value.amount;   // contaminação entre requests
}
```

### Depois
```js
// services/cache.js — LRU com TTL e limite
import { LRUCache } from "lru-cache";

export const cache = new LRUCache({
    max: 500,
    ttl: 1000 * 60 * 5, // 5 min
});

// services/revenueService.js — sem estado, consulta fonte de verdade
export async function totalRevenue(db) {
    const row = await db.get("SELECT SUM(amount) AS total FROM payments WHERE status = 'paid'");
    return row.total ?? 0;
}
```

Se precisa mesmo de agregação incremental, fazer em tabela (`revenue_totals`) ou Redis — nunca em variável de módulo.

---

## 12. Extract Validation

**Resolve:** Validação duplicada (MEDIUM).

### Antes
```python
# create_task e update_task repetem:
if status not in ["pending", "in_progress", "done", "cancelled"]:
    return jsonify({"error": "Status inválido"}), 400
```

### Depois
```python
# models/task.py
VALID_STATUSES = ("pending", "in_progress", "done", "cancelled")

# utils/validators.py
def validate_task_payload(data, partial=False):
    errors = {}
    if not partial or "status" in data:
        if data.get("status") not in VALID_STATUSES:
            errors["status"] = f"must be one of {VALID_STATUSES}"
    if not partial or "title" in data:
        title = data.get("title", "")
        if not (1 <= len(title) <= 200):
            errors["title"] = "length must be 1..200"
    return errors
```

Handlers chamam `validate_task_payload(request.json)` e, se houver erros, `abort(400, errors)`. Uma única fonte de verdade para as regras.

Em projetos maiores, preferir biblioteca de schemas (Pydantic, Marshmallow, zod, Joi).

---

## 13. Replace Logger & Sensitive Logging

**Resolve:** print/console.log como logger, log de PII (LOW/CRITICAL dependendo do conteúdo).

### Antes
```js
console.log(`Processando cartão ${cc} na chave ${config.paymentGatewayKey}`);
```

### Depois
```js
// config/logger.js
import pino from "pino";
export const logger = pino({
    level: process.env.LOG_LEVEL ?? "info",
    redact: ["req.headers.authorization", "*.cardNumber", "*.cvv"],
});

// checkout
logger.info({ userId, courseId, amountCents }, "checkout.started");
// nunca log do PAN ou da chave do gateway
```

Python: `logging.getLogger(__name__)` com handler estruturado, níveis adequados (DEBUG em dev, INFO em prod), e exclusão de campos sensíveis antes do log.

---

## 14. Replace Deprecated APIs

**Resolve:** APIs deprecated da seção correspondente em `anti-patterns.md`.

Tabela de substituições comuns:

| Deprecated | Substituto |
|---|---|
| `datetime.utcnow()` | `datetime.now(timezone.utc)` |
| `Model.query.get(id)` (SQLAlchemy ≥2.0) | `db.session.get(Model, id)` |
| `url_for(..., _external=True)` sem `url_defaults` | usar `PREFERRED_URL_SCHEME` + config |
| `request.is_xhr` (Flask) | checar `X-Requested-With` manualmente |
| `new Buffer(x)` (Node) | `Buffer.from(x)` |
| `require('request')` | `fetch` nativo / `axios` / `undici` |
| `crypto.createCipher` | `crypto.createCipheriv` |
| `fs.exists` | `fs.promises.access` |
| `type(x) == list` | `isinstance(x, list)` |
| `var` (JS) | `const` (default), `let` se reatribui |

Aplicar em varredura global antes de encerrar Fase 3.

---

## Ordem de aplicação

Durante a Fase 3, aplicar as transformações nesta ordem:

1. **2, 3, 5** — tirar segredos do código, arrumar senhas, plugar auth. Trava o sangramento.
2. **1** — SQL injection.
3. **10** — quebrar god files (abre espaço para os próximos passos).
4. **6, 7, 8** — mover regra para services, eliminar N+1, transações.
5. **4, 11** — DTOs seguros, estado global fora.
6. **9, 12, 13** — erro central, validação extraída, logger.
7. **14** — varredura final de APIs deprecated.

Commitar por transformação quando possível — facilita revisão e rollback granular.
