# Evaluation report

Exact-match cases: **16/24**.

Synthetic diagnostic set; not a representative benchmark or an estimate of real-world accuracy.
Expected results were specified before execution. Null means abstain and request clarification.
All non-null fields must match exactly; exceptions count as failures.

| Group | Exact matches |
|---|---|
| abstention | 3/3 |
| challenge | 1/9 |
| supported | 12/12 |

| Case | Text | Expected | Actual | Result |
|---|---|---|---|---|
| expense_basic | "gastei 80 merc" | {"name": "expense", "amount": "80", "desc": "mercado"} | {"name": "expense", "amount": "80", "desc": "mercado"} | PASS |
| expense_comma | "Gastei 50,25 no mercado" | {"name": "expense", "amount": "50.25", "desc": "no mercado"} | {"name": "expense", "amount": "50.25", "desc": "no mercado"} | PASS |
| expense_last | "comprei livro 25" | {"name": "expense", "amount": "25", "desc": "livro"} | {"name": "expense", "amount": "25", "desc": "livro"} | PASS |
| income_basic | "entrou 1000 pix" | {"name": "income", "amount": "1000", "desc": "pix"} | {"name": "income", "amount": "1000", "desc": "pix"} | PASS |
| income_short | "recebi 500" | {"name": "income", "amount": "500"} | {"name": "income", "amount": "500"} | PASS |
| installments | "gastei 300 em 3x mercado" | {"name": "add_installments", "amount_total": "300", "installments": "3", "desc": "mercado"} | {"name": "add_installments", "desc": "mercado", "amount_total": "300", "installments": "3"} | PASS |
| recurring | "todo mês aluguel 1200 no dia 1" | {"name": "add_recurring_payment", "amount": "1200", "day": "1", "desc": "aluguel", "periodo": "mensal"} | {"name": "add_recurring_payment", "amount": "1200", "desc": "aluguel", "periodo": "mensal", "day": "1"} | PASS |
| recurring_explicit | "pagamento recorrente de 150 todo dia 10" | {"name": "add_recurring_payment", "amount": "150", "day": "10", "periodo": "mensal"} | {"name": "add_recurring_payment", "amount": "150", "periodo": "mensal", "day": "10"} | PASS |
| balance_day | "qual meu saldo hoje" | {"name": "get_balance", "escopo": "dia"} | {"name": "get_balance", "escopo": "dia"} | PASS |
| balance_week | "saldo da semana" | {"name": "get_balance", "escopo": "semana"} | {"name": "get_balance", "escopo": "semana"} | PASS |
| balance_all | "saldo total" | {"name": "get_balance", "escopo": "tudo"} | {"name": "get_balance", "escopo": "tudo"} | PASS |
| spaces | "  gastei   80   merc  " | {"name": "expense", "amount": "80", "desc": "mercado"} | {"name": "expense", "amount": "80", "desc": "mercado"} | PASS |
| empty | "" | null | null | PASS |
| unknown | "olá mundo" | null | null | PASS |
| unrelated | "qual a previsão do tempo" | null | null | PASS |
| negation | "não gastei 80 mercado" | null | {"name": "expense", "amount": "80", "desc": "mercado"} | FAIL |
| hypothetical | "se eu gastei 80 mercado" | null | {"name": "expense", "amount": "80", "desc": "mercado"} | FAIL |
| two_intents | "gastei 80 mercado e recebi 50 pix" | null | {"name": "income", "amount": "50", "desc": "pix"} | FAIL |
| dot_decimal | "gastei 50.25 mercado" | {"name": "expense", "amount": "50.25", "desc": "mercado"} | {"name": "expense", "amount": "5025", "desc": "mercado"} | FAIL |
| thousands | "gastei 1.234,56 mercado" | {"name": "expense", "amount": "1234.56", "desc": "mercado"} | {"name": "expense", "amount": "123"} | FAIL |
| invalid_day | "pagamento recorrente de 150 todo dia 40" | null | {"name": "add_recurring_payment", "amount": "150", "periodo": "mensal", "day": "40"} | FAIL |
| zero_installments | "gastei 300 em 0x mercado" | null | {"name": "add_installments", "desc": "mercado", "amount_total": "300", "installments": "0"} | FAIL |
| negative_amount | "gastei -50 mercado" | null | null | PASS |
| currency_prefix | "gastei R$ 80 mercado" | {"name": "expense", "amount": "80", "desc": "mercado"} | null | FAIL |
