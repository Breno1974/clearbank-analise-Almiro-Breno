# ClearBank · Análise financeira com Python

O [notebook executado](desafio-final.ipynb) analisa um histórico fictício de transações de clientes da ClearBank. A solução principal usa a biblioteca padrão do Python para ler o CSV, descartar registros inválidos, calcular sete indicadores mensais e listar operações acima de R$ 10.000,00.

## O que os dados mostram

De janeiro a junho de 2026, os créditos superaram os débitos em **R$ 15.957,75**. Das 29 linhas do [CSV de exemplo](transacoes.csv), 24 passaram pela validação e cinco foram descartadas.

![Gráfico de saldo mensal de janeiro a junho de 2026. Fevereiro teve o maior saldo e maio teve o menor.](grafico.png)

Fevereiro teve o maior saldo, com **R$ 12.691,65**. O crédito de R$ 12.500,00 do cliente CLI003 respondeu por quase todo esse resultado. Os débitos superaram os créditos em março e maio.

| Data | ID | Cliente | Operação sinalizada | Valor |
|---|---:|---|---|---:|
| 04/02/2026 | 6 | CLI003 | Crédito | R$ 12.500,00 |
| 09/05/2026 | 21 | CLI003 | Débito | R$ 11.200,50 |

O alerta indica uma operação para revisão. A transação de março de exatamente R$ 10.000,00 fica fora da lista porque o critério exige valor acima do limite.

## Como executar

### Google Colab

1. Baixe o projeto e extraia os arquivos. Abra o [Colab](https://colab.research.google.com/) e carregue `desafio-final.ipynb`.
2. No painel **Arquivos**, envie `transacoes.csv` e `analise_pandas.py` para o diretório de execução.
3. Selecione **Ambiente de execução → Executar tudo**. Ao terminar, salve o notebook com as saídas e baixe os arquivos gerados antes de encerrar a sessão.

### Jupyter local

Use Python 3.10 ou superior. Na pasta do projeto, execute os comandos abaixo no ambiente Python de sua preferência.

```bash
python -m pip install -r requirements.txt
python -m notebook desafio-final.ipynb
```

Execute todas as células na ordem e salve o notebook. As seis primeiras células de código fazem a análise principal. As duas últimas conferem os cálculos com pandas e geram o gráfico com matplotlib.

Para repetir somente a conferência após gerar o JSON, execute `python analise_pandas.py`. O script lê o CSV com `pd.read_csv`, agrupa os dados por mês com `groupby` e compara as contagens e os sete indicadores de cada mês com o relatório salvo.

## Regras de processamento

- O CSV usa UTF-8, vírgula como separador e ponto decimal. O cabeçalho é `id,data,cliente_id,tipo,valor,descricao,categoria`.
- Cada linha precisa de ID inteiro composto por algarismos, cliente preenchido, data existente no formato `AAAA-MM-DD`, tipo `credito` ou `debito` e valor numérico finito e positivo. Em IDs repetidos, vale a primeira ocorrência válida.
- A soma usa centavos inteiros. Frações de centavo são arredondadas para o centavo mais próximo, com empate para cima. O mínimo aceito após arredondamento é R$ 0,01.
- O saldo é a diferença entre créditos e débitos. A média divide a soma dos valores movimentados pela quantidade de operações. O maior e o menor valor consideram ambos os tipos.
- Os dias decorridos desde a primeira e a última transação dependem da data de execução. A duração do período depende apenas das datas do CSV.

## Saídas

| Local | Conteúdo |
|---|---|
| [Notebook](desafio-final.ipynb) | Testes, contagens, período, indicadores mensais, alertas, comparação e gráfico |
| [relatorio.json](relatorio.json) | Data de geração, totais, resumo mensal, período e transações sinalizadas |
| [grafico.png](grafico.png) | Saldo mensal em reais |

O arquivo de exemplo contém cinco erros intencionais para testar a limpeza dos dados. São um valor não numérico, um cliente ausente, uma data inexistente, um tipo desconhecido e um ID inválido. Os testes das células também cobrem duplicatas, limites, valores negativos e meses sem dados.
