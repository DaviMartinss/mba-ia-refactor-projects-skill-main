================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python 3
Framework:     Flask 3.0.0 (+ Flask-SQLAlchemy 3.1.1, Flask-CORS 4.0.0)
Dependencies:  marshmallow, requests, python-dotenv
Domain:        Task Manager API (tarefas, usuários, categorias, relatórios)
Architecture:  Parcialmente separada — pastas models/routes/services/utils existem,
               mas lógica de negócio está dentro das rotas (blueprints como controllers "gordos"),
               sem camada de serviço/repositório efetiva e sem configuração externa.
Source files:  10 .py files (~900 LoC)
DB tables:     tasks, users, categories
================================

================================
PHASE 2: ARCHITECTURE AUDIT REPORT
================================

## Summary
- Total findings: 14
- CRITICAL: 5   HIGH: 4   MEDIUM: 2   LOW: 3
- Files affected: 7

## Findings

### [CRITICAL] Hardcoded Secrets
- **Location:** app.py:11-13; services/notification_service.py:7-10
- **Evidence:**
  ```python
  app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tasks.db'
  app.config['SECRET_KEY'] = 'super-secret-key-123'
  ...
  self.email_user = 'taskmanager@gmail.com'
  self.email_password = 'senha123'
  ```
- **Impact:** `SECRET_KEY` e credenciais SMTP versionadas; qualquer acesso ao repo permite forjar sessões e usar a conta de e-mail.
- **Recommendation:** Aplicar *Externalize Secrets to Environment* (playbook §2).

### [CRITICAL] Weak Password Hash (MD5 sem salt)
- **Location:** models/user.py:27-32
- **Evidence:**
  ```python
  def set_password(self, pwd):
      self.password = hashlib.md5(pwd.encode()).hexdigest()
  def check_password(self, pwd):
      return self.password == hashlib.md5(pwd.encode()).hexdigest()
  ```
- **Impact:** MD5 é criptograficamente quebrado e sem salt — rainbow tables derrubam o banco em minutos.
- **Recommendation:** Aplicar *Strong Password Hashing* (playbook §3) com bcrypt/argon2.

### [CRITICAL] Missing Auth em endpoints destrutivos e administrativos
- **Location:** routes/user_routes.py:42-90, 92-132, 134-151; routes/task_routes.py:85-154, 156-223, 225-238; routes/report_routes.py:167-223
- **Evidence:**
  ```python
  @user_bp.route('/users', methods=['POST'])
  def create_user():
      ...
      role = data.get('role', 'user')   # cliente pode se auto-criar como admin
  ```
- **Impact:** Qualquer anônimo pode criar admins, deletar usuários/tarefas/categorias e alterar roles — todas as rotas mutáveis estão abertas.
- **Recommendation:** Aplicar *Auth Middleware + Role Check* (playbook §4); criar decorator que injeta `current_user`.

### [CRITICAL] Debug Mode em produção
- **Location:** app.py:34
- **Evidence:**
  ```python
  app.run(debug=True, host='0.0.0.0', port=5000)
  ```
- **Impact:** Werkzeug debugger exposto em `0.0.0.0` permite RCE remoto via console interativo.
- **Recommendation:** Aplicar *Env-driven Debug Flag* (playbook §5); default `False`.

### [CRITICAL] Sensitive Data Leak — senha no DTO
- **Location:** models/user.py:16-25 (propagado por routes/user_routes.py:86, 129, 209)
- **Evidence:**
  ```python
  def to_dict(self):
      return {
          'id': self.id, 'name': self.name, 'email': self.email,
          'password': self.password, ...
      }
  ```
- **Impact:** `POST /users`, `PUT /users/<id>` e `POST /login` retornam o hash de senha no body — exfiltração direta via qualquer cadastro.
- **Recommendation:** Aplicar *Explicit DTO / Field Whitelist* (playbook §10).

### [HIGH] Business Logic no Controller
- **Location:** routes/task_routes.py:12-63, 273-299; routes/report_routes.py:12-101, 103-155; routes/user_routes.py:153-183
- **Evidence:**
  ```python
  for t in all_tasks:
      if t.due_date:
          if t.due_date < datetime.utcnow():
              if t.status != 'done' and t.status != 'cancelled':
                  overdue_count = overdue_count + 1
  ```
- **Impact:** Regras de "overdue", estatística, produtividade e agregação por usuário estão coladas no handler HTTP — não testáveis, duplicadas em múltiplas rotas.
- **Recommendation:** Aplicar *Extract Service Layer* (playbook §7). Criar `services/task_service.py`, `services/report_service.py`.

### [HIGH] Fake Authentication (token não assinado)
- **Location:** routes/user_routes.py:185-211
- **Evidence:**
  ```python
  return jsonify({
      'message': 'Login realizado com sucesso',
      'user': user.to_dict(),
      'token': 'fake-jwt-token-' + str(user.id)
  }), 200
  ```
- **Impact:** Token previsível por `user_id` — qualquer cliente forja identidade trivialmente.
- **Recommendation:** Aplicar *Real JWT with HS256 + exp* (playbook §15).

