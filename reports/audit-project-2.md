# Phase 2 — Architecture Audit Report

**Project:** ecommerce-api-legacy
**Date:** 2026-04-21
**Stack:** Node.js + Express ^4.18.2 + sqlite3 ^5.1.6
**Domain:** LMS API com fluxo de checkout (users, courses, enrollments, payments, audit_logs)

## Summary
- Total findings: 13
- CRITICAL: 4   HIGH: 3   MEDIUM: 3   LOW: 3
- Files affected: 3 (src/app.js, src/AppManager.js, src/utils.js)

## Findings

### [CRITICAL] Hardcoded Secrets
- **Location:** src/utils.js:1-7
- **Evidence:**
  ```js
  const config = {
      dbUser: "admin_master",
      dbPass: "senha_super_secreta_prod_123",
      paymentGatewayKey: "pk_live_1234567890abcdef",
      smtpUser: "no-reply@fullcycle.com.br",
      port: 3000
  };
  ```
- **Impact:** Chave de produção do gateway (`pk_live_`) e credencial de DB ficam versionadas no repositório; qualquer leitor do código pode autenticar-se no gateway e rotacionar a chave exige patch + redeploy.
- **Recommendation:** Aplicar *Move Secrets to Environment Variables* (playbook §2).

### [CRITICAL] Plain-text Passwords / Weak Hash
- **Location:** src/utils.js:17-23 (uso em src/AppManager.js:68); seed em src/AppManager.js:18
- **Evidence:**
  ```js
  function badCrypto(pwd) {
      let hash = "";
      for(let i = 0; i < 10000; i++) {
          hash += Buffer.from(pwd).toString('base64').substring(0, 2);
      }
      return hash.substring(0, 10);
  }
  ```
- **Impact:** Digest é determinístico, sem salt, colidível e efetivamente reversível (apenas 2 primeiros chars de base64 repetidos); vazamento do DB compromete todas as contas. Além disso, o seed grava a senha `'123'` em texto claro e o default de checkout é `"123456"`.
- **Recommendation:** Aplicar *Replace Weak Hash with bcrypt/argon2* (playbook §3).

### [CRITICAL] Missing Auth em endpoints administrativos/destrutivos
- **Location:** src/AppManager.js:80-129 (financial-report); src/AppManager.js:131-137 (delete user)
- **Evidence:**
  ```js
  app.get('/api/admin/financial-report', (req, res) => { ... });
  app.delete('/api/users/:id', (req, res) => {
      this.db.run("DELETE FROM users WHERE id = ?", [id], (err) => {
          res.send("Usuário deletado, mas as matrículas e pagamentos ficaram sujos no banco.");
      });
  });
  ```
- **Impact:** Qualquer anônimo extrai faturamento completo com PII dos alunos e apaga qualquer usuário, deixando o banco em estado inconsistente (matrículas/pagamentos órfãos).
- **Recommendation:** Aplicar *Add Auth Middleware + Role Check* (playbook §4).

### [CRITICAL] God File / God Class
- **Location:** src/AppManager.js:1-141
- **Evidence:**
  ```js
  class AppManager {
      initDb() { /* schema + seed */ }
      setupRoutes(app) { /* checkout + report + delete, todos acessando this.db */ }
  }
  ```
- **Impact:** Uma única classe cuida de conexão, schema, seed, roteamento, regra de negócio de checkout, relatório e deleção — nada é testável isoladamente e qualquer mudança cascateia por todo o arquivo.
- **Recommendation:** Aplicar *Split into MVC Layers (Routes / Controllers / Services / Repositories)* (playbook §6).

### [HIGH] Business Logic no Controller
- **Location:** src/AppManager.js:28-78 (checkout); src/AppManager.js:80-129 (report)
- **Evidence:**
  ```js
  let status = cc.startsWith("4") ? "PAID" : "DENIED";
  if (status === "DENIED") return res.status(400).send("Pagamento recusado");
  // decisão de criar usuário, processar pagamento, gravar matrícula/pagamento/audit
  // tudo dentro do handler HTTP
  ```
- **Impact:** Decisão de cobrança, criação de usuário, agregação de faturamento e hashing estão acoplados ao framework web, tornando o fluxo não reutilizável e impossível de testar sem subir Express.
- **Recommendation:** Aplicar *Move Logic to Service Layer* (playbook §7).

### [HIGH] Missing Transaction em fluxo multi-step
- **Location:** src/AppManager.js:50-62
- **Evidence:**
  ```js
  this.db.run("INSERT INTO enrollments ...", [...], function(err) {
      self.db.run("INSERT INTO payments ...", [...], function(err) {
          self.db.run("INSERT INTO audit_logs ...", [...], (err) => { ... });
      });
  });
  ```
- **Impact:** Falha em qualquer insert intermediário deixa matrícula sem pagamento ou pagamento sem log — cobrança sem curso entregue ou matrícula sem cobrança, sem rollback.
- **Recommendation:** Aplicar *Wrap Multi-Step Flow in Transaction* (playbook §9).

