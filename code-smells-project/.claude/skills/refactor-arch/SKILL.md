---
name: refactor-arch
description: Audita e refatora um projeto backend para o padrão MVC de forma agnóstica de tecnologia (Python/Flask, Node/Express, Java/Spring, etc.). Use sempre que o usuário pedir refatoração arquitetural, auditoria de code smells, migração para MVC, análise de anti-patterns, ou disser algo como "limpa esse projeto", "arruma a arquitetura", "esse código tá ruim, refatora". Ativa também em pedidos de diagnóstico de qualidade ("o que tem de errado aqui?", "revisa a segurança desse projeto") mesmo sem menção explícita a MVC ou refatoração.
---

# refactor-arch

Skill para auditar e refatorar projetos backend para o padrão MVC, independente de linguagem/framework. Executa três fases sequenciais com ponto de confirmação humano antes de qualquer modificação em disco.

## Quando usar

Pedidos de refatoração arquitetural, auditoria de qualidade, detecção de code smells, padronização para MVC, remoção de anti-patterns. A skill foi desenhada para projetos pequenos/médios em Python, Node.js, Java, Go, Ruby, PHP — qualquer stack onde MVC faça sentido como alvo.

## Princípios

- **Agnóstica de tecnologia.** As heurísticas de detecção e o playbook de refatoração descrevem padrões, não comandos específicos. A stack detectada na Fase 1 guia as escolhas concretas (por exemplo, `app.py` em Python vira módulos em `src/`, enquanto `app.js` em Node vira módulos em `src/`).
- **Humano no loop.** A Fase 3 só começa após confirmação explícita. Nenhum arquivo é modificado durante análise/auditoria.
- **Evidência linkada.** Todo finding do relatório referencia arquivo e intervalo de linhas. Todo passo de refatoração cita o finding que está resolvendo.
- **Preservação de comportamento.** A refatoração mantém os endpoints existentes respondendo com o mesmo contrato (método, path, status, shape da resposta). Testes de fumaça validam isso ao final.

## Fluxo — 3 fases

```
┌─────────────┐    ┌─────────────┐    ┌──────────────────┐    ┌───────────────┐
│  Fase 1     │ -> │  Fase 2     │ -> │  Confirmação     │ -> │  Fase 3       │
│  Análise    │    │  Auditoria  │    │  (humano)        │    │  Refatoração  │
└─────────────┘    └─────────────┘    └──────────────────┘    └───────────────┘
```

## Fase 1 — Análise

Objetivo: identificar a stack, mapear a arquitetura atual e imprimir um resumo para o usuário. Nenhum arquivo é modificado.

Passos:

1. Listar arquivos relevantes da raiz (ignorando `.git`, `node_modules`, `__pycache__`, `venv`, `.venv`, `dist`, `build`).
2. Detectar **linguagem e framework** aplicando as heurísticas de `references/project-analysis.md`.
3. Detectar **banco de dados** e bibliotecas de acesso (SQLite/Postgres/MySQL/MongoDB + driver/ORM).
4. Inferir o **domínio da aplicação** a partir de nomes de tabelas/rotas/modelos (ex.: "e-commerce", "LMS", "task manager").
5. Mapear a **arquitetura atual**: existe separação em `models/`, `views/`, `controllers/`, `routes/`, `services/`? O código está em um único arquivo? Há mistura clara de responsabilidades?
6. Listar número de arquivos-fonte, ~linhas de código e tabelas/entidades principais.

