# code-smells-project

API de E-commerce em Python/Flask usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
pip install -r requirements.txt
python app.py
```

A aplicação sobe em `http://localhost:5000`. O banco SQLite (`loja.db`) é criado automaticamente no primeiro boot, já com produtos e usuários de exemplo.

## Análise Manual

Problemas identificados por inspeção manual do código, agrupados por severidade.

### CRITICAL

**SQL Injection em praticamente todas as queries.** Todas as queries em `models.py` são construídas por concatenação de strings, sem uso de parâmetros. O login, por exemplo, embute `email` e `senha` diretamente no SQL — uma entrada como `' OR 1=1 --` autentica qualquer usuário.

```python
def login_usuario(email, senha):
    cursor.execute(
        "SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'"
    )
```

O mesmo padrão se repete em criação/atualização/remoção de produto, criação de usuário e na busca com filtros.

**Endpoint administrativo que executa SQL arbitrário.** A rota `POST /admin/query` lê uma string do body e a repassa direto para `cursor.execute`.

```python
@app.route("/admin/query", methods=["POST"])
def executar_query():
    query = request.get_json().get("sql", "")
    cursor.execute(query)
```

**Endpoints administrativos destrutivos sem autenticação.** Nem `/admin/query` nem `/admin/reset-db` possuem decorator/middleware de autenticação, checagem de role ou token CSRF. `/admin/reset-db` apaga as quatro tabelas do domínio (`itens_pedido`, `pedidos`, `produtos`, `usuarios`) em uma única chamada. Combinado com `CORS(app)` sem restrição de origem, basta um `fetch()` em uma página qualquer para disparar a destruição do banco. O impacto equivale ao de SQL Injection e justifica a mesma severidade.

**Credenciais hardcoded e debug ligado em produção.** A `SECRET_KEY` está literal no código, o Flask é iniciado com `debug=True` (o que habilita o Werkzeug debugger e permite execução remota de código pelo navegador) e o endpoint de health check retorna a própria secret key na resposta.

```python
app.config["SECRET_KEY"] = "minha-chave-super-secreta-123"
app.config["DEBUG"] = True
# ...
return jsonify({
    "status": "ok",
    "secret_key": "minha-chave-super-secreta-123"
})
```

**Senhas armazenadas e comparadas em texto puro.** Não há hash nem salt. A criação de usuário grava a senha crua e o login concatena a senha na query — acumulando o risco com o SQL Injection acima. O seed do banco insere credenciais como `"admin123"`, `"123456"` e `"senha123"`.

**God Files — ausência total de separação MVC.** `models.py` concentra acesso a dados, regras de negócio (cálculo de desconto por faixa, baixa de estoque, validação de pedido) e formatação de DTO em um único arquivo. `controllers.py` acumula validação, orquestração, "notificações" via `print` e serialização. Rotas administrativas vivem inline em `app.py`. A estrutura não reflete Model, View ou Controller.

### HIGH

**Conexão global ao banco compartilhada entre threads.** A conexão SQLite é inicializada uma vez em uma variável de módulo e reutilizada por todas as requisições, com `check_same_thread=False` silenciando o aviso do driver.

```python
db_connection = None

def get_db():
    global db_connection
    if db_connection is None:
        db_connection = sqlite3.connect(db_path, check_same_thread=False)
    return db_connection
```

Sob concorrência o padrão gera erros de `database is locked`, transações cruzadas entre requisições e dificulta testes com isolamento.

### MEDIUM

**N+1 queries nas listagens de pedidos.** `get_todos_pedidos` e `get_pedidos_usuario` executam uma query adicional por pedido para buscar os itens e mais uma por item para buscar o nome do produto. O problema é resolvível com um único `JOIN` ou um `WHERE produto_id IN (...)`.

```python
for row in rows:
    cursor2.execute("SELECT * FROM itens_pedido WHERE pedido_id = " + str(row["id"]))
    for item in cursor2.fetchall():
        cursor3.execute("SELECT nome FROM produtos WHERE id = " + str(item["produto_id"]))
```

**Validação duplicada entre `criar_produto` e `atualizar_produto`.** Os dois handlers repetem o mesmo bloco de checagens (preço negativo, tamanho do nome, lista de categorias válidas embutida inline). Qualquer ajuste de regra exige alteração em múltiplos pontos, com risco de divergência.

**Efeitos colaterais de notificação dentro do controller.** A criação de pedido e a mudança de status imprimem mensagens como `print("ENVIANDO EMAIL: ...")` e `print("ENVIANDO SMS: ...")` diretamente no fluxo HTTP. Não há camada de serviço/fila, nem integrador real — apenas acoplamento ao `stdout`.

### LOW

**Uso de `print` como logger.** Não há configuração de `logging`; toda a observabilidade é feita via `print`, sem níveis, sem timestamp estruturado e sem controle de verbosidade.

```python
print("Listando " + str(len(produtos)) + " produtos")
print("ERRO: " + str(e))
```

**Tratamento genérico de exceções com information disclosure.** Quase todos os handlers terminam com `except Exception as e: return jsonify({"erro": str(e)})`. O padrão mistura erros esperados (validação) com inesperados (bugs, infra) e expõe detalhes internos — inclusive mensagens do driver SQL — para o cliente.

**Concatenação de strings e números mágicos.** O código usa concatenação em vez de f-strings (`"Produto " + str(id) + " deletado"`) e regras de negócio carregam valores sem nome — por exemplo, as faixas de desconto `10000`, `5000`, `1000` com percentuais `0.1`, `0.05`, `0.02` hardcoded dentro do cálculo.

