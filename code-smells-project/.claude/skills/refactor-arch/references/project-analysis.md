# Project Analysis — Detection Heuristics

Heurísticas para a Fase 1. Todas as detecções usam **evidência observável no repositório** (arquivos, imports, conteúdo de manifestos) — nunca adivinhar.

## 1. Detecção de linguagem

Ordem: leia manifestos primeiro; se ausentes, caia nas extensões.

| Linguagem | Sinal primário | Sinais secundários |
|---|---|---|
| Python | `requirements.txt`, `pyproject.toml`, `Pipfile`, `setup.py` | `*.py` na raiz |
| Node.js | `package.json` | `*.js`, `*.ts`, `*.mjs`, `node_modules/` |
| Java | `pom.xml`, `build.gradle`, `build.gradle.kts` | `*.java`, `src/main/java/` |
| Go | `go.mod` | `*.go`, `main.go` |
| Ruby | `Gemfile` | `*.rb`, `config.ru` |
| PHP | `composer.json` | `*.php`, `public/index.php` |
| C# | `*.csproj`, `*.sln` | `*.cs`, `Program.cs` |

Caso apareça mais de um (ex.: projeto polyglot), escolher a linguagem do **entry point HTTP** — o arquivo que sobe o servidor.

## 2. Detecção de framework

### Python
- **Flask**: `from flask import Flask`, `Flask(__name__)`, `app.route`
- **Django**: `manage.py`, `settings.py`, `INSTALLED_APPS`
- **FastAPI**: `from fastapi import FastAPI`, `@app.get(`
- **Bottle**: `from bottle import`

### Node.js
- **Express**: `require('express')` ou `import express`, `express()`
- **Koa**: `require('koa')`, `new Koa()`
- **Fastify**: `require('fastify')`, `fastify(`
- **NestJS**: `@nestjs/core` em `package.json`, `@Module(`, `@Controller(`
- **Hapi**: `@hapi/hapi`

### Java
- **Spring Boot**: `@SpringBootApplication`, `spring-boot-starter-*` em `pom.xml`
- **Javalin**: `io.javalin`
- **Jakarta/Servlet**: `javax.servlet` / `jakarta.servlet`

### Go
- **net/http** puro: `http.HandleFunc`, `http.ListenAndServe`
- **Gin**: `github.com/gin-gonic/gin`
- **Echo**: `github.com/labstack/echo`
- **Fiber**: `github.com/gofiber/fiber`

### Ruby
- **Rails**: `config/application.rb`, `bin/rails`
- **Sinatra**: `require 'sinatra'`

Registrar o framework + versão quando disponível em `requirements.txt`/`package.json`/`pom.xml`.

## 3. Detecção de banco de dados

Busca no código por imports/strings conhecidas:

| Banco | Sinais |
|---|---|
| SQLite | `sqlite3`, `sqlite:///`, `*.db`, `better-sqlite3` |
| Postgres | `psycopg2`, `psycopg`, `pg`, `postgres://`, `asyncpg` |
| MySQL/MariaDB | `mysql-connector`, `pymysql`, `mysql2`, `mariadb` |
| MongoDB | `pymongo`, `mongoose`, `mongodb://` |
| Redis | `redis`, `ioredis`, `redis://` |
| DynamoDB | `boto3.resource('dynamodb')`, `@aws-sdk/client-dynamodb` |

ORMs comuns (importante para saber como fazer o refactor):

| ORM | Ecossistema |
|---|---|
| SQLAlchemy, Flask-SQLAlchemy, Tortoise, Peewee, Django ORM | Python |
| Sequelize, TypeORM, Prisma, Mongoose, Knex, Drizzle | Node |
| JPA/Hibernate, MyBatis | Java |
| GORM, Ent, sqlx | Go |
| ActiveRecord | Ruby |

Registrar: driver + ORM + strings de conexão encontradas (sem expor valores sensíveis).

## 4. Inferência de domínio

Fontes (nesta ordem):
1. Nomes de tabelas/entidades (`produtos`, `pedidos`, `users`, `courses`, `tasks`, `enrollments`, etc.).
2. Paths das rotas (`/products`, `/checkout`, `/tasks`).
3. README do projeto, se existir.
4. Comentários ou docstrings do entry point.

Formular em uma frase curta: *"API de e-commerce (produtos, usuários, pedidos)"*, *"LMS com fluxo de checkout"*, *"Task manager com usuários, categorias e relatórios"*.

## 5. Mapeamento da arquitetura atual

Classificar em uma das categorias:

- **Monolítica sem camadas** — tudo em 1-3 arquivos na raiz, sem pastas de separação. Controllers/rotas/acesso a dados no mesmo módulo.
- **Parcialmente separada** — existem pastas como `models/`, `routes/`, `services/` mas há lógica de negócio nos handlers HTTP, cascade delete manual, DTOs vazando dados sensíveis.
- **MVC adequado** — camadas bem divididas, controllers finos, models/repositories isolados, views/rotas como apresentação.

Para decidir entre "parcialmente separada" e "MVC adequado", checar:
- Controllers contêm loops/cálculos de agregação? → parcial.
- `services/` existe mas está vazio ou não é usado pelos handlers? → parcial.
- Models expõem campos sensíveis (`password`, `token`) no DTO de serialização? → parcial.

## 6. Contagem de escopo

Para o resumo da Fase 1:

- **Source files**: quantidade de arquivos da linguagem primária, excluindo testes, migrações e vendored deps.
- **Lines of code**: soma das linhas dos arquivos acima (ordem de grandeza basta).
- **DB tables / entities**: listar nomes encontrados em `CREATE TABLE`, `db.Model`, `@Entity`, schemas Mongoose, etc.

## 7. Saídas da Fase 1

Tudo que for detectado aqui alimenta diretamente a Fase 2 (qual catálogo de APIs deprecated aplicar) e a Fase 3 (qual layout de diretórios usar). Guardar em memória (ou num scratchpad markdown temporário) os seguintes campos:

```
language: <str>
framework: <str>
framework_version: <str | "unknown">
db: <str>
orm: <str | "none">
domain: <str>
architecture_state: "monolithic" | "partial" | "mvc"
entry_point: <path>
source_files: [<paths>]
tables: [<names>]
```