Output obrigatório (imprimir no terminal):

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      <linguagem>
Framework:     <framework + versão>
Dependencies:  <libs relevantes>
Domain:        <domínio inferido>
Architecture:  <resumo em 1-2 linhas>
Source files:  <N> files analyzed
DB tables:     <tabelas/entidades>
================================
```

Ao terminar, avançar automaticamente para a Fase 2.

## Fase 2 — Auditoria

Objetivo: cruzar o código contra o catálogo de anti-patterns, gerar um relatório de auditoria e **pedir confirmação** antes de continuar. Nenhum arquivo é modificado.

Passos:

1. Ler `references/anti-patterns.md`. Para cada anti-pattern, aplicar os sinais de detecção listados sobre os arquivos-fonte.
2. Para cada ocorrência encontrada, registrar um **finding** com:
   - nome do anti-pattern e severidade (CRITICAL / HIGH / MEDIUM / LOW)
   - arquivo + intervalo de linhas
   - descrição curta do que foi detectado naquele local
   - impacto concreto (qual risco ou dor de manutenção isso causa)
   - recomendação (qual transformação do playbook se aplica)
3. Detectar **APIs deprecated** do ecossistema identificado na Fase 1 (ver seção correspondente em `references/anti-patterns.md`).
4. Ordenar os findings por severidade (CRITICAL → LOW).
5. Renderizar o relatório seguindo rigorosamente `references/report-template.md`.
6. **Pausar e perguntar** ao usuário:

   ```
   Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
   ```

Se a resposta for qualquer coisa que não seja uma confirmação afirmativa clara (`y`, `yes`, `sim`, `s`, `ok`), **parar aqui**. Não modificar nada.

Regras:

- Mínimo de 5 findings. Se a inspeção for rasa e vier menos que isso, revisitar o código com mais profundidade antes de apresentar o relatório.
- Nenhum finding vago: sempre arquivo + linhas.
- Se múltiplas ocorrências do mesmo anti-pattern aparecem, agrupá-las em um único finding com a lista de locais (não repetir o mesmo item 5 vezes).

## Fase 3 — Refatoração

Objetivo: aplicar as transformações do playbook para resolver os findings, reorganizar o projeto segundo `references/mvc-guidelines.md`, e validar que a aplicação continua funcionando.

Passos:

1. Ler `references/mvc-guidelines.md` e `references/refactor-playbook.md`.
2. Planejar a nova estrutura de diretórios para a stack detectada. Seguir os exemplos de layout da guideline, adaptando à linguagem (por exemplo, `src/controllers/` em Node, `controllers/` direto na raiz em Python/Flask).
3. Para cada finding, aplicar a transformação correspondente do playbook, na ordem:
   - primeiro os CRITICAL de segurança (SQL injection, credenciais, senhas, auth ausente);
   - depois os HIGH (God files, regra no controller, estado global);
   - depois MEDIUM e LOW.
4. Mover código para as novas camadas. Preservar todos os endpoints existentes (método + path + contrato de resposta).
5. Extrair configuração para um módulo dedicado; carregar segredos via variáveis de ambiente com fallback documentado.
6. Centralizar tratamento de erro em um middleware/handler.
7. Garantir um entry point claro (`app.py` / `src/app.js` / equivalente) que apenas compõe as dependências — sem lógica de negócio.

### Validação (obrigatória)

Antes de reportar sucesso:

1. **Boot da aplicação** — subir o processo em background, verificar ausência de exceções no startup, depois derrubar.
2. **Smoke test dos endpoints** — bater em pelo menos `GET /health` (ou equivalente) e em um endpoint representativo de cada recurso (produtos/cursos/tasks). Verificar status codes coerentes (2xx / 4xx onde esperado).
3. **Comparar shape de resposta** com o comportamento pré-refatoração (chaves principais do JSON preservadas).

Se algum passo falhar, **não** reportar sucesso: corrigir o problema ou reverter a alteração específica que causou a regressão.

Output final:

```
================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
<árvore de diretórios resultante>

## Findings addressed
<N / total resolvidos>

## Validation
  ✓ Application boots without errors
  ✓ Endpoints respond correctly (<lista de endpoints testados>)
  ✓ Zero CRITICAL findings remaining
================================
```

## Referências

Ler cada arquivo no momento em que a fase correspondente começa, não tudo de uma vez:

- `references/project-analysis.md` — heurísticas de detecção de linguagem, framework, banco e arquitetura (Fase 1).
- `references/anti-patterns.md` — catálogo de anti-patterns com sinais de detecção e severidade, incluindo APIs deprecated (Fase 2).
- `references/report-template.md` — formato exato do relatório de auditoria (Fase 2).
- `references/mvc-guidelines.md` — regras do padrão MVC alvo e layout por stack (Fase 3).
- `references/refactor-playbook.md` — padrões concretos de transformação, antes/depois (Fase 3).
