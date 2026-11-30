# Análise de erros e feedback

O baseline obteve 16 correspondências exatas em 24 exemplos sintéticos. Foram preservados os resultados incorretos para permitir inspeção e reprodução.

| Falha | Evidência | Feedback acionável | Critério de aceitação sugerido |
|---|---|---|---|
| Negação | "não gastei 80 mercado" é classificado como despesa | Detectar negação antes de produzir intenção | Abster-se e solicitar esclarecimento |
| Hipótese | "se eu gastei 80 mercado" é tratado como fato | Separar contexto hipotético de declaração | Não registrar uma operação |
| Múltiplas intenções | Uma frase com despesa e receita retorna apenas receita | Detectar ambiguidade ou produzir uma lista explícita | Não descartar silenciosamente parte da frase |
| Decimal com ponto | 50.25 vira 5025 | Definir normalização monetária por formato | Preservar o valor 50.25 |
| Separador de milhar | 1.234,56 vira 123 | Validar a expressão numérica inteira | Retornar 1234.56 |
| Dia inválido | Dia 40 é aceito | Validar limites de calendário | Rejeitar ou pedir correção |
| Parcelamento inválido | Zero parcelas é aceito | Validar número positivo de parcelas | Rejeitar zero parcelas |
| Símbolo de moeda | "R$ 80" não é reconhecido | Tratar prefixos de moeda explicitamente | Reconhecer a intenção sem perder o valor |

## Prioridade de melhoria

1. Evitar transformar negações, hipóteses e ambiguidades em ações.
2. Corrigir interpretação de valores.
3. Validar dias e parcelas.
4. Expandir cobertura linguística com novos exemplos independentes.

## Como ampliar a avaliação

Manter um conjunto separado de novos exemplos para evitar ajustar o parser apenas aos 24 casos existentes. Incluir variações regionais, acentos, erros de digitação e múltiplas intenções. Relatar métricas por categoria, erros e abstenções.

Os rótulos deste conjunto foram definidos para a demonstração com assistência de IA. Não houve estudo com usuários, anotação independente ou comparação entre avaliadores.