### [HIGH] Global Mutable State
- **Location:** src/utils.js:9-15, 25
- **Evidence:**
  ```js
  let globalCache = {};
  let totalRevenue = 0;
  function logAndCache(key, data) {
      globalCache[key] = data;
  }
  module.exports = { ..., globalCache, totalRevenue };
  ```
- **Impact:** Cache sem TTL/limite acumula indefinidamente (memory leak previsível); o estado atravessa requisições e testes, impedindo isolamento.
- **Recommendation:** Aplicar *Dependency Injection / Remove Module-level Mutable State* (playbook §8).

### [MEDIUM] N+1 Queries
- **Location:** src/AppManager.js:83-128
- **Evidence:**
  ```js
  courses.forEach(c => {
      this.db.all("SELECT * FROM enrollments WHERE course_id = ?", [c.id], (err, enrollments) => {
          enrollments.forEach(enr => {
              this.db.get("SELECT name, email FROM users WHERE id = ?", [enr.user_id], ...);
              this.db.get("SELECT amount, status FROM payments WHERE enrollment_id = ?", [enr.id], ...);
          });
      });
  });
  ```
- **Impact:** 1 + N_cursos + 2·N_matrículas queries por request, com agregação controlada por contadores manuais decrementais — frágil e caro conforme o catálogo cresce.
- **Recommendation:** Aplicar *Collapse N+1 into JOIN with Aggregation* (playbook §11).

### [MEDIUM] Validação pobre / contrato com campos abreviados
- **Location:** src/AppManager.js:29-35
- **Evidence:**
  ```js
  let u = req.body.usr;
  let e = req.body.eml;
  let p = req.body.pwd;
  let cid = req.body.c_id;
  let cc = req.body.card;
  if (!u || !e || !cid || !cc) return res.status(400).send("Bad Request");
  ```
- **Impact:** Sem validação de email, força de senha ou formato/validade de cartão; senha nem sequer é obrigatória (cai no default `"123456"`); nomes abreviados dificultam consumo do contrato.
- **Recommendation:** Aplicar *Extract Validation into Schema/Middleware* (playbook §12) com nomes explícitos no body.

### [MEDIUM] Tratamento de erros não padronizado / mensagens ad-hoc
- **Location:** src/AppManager.js:38,41,48,51,55,84,135
- **Evidence:**
  ```js
  if (err || !course) return res.status(404).send("Curso não encontrado");
  if (err) return res.status(500).send("Erro DB");
  if (err) return res.status(500).send("Erro Matrícula");
  res.send("Usuário deletado, mas as matrículas e pagamentos ficaram sujos no banco.");
  ```
- **Impact:** Cliente não consegue tratar erros programaticamente (mistura `send` texto puro com `json`); erro do delete é ignorado e retorna 200 mesmo em falha.
- **Recommendation:** Aplicar *Centralized Error Handler with Typed Errors* (playbook §14).

### [LOW] `console.log` como logger, inclusive de PII
- **Location:** src/AppManager.js:45; src/utils.js:13; src/app.js:13
- **Evidence:**
  ```js
  console.log(`Processando cartão ${cc} na chave ${config.paymentGatewayKey}`);
  ```
- **Impact:** Loga número de cartão + chave de gateway em stdout — violação direta de PCI-DSS; sem níveis, rotação ou redação.
- **Recommendation:** Aplicar *Adopt Structured Logger with Redaction* (playbook §16).

### [LOW] Deprecated APIs
- **Location:** src/AppManager.js (uso de `new Buffer(...)` indireto via `Buffer.from` ok, mas `require` legado); src/utils.js:17-23 (`Buffer.from(pwd).toString('base64')` ok, porém padrão callback-style); src/AppManager.js (callbacks do `sqlite3` em vez de API baseada em promessas); uso de `var`/`let` indiscriminado onde `const` é apropriado em Node 18+
- **Evidence:**
  ```js
  const self = this;
  this.db.run("INSERT ...", [...], function(err) {  // callback-style deprecated em favor de Promise/async
      self.db.run("INSERT ...", [...], function(err) { ... });
  });
  ```
- **Impact:** Callback hell do `sqlite3` é padrão legado — a comunidade Node recomenda `better-sqlite3` (síncrono, mais rápido) ou wrappers com `promisify`/`util.promisify`; `var`/`let` sem reatribuição destoa do padrão moderno `const`; `require` CommonJS é aceitável mas ESM é o default para Node ≥20.
- **Recommendation:** Aplicar *Replace Deprecated APIs* (playbook §14) — migrar para `better-sqlite3` ou `sqlite3` com `promisify`, trocar callbacks por `async/await`, `let` sem reatribuição → `const`.

### [LOW] Estilo anti-idiomático (let indiscriminado, callback hell, nomes abreviados, `self = this`)
- **Location:** src/AppManager.js:26,29-33,52; padrão ao longo do arquivo
- **Evidence:**
  ```js
  const self = this;
  let u = req.body.usr;        // nunca reatribuída
  let enrId = this.lastID;     // nunca reatribuída
  ```
- **Impact:** Dificulta raciocinar sobre mutabilidade; callbacks aninhados inviabilizam `try/catch` e leitura linear do fluxo quando async/await resolveria naturalmente.
- **Recommendation:** Aplicar *Modernize to const/async-await* (playbook §18).

---

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
