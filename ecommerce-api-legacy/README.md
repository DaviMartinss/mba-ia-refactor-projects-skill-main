# ecommerce-api-legacy

LMS API (com fluxo de checkout) em Node.js/Express usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
npm install
npm start
```

A aplicação sobe em `http://localhost:3000`. O banco SQLite é em memória e já carrega seeds automaticamente no boot.

Exemplos de requisições estão em `api.http`.

## Análise Manual

Problemas identificados por inspeção manual do código, agrupados por severidade.

### CRITICAL

**Credenciais e chave de gateway hardcoded no código-fonte.** O objeto `config` em `utils.js` carrega usuário/senha de banco, chave `pk_live_` do gateway de pagamento e usuário SMTP diretamente no repositório. A chave do gateway também aparece em `console.log` junto com o número do cartão durante o checkout, violando PCI-DSS.

```js
const config = {
    dbPass: "senha_super_secreta_prod_123",
    paymentGatewayKey: "pk_live_1234567890abcdef",
    smtpUser: "no-reply@fullcycle.com.br",
    port: 3000
};

// no checkout:
console.log(`Processando cartão ${cc} na chave ${config.paymentGatewayKey}`);
```

**Hash de senha caseiro e inseguro (`badCrypto`).** A função não é um hash criptográfico — é uma transformação determinística que repete os dois primeiros caracteres de `base64(senha)` 10.000 vezes e trunca o resultado em 10 caracteres. Sem salt, sem resistência a colisão, reversível.

```js
function badCrypto(pwd) {
    let hash = "";
    for (let i = 0; i < 10000; i++) {
        hash += Buffer.from(pwd).toString('base64').substring(0, 2);
    }
    return hash.substring(0, 10);
}
```

Quando a senha não é informada no checkout, o código cai em um default fixo `"123456"` antes de chamar `badCrypto`.

**Autorização ausente em endpoints administrativos e destrutivos.** `GET /api/admin/financial-report` e `DELETE /api/users/:id` não possuem middleware de autenticação ou checagem de role. A resposta do delete assume explicitamente que deixa o banco em estado inconsistente: `"Usuário deletado, mas as matrículas e pagamentos ficaram sujos no banco."`.

### HIGH

**Callback hell dentro de uma God Class.** `AppManager` concentra inicialização de schema, seed, registro de rotas, orquestração de pagamento, gravação de auditoria e logging, com callbacks aninhados em cinco níveis e uso de `self = this` para contornar o escopo.

```js
this.db.get("SELECT * FROM courses WHERE id = ?", [cid], (err, course) => {
    this.db.get("SELECT id FROM users WHERE email = ?", [e], (err, user) => {
        this.db.run("INSERT INTO enrollments ...", [...], function(err) {
            self.db.run("INSERT INTO payments ...", [...], function(err) {
                self.db.run("INSERT INTO audit_logs ...", [...], (err) => {
                    res.status(200).json({ msg: "Sucesso" });
                });
            });
        });
    });
});
```

Não há separação em Router, Service ou Repository, e o padrão inviabiliza testes unitários do fluxo de checkout.

**Ausência de transação no fluxo de checkout.** As inserções em `enrollments`, `payments` e `audit_logs` são feitas em callbacks sequenciais, sem `BEGIN/COMMIT/ROLLBACK`. Se um callback intermediário falhar, o banco fica em estado inconsistente — matrícula sem pagamento ou pagamento sem log de auditoria — sem mecanismo automático de reconciliação.

### MEDIUM

**N+1 queries no relatório financeiro.** Para cada curso, consulta as matrículas; para cada matrícula, faz duas queries adicionais (usuário e pagamento). O fluxo controla a finalização da resposta com contadores manuais, padrão frágil e propenso a bugs em concorrência.

```js
courses.forEach(c => {
    this.db.all("SELECT * FROM enrollments WHERE course_id = ?", [c.id], (err, enrollments) => {
        enrollments.forEach(enr => {
            this.db.get("SELECT name, email FROM users WHERE id = ?", [enr.user_id], (err, user) => {
                this.db.get("SELECT amount, status FROM payments WHERE enrollment_id = ?", [enr.id], (err, payment) => {
                    // agregação + decremento de contadores
                });
            });
        });
    });
});
```

A solução idiomática seria um único `JOIN` com agregação por curso.

**Contrato de API com campos abreviados e validação pobre.** Os nomes no body do checkout (`usr`, `eml`, `pwd`, `c_id`, `card`) não são autoexplicativos, não há validação de formato de email, força de senha ou validade do cartão. A senha sequer é obrigatória — quando ausente cai no default `"123456"`.

```js
let u = req.body.usr;
let e = req.body.eml;
let p = req.body.pwd;
let cid = req.body.c_id;
let cc = req.body.card;

if (!u || !e || !cid || !cc) return res.status(400).send("Bad Request");
```

**Estado global mutável compartilhado entre requisições.** `globalCache` e `totalRevenue` são variáveis de módulo exportadas pelo `utils.js`. Não há invalidação, TTL ou limite de memória; `logAndCache` apenas acumula chaves no objeto, caracterizando um memory leak previsível em produção e impedindo isolamento em testes.

### LOW

**`console.log` como logger, inclusive de PII.** Não há logger estruturado (winston/pino). O checkout loga o número do cartão e a chave do gateway em `stdout`, sem níveis, sem rotação e sem redação de dados sensíveis.

**Uso de `let` em variáveis nunca reatribuídas.** O padrão JS moderno é `const` por padrão, `let` apenas quando há reatribuição. Nos handlers praticamente todas as locais são `let` mesmo quando são lidas uma única vez, o que dificulta raciocinar sobre mutabilidade.

```js
let u = req.body.usr;    // nunca reatribuída
let enrId = this.lastID; // nunca reatribuída
```

**Tratamento de erros HTTP não padronizado.** Cada branch devolve uma string ad-hoc (`"Erro DB"`, `"Erro Matrícula"`, `"Erro Pagamento"`), misturando `res.send` com `res.json`, sem formato consistente (`{code, message}`). O cliente não tem como tratar erros programaticamente e o operacional depende de busca em log livre.

