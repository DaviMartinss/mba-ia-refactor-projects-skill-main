# task-manager-api

API de Task Manager em Python/Flask usada como entrada do desafio `refactor-arch`. Diferente dos outros projetos, este já possui alguma separação de camadas (`models/`, `routes/`, `services/`, `utils/`), mas ainda contém problemas arquiteturais e de qualidade.

## Como rodar

```bash
pip install -r requirements.txt
python seed.py
python app.py
```

A aplicação sobe em `http://localhost:5000`. O `seed.py` popula o banco SQLite (`tasks.db`) com usuários, categorias e tasks de exemplo — **rode-o antes do primeiro boot**, caso contrário os endpoints vão retornar listas vazias.

## Análise Manual

O projeto possui separação prévia em `models/`, `routes/`, `services/` e `utils/`, com Blueprints organizando as rotas por domínio. Ainda assim, a estrutura não impede a ocorrência de problemas relevantes de segurança e de distribuição de responsabilidade. Os achados abaixo estão agrupados por severidade.

### CRITICAL

**Hash de senha com MD5 sem salt.** `User.set_password` e `User.check_password` utilizam MD5, algoritmo considerado criptograficamente quebrado e inadequado para armazenamento de senha. A ausência de salt torna rainbow tables diretamente aplicáveis.

```python
def set_password(self, pwd):
    self.password = hashlib.md5(pwd.encode()).hexdigest()

def check_password(self, pwd):
    return self.password == hashlib.md5(pwd.encode()).hexdigest()
```

O padrão esperado é `bcrypt`, `argon2` ou `scrypt` com salt por usuário.

**`to_dict()` do User expõe o hash da senha.** O DTO padrão inclui o campo `password`, e todos os endpoints que serializam usuário — criação, login, consulta, atualização e relatórios — retornam o hash na resposta.

```python
def to_dict(self):
    return {
        'id': self.id,
        'name': self.name,
        'email': self.email,
        'password': self.password,
        'role': self.role,
        ...
    }
```

Combinado com o MD5, equivale a publicar as senhas para qualquer cliente autenticado.

**Credenciais SMTP e `SECRET_KEY` hardcoded.** `NotificationService` define host, usuário e senha de SMTP no próprio construtor; `app.py` define a `SECRET_KEY` como literal. Não há leitura de variáveis de ambiente ou configuração externa.

```python
class NotificationService:
    def __init__(self):
        self.email_host = 'smtp.gmail.com'
        self.email_user = 'taskmanager@gmail.com'
        self.email_password = 'senha123'
```

### HIGH

**Regra de negócio dentro dos handlers HTTP.** Os módulos em `routes/` concentram cálculo de `overdue`, `completion_rate`, agregações de estatísticas por usuário e cascade delete, sem delegação para `services/` ou para os próprios models. A pasta `services/` existe, mas contém apenas o `NotificationService`, que não é utilizado pelas rotas.

```python
@task_bp.route('/tasks', methods=['GET'])
def get_tasks():
    tasks = Task.query.all()
    for t in tasks:
        if t.due_date:
            if t.due_date < datetime.utcnow():
                if t.status != 'done' and t.status != 'cancelled':
                    task_data['overdue'] = True
```

O acoplamento ao Flask impede reutilizar a regra fora do contexto HTTP e dificulta testes isolados.

**Autenticação fake e ausência de autorização.** `POST /login` retorna como token uma string concatenando um prefixo fixo com o id do usuário — sem assinatura, expiração ou verificação posterior. Nenhum outro endpoint exige ou valida o token.

```python
return jsonify({
    'message': 'Login realizado com sucesso',
    'user': user.to_dict(),
    'token': 'fake-jwt-token-' + str(user.id)
}), 200
```

`PUT /users/<id>` aceita alteração do campo `role` sem restrição, permitindo que qualquer cliente se promova a `admin`.

### MEDIUM

**Validação duplicada em `create_task` e `update_task`.** Os handlers repetem os mesmos blocos de checagem (tamanho do título, lista de status válidos, faixa de prioridade, parse de `due_date`). Valores válidos estão embutidos inline em múltiplos pontos.

```python
# create_task
if status not in ['pending', 'in_progress', 'done', 'cancelled']:
    return jsonify({'error': 'Status inválido'}), 400

# update_task — mesmo bloco duplicado
if data['status'] not in ['pending', 'in_progress', 'done', 'cancelled']:
    return jsonify({'error': 'Status inválido'}), 400
```

Qualquer ajuste de regra exige alteração em múltiplos arquivos, com risco de divergência.

**N+1 queries via ORM mal utilizado.** A listagem de tasks percorre os resultados e dispara `User.query.get` e `Category.query.get` dentro do loop. O mesmo padrão aparece no relatório de produtividade e na listagem de categorias. SQLAlchemy oferece `joinedload` e agregações nativas para evitar esse custo.

```python
for t in tasks:
    if t.user_id:
        user = User.query.get(t.user_id)
    if t.category_id:
        cat = Category.query.get(t.category_id)
```

Uma listagem com 100 tasks gera cerca de 200 queries adicionais.

**`except:` nu mascarando exceções.** Vários handlers usam cláusulas `except:` sem tipo, capturando inclusive `KeyboardInterrupt` e `SystemExit`. Não há log de stacktrace, e a resposta colapsa em uma mensagem `500` genérica.

```python
try:
    ...
except:
    return jsonify({'error': 'Erro interno'}), 500
```

### LOW

**Imports não utilizados.** O topo de `app.py` importa `os, sys, json, datetime` mas usa apenas `datetime`. `task_routes.py` importa `json, os, sys, time` sem utilizá-los, e o mesmo ocorre em `user_routes.py` (`hashlib, json`) e `report_routes.py` (`json`).

**`print` como logger e `type(x) == list` em vez de `isinstance`.** Não há configuração de `logging`; eventos são impressos com `print`. A checagem de tipo é feita com `type(x) == list`, que falha para subclasses e contraria o PEP 8.

```python
if type(tags) == list:
    task.tags = ','.join(tags)
```

**Validação de email e política de senha frágeis.** A regex aceita endereços sem TLD (`"a@b"` passa) e a política de senha exige apenas 4 caracteres.

```python
if not re.match(r'^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$', email):
    return jsonify({'error': 'Email inválido'}), 400

if len(password) < 4:
    return jsonify({'error': 'Senha deve ter no mínimo 4 caracteres'}), 400
```

