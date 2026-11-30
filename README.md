# Prime Finance · NLU Evaluation Demo

**Portuguese intent parsing, reproducible evaluation and error analysis.**

Demonstração offline de interpretação de intenções em português, extraída do núcleo do Prime Finance e acompanhada de uma avaliação com dados sintéticos. O objetivo é tornar o comportamento verificável: entradas, respostas esperadas, resultados e limitações ficam visíveis.

> O interpretador usa expressões regulares. Não é um LLM nem um modelo treinado. Não executa pagamentos, não acessa contas e não precisa de chave de API.

## Executar em dois comandos

Requer Python 3.10 ou superior, sem instalação de dependências para os exemplos avaliados.

```bash
python -m unittest discover -s tests -v
python evaluate.py
```

O segundo comando gera [docs/evaluation.md](docs/evaluation.md).

## Resultado observado

| Grupo | Correspondências exatas |
|---|---:|
| Formatos suportados | 12/12 |
| Entradas vazias ou fora do escopo | 3/3 |
| Casos desafiadores | 1/9 |
| **Total** | **16/24** |

Esse conjunto pequeno e intencional é diagnóstico. Não representa a precisão do sistema em uso real. Os testes de software passam enquanto a avaliação expõe falhas conhecidas do interpretador.

## Exemplo

```python
from prime_finance.nlu import parse

result = parse("gastei 80 merc")
print(result.name, result.amount, result.desc)
# expense 80 mercado
```

## Como avaliar

Cada exemplo tem identificador, categoria, texto e resposta esperada. A comparação exige igualdade de todos os campos não nulos. Resposta esperada `null` significa que o sistema deveria se abster e pedir esclarecimento. Exceções são falhas.

- [Casos sintéticos](examples/cases.json)
- [Resultados completos](docs/evaluation.md)
- [Análise de erros e feedback](docs/error-analysis.md)
- [Cuidados de publicação](SECURITY.md)

## Estrutura

```text
prime_finance/nlu.py       Interpretador original baseado em regras
examples/cases.json       24 casos sintéticos rotulados
evaluate.py               Avaliação e geração do relatório
tests/                    Testes do avaliador e comportamentos básicos
docs/                     Resultados e análise
.github/workflows/        Verificação automática
```

## Escopo e limitações

A demonstração contém apenas o interpretador e a avaliação. Bot, banco de dados e configurações operacionais não fazem parte dela. O núcleo foi mantido como baseline para que seus erros possam ser inspecionados.

A interpretação de eventos com "hoje" depende da data local e não foi incluída na avaliação determinística. O código aceita `python-dateutil` opcionalmente para horários, mas os exemplos avaliados usam apenas a biblioteca padrão.

Uma aplicação real precisaria validar valores, datas, negações e múltiplas intenções e solicitar confirmação antes de qualquer ação.

## English summary

An offline, rule-based Portuguese intent parser with 24 synthetic labeled cases, exact-match evaluation and documented failure modes. No account access, financial transactions, API credentials or customer data. The evaluation is diagnostic, not a claim of production accuracy.
