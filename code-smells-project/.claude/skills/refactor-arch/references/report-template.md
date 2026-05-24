# Report Template — Fase 2

Formato exato do relatório de auditoria. Renderizar em markdown no terminal, na ordem descrita.

## Estrutura obrigatória

```
================================
PHASE 2: ARCHITECTURE AUDIT REPORT
================================

## Summary
- Total findings: <N>
- CRITICAL: <n>   HIGH: <n>   MEDIUM: <n>   LOW: <n>
- Files affected: <n>

## Findings

### [CRITICAL] <nome-do-anti-pattern>
- **Location:** <arquivo>:<linha-início>-<linha-fim>
- **Evidence:**
  ```<linguagem>
  <trecho curto e relevante do código>
  ```
- **Impact:** <uma frase sobre risco concreto — vazamento, CVE, corrupção de dados, perda financeira>
- **Recommendation:** <qual transformação do playbook aplicar>

### [HIGH] <nome-do-anti-pattern>
- **Location:** <arquivo>:<linha-início>-<linha-fim> (+ <N> outras ocorrências)
- **Evidence:**
  ```<linguagem>
  <trecho>
  ```
- **Impact:** ...
- **Recommendation:** ...

(... demais findings, ordem CRITICAL → HIGH → MEDIUM → LOW ...)

================================
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
================================
```

## Regras de formatação

- **Severidade em caixa alta e entre colchetes** no cabeçalho de cada finding: `### [CRITICAL] SQL Injection`.
- **Um finding por anti-pattern, não por ocorrência.** Se o mesmo anti-pattern aparece em 8 lugares, agrupar em um único finding e listar as localizações na linha `Location`.
- **Trechos de código curtos** — 3 a 8 linhas. Evidência deve deixar óbvia a razão do finding; se precisar de mais contexto, referenciar o arquivo.
- **Impact em uma frase.** Não descrever o anti-pattern de novo; descrever a consequência real (ex.: "qualquer cliente pode extrair o hash de senha de qualquer usuário autenticado").
- **Recommendation aponta para o playbook.** Nomear a transformação, não reexplicá-la (ex.: "Aplicar transformação *Replace Raw SQL with Parameterized Query*").
- **Ordem global:** CRITICAL primeiro, depois HIGH, MEDIUM, LOW. Dentro da mesma severidade, ordem livre (preferir por arquivo).

## Campos

| Campo | Obrigatório | Conteúdo |
|---|---|---|
| Location | sim | Caminho relativo à raiz + faixa de linhas. Múltiplas ocorrências em `(+ N outras ocorrências)` |
| Evidence | sim | Trecho de código em bloco com linguagem correta |
| Impact | sim | Uma frase sobre consequência |
| Recommendation | sim | Nome da transformação do playbook |

## Mínimos

- Mínimo **5 findings** no relatório.
- Mínimo **1 CRITICAL ou HIGH** (se não houver, reinspecionar — provavelmente algo passou).
- Mínimo **2 MEDIUM**.
- Mínimo **2 LOW**.

## Exemplo de finding completo

```
### [CRITICAL] SQL Injection via string concatenation
- **Location:** models.py:42-58 (+ 4 outras ocorrências em models.py)
- **Evidence:**
  ```python
  def buscar_produto(nome):
      query = "SELECT * FROM produtos WHERE nome = '" + nome + "'"
      return db.execute(query).fetchall()
  ```
- **Impact:** Qualquer cliente consegue ler/alterar o banco inteiro passando um payload como `' OR 1=1 --` no parâmetro `nome`.
- **Recommendation:** Aplicar *Replace Raw SQL with Parameterized Query* (playbook §1).
```

## Linha final obrigatória

O relatório deve terminar **exatamente** com:

```
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

Sem essa linha, a Fase 3 não pode ser iniciada.
