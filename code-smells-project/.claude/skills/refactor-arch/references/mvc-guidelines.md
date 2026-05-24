# MVC Guidelines — Alvo da Refatoração

Regras do padrão MVC que a Fase 3 deve alcançar. Agnóstico: os exemplos de layout são ilustrativos, o objetivo é a separação de responsabilidades, não a nomenclatura exata dos diretórios.

## Responsabilidades por camada

### Model
- Representa entidades do domínio e encapsula persistência.
- Contém: definição de schema (ORM ou classes), queries, validações de invariantes de dados.
- **Não contém:** referências a `request`/`response`, formatação de JSON de saída, regra que dependa do canal HTTP.

### View / Presenter (DTO)
- Serializa o model para o formato de resposta (JSON, HTML, etc.).
- Responsável por **ocultar campos sensíveis** (`password`, `token`, `ssn`).
- **Não contém:** lógica de negócio, queries ao banco.

### Controller (Handler HTTP)
- Recebe request, valida input, **delega** para services/models, devolve response.
- Deve ser fino — idealmente menos de 15 linhas por handler.
- **Não contém:** SQL, agregações, orquestração de múltiplos models, envio de email, cálculo de regra.

### Service (camada extra obrigatória na prática)
- Orquestra operações que envolvem múltiplos models ou efeitos externos (pagamento, email, fila).
- Contém a regra de negócio.
- **Não contém:** referências a `request`/`response`.

### Repository (opcional, mas recomendado quando há ORM)
- Abstrai o acesso ao banco por trás de métodos nomeados pelo domínio (`find_by_email`, `active_enrollments_for_course`).
- Permite trocar o ORM ou mockar em testes sem tocar nos services.

## Layout por stack

### Python / Flask (exemplo: `code-smells-project`, `task-manager-api`)

```
project/
├── app.py                  # entry point — só compõe dependências
├── config.py               # leitura de env vars, defaults
├── requirements.txt
├── controllers/
│   ├── __init__.py
│   ├── produto_controller.py
│   └── pedido_controller.py
├── services/
│   ├── pedido_service.py
│   └── auth_service.py
├── models/
│   ├── produto.py
│   └── pedido.py
├── repositories/           # opcional
│   └── pedido_repository.py
├── middleware/
│   ├── auth.py
│   └── error_handler.py
└── utils/
    └── validators.py
```

No Flask, `controllers/` expõe Blueprints. `app.py` só faz `app.register_blueprint(...)` e `app.run()`.

### Node.js / Express (exemplo: `ecommerce-api-legacy`)

```
project/
├── src/
│   ├── app.js              # entry point
│   ├── config.js
│   ├── controllers/
│   │   ├── courseController.js
│   │   └── checkoutController.js
│   ├── services/
│   │   ├── checkoutService.js
│   │   └── paymentService.js
│   ├── models/             # ou schemas, dependendo do ORM
│   ├── routes/
│   │   └── index.js        # monta os Routers
│   ├── middleware/
│   │   ├── auth.js
│   │   └── errorHandler.js
│   └── utils/
├── package.json
└── .env.example
```

`src/app.js` compõe middlewares e routers, sem regra de negócio. Cada Router delega a um controller; o controller delega a um service.

### Java / Spring Boot

```
src/main/java/com/company/app/
├── Application.java
├── controller/
├── service/
├── repository/
├── model/  (entities)
├── dto/
└── config/
```

### Go / net-http ou Gin

```
project/
├── cmd/api/main.go
├── internal/
│   ├── handler/
│   ├── service/
│   ├── repository/
│   └── domain/
└── pkg/
```

## Regras invioláveis pós-refatoração

1. **Entry point é burro.** Só registra rotas/middlewares, lê config, sobe servidor. Zero regra de negócio.
2. **Controller não fala com o banco.** Se um handler tem query, SQL ou `.filter(...)`, está errado — mover para repository/service.
3. **Controller não formata resposta customizada com base em regra.** Se precisa decidir *o que* devolver com base em estado do domínio, a decisão é no service.
4. **Nenhum campo sensível cruza o DTO.** `password`, `token`, `api_key`, números de cartão — nunca no JSON de saída. DTO explícito, não `to_dict()` que cospe tudo.
5. **Configuração externa.** `SECRET_KEY`, credenciais de banco, chaves de API, hosts — todos vêm de variáveis de ambiente com fallback documentado em `.env.example`.
6. **Erro centralizado.** Um middleware/handler global captura exceções, loga com stacktrace, devolve resposta padronizada `{error: {code, message}}`. Handlers individuais não precisam de `try/except` defensivo.
7. **Logger estruturado.** Substituir `print` / `console.log` por `logging` (Python), `winston`/`pino` (Node), equivalente idiomático da stack. Níveis: DEBUG, INFO, WARN, ERROR.
8. **Transações explícitas** quando múltiplas escritas formam uma unidade de negócio (checkout, cascade delete, transferência).

## Preservação de comportamento

A refatoração **não pode** alterar:
- Método HTTP + path de nenhum endpoint existente.
- Status codes retornados em sucesso ou erro conhecido.
- Chaves principais do JSON de resposta (pode-se remover campos sensíveis, nunca renomear campos públicos).

Se uma mudança de contrato for necessária (ex.: remover `password` do response), documentar explicitamente no output da Fase 3 como **breaking change intencional** com justificativa.

## Critérios de "pronto"

A Fase 3 só termina quando:
- Todos os CRITICAL do relatório foram resolvidos.
- Nenhum controller contém SQL, agregação ou cascade manual.
- Todos os segredos saíram do código-fonte.
- Boot limpo + smoke test passando (ver validação na `SKILL.md`).