### [HIGH] Missing Transaction em cascade delete manual
- **Location:** routes/user_routes.py:134-151
- **Evidence:**
  ```python
  tasks = Task.query.filter_by(user_id=user_id).all()
  for t in tasks:
      db.session.delete(t)
  try:
      db.session.delete(user)
      db.session.commit()
  ```
- **Impact:** Se o `commit` falhar, a sessão é abortada mas tasks já marcadas podem deixar estado inconsistente; também é N+1. Deveria ser `ON DELETE CASCADE` ou `bulk delete` em transação.
- **Recommendation:** Aplicar *Explicit Transaction / Cascade at Model* (playbook §9).

### [HIGH] Validação duplicada + Magic values espalhados
- **Location:** routes/task_routes.py:96-114, 166-184; routes/user_routes.py:54-72, 102-125; utils/helpers.py:57-108
- **Evidence:**
  ```python
  if status not in ['pending', 'in_progress', 'done', 'cancelled']: ...
  if priority < 1 or priority > 5: ...
  if len(title) < 3: ... if len(title) > 200: ...
  ```
- **Impact:** Mesma lista de status/roles/regex de email replicada em 4+ lugares; `utils.helpers.process_task_data` duplica o mesmo parsing não usado. Mudar uma regra exige caçar todos os locais.
- **Recommendation:** Aplicar *Schema-based Validation* com Marshmallow (já em `requirements.txt`) — playbook §12.

### [MEDIUM] N+1 Queries
- **Location:** routes/task_routes.py:41-57; routes/report_routes.py:53-68, 157-165
- **Evidence:**
  ```python
  for t in tasks:
      if t.user_id:
          user = User.query.get(t.user_id)
      if t.category_id:
          cat = Category.query.get(t.category_id)
  ```
- **Impact:** `GET /tasks` dispara 2·N queries extras; `/reports/summary` itera usuários e re-consulta tasks — O(N) queries para listar relacionamentos.
- **Recommendation:** Aplicar *Eager Loading* com `joinedload` (playbook §11).

### [MEDIUM] Bare / Generic Exception Catch
- **Location:** routes/task_routes.py:62, 137, 151, 204, 221, 236; routes/user_routes.py:87, 130, 149; routes/report_routes.py:186, 207, 221; utils/helpers.py:46-49, 87-89
- **Evidence:**
  ```python
  except:
      return jsonify({'error': 'Erro interno'}), 500
  ```
- **Impact:** Engole `KeyboardInterrupt`, mascara bugs reais, impossibilita logging estruturado de erros.
- **Recommendation:** Aplicar *Central Error Handler + typed exceptions* (playbook §14).

### [LOW] `print` como logger
- **Location:** routes/task_routes.py:149, 153, 219, 234; routes/user_routes.py:83, 89, 147; services/notification_service.py:21, 24; utils/helpers.py:38-41
- **Evidence:**
  ```python
  print(f"Task criada: {task.id} - {task.title}")
  print(f"ERRO: {str(e)}")
  ```
- **Impact:** Sem níveis, sem rotação, sem contexto estruturado; mistura stdout aplicacional com logs.
- **Recommendation:** Aplicar *Structured Logger* com `logging` (playbook §16).

### [LOW] Deprecated APIs
- **Location:** routes/task_routes.py, routes/report_routes.py, utils/helpers.py (uso de `datetime.utcnow()`); routes/task_routes.py:141 (uso de `type(tags) == list`); models/user.py:27 (uso de `hashlib.md5` — deprecated para senhas segundo OWASP e NIST SP 800-63B); `Model.query.get(id)` (SQLAlchemy 2.0 style moveu para `db.session.get(Model, id)`)
- **Evidence:**
  ```python
  task.created_at = datetime.utcnow()           # DeprecationWarning em Python 3.12+
  if type(tags) == list:                         # usar isinstance
      ...
  user = User.query.get(t.user_id)               # legado — SQLAlchemy 2.0 usa Session.get
  self.password = hashlib.md5(pwd.encode())...   # MD5 não é mais aceita para credenciais
  ```
- **Impact:** `datetime.utcnow()` emite `DeprecationWarning` em Python 3.12 e será removido em versões futuras; `Query.get()` é *legacy* na API 2.0 do SQLAlchemy; MD5 para senha é formalmente proibida pelo NIST. Código quebra silenciosamente em upgrade.
- **Recommendation:** Aplicar *Replace Deprecated APIs* (playbook §14) — `datetime.now(timezone.utc)`, `db.session.get(Model, id)`, `isinstance`, bcrypt/argon2 no lugar de MD5 (também coberto pelo finding CRITICAL de hash).

### [LOW] Estilo anti-idiomático
- **Location:** routes/task_routes.py:141, 210; utils/helpers.py:103; app.py:7 (imports não usados: `os, sys, json`); utils/helpers.py:1-7 (imports não usados)
- **Evidence:**
  ```python
  if type(tags) == list:
      task.tags = ','.join(tags)
  ```
- **Impact:** `type(x) == list` em vez de `isinstance`; imports ociosos; ramificações `if/else True/False` verbosas em `is_overdue`.
- **Recommendation:** Aplicar *Pythonic cleanup* (playbook §18); remover imports não usados.

================================
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
================================
