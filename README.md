# AI Financial Query SaaS

Um micro SaaS de IA que permite consultar e analisar dados financeiros usando linguagem natural. O sistema converte perguntas em português para queries SQL e retorna os resultados de forma estruturada.

## Funcionalidades

- Consultas em linguagem natural ao banco de dados financeiro
- Processamento automático de perguntas para queries SQL
- Banco de dados SQLite com dados de exemplo (despesas e receitas)
- API REST com Flask
- Suporte a agregações (soma, média, máximo, mínimo, contagem)
- Filtragem por período temporal (hoje, semana, mês, trimestre, etc.)
- Filtragem por categorias

## Estrutura do Projeto

```
.
├── app.py                  # Aplicação Flask principal
├── database.py            # Gerenciamento do banco de dados SQLite
├── query_processor.py     # Processador de linguagem natural
├── requirements.txt       # Dependências Python
└── README.md             # Este arquivo
```

## Requisitos

- Python 3.8+
- pip

## Instalação

### 1. Clone o repositório

```bash
git clone <url-do-repositorio>
cd coding-agent
```

### 2. Crie um ambiente virtual (recomendado)

```bash
python -m venv venv
```

### 3. Ative o ambiente virtual

**Linux/Mac:**
```bash
source venv/bin/activate
```

**Windows:**
```bash
venv\Scripts\activate
```

### 4. Instale as dependências

```bash
pip install -r requirements.txt
```

## Configuração e Execução

### 1. Inicialize o banco de dados

O banco de dados será criado automaticamente na primeira execução, mas você pode inicializá-lo manualmente:

```bash
python database.py
```

Isso criará um arquivo `financeiro.db` com:
- Tabela de despesas com ~600+ registros de exemplo
- Tabela de receitas com ~540+ registros de exemplo
- Dados dos últimos 6 meses

### 2. Inicie o servidor

```bash
python app.py
```

O servidor estará disponível em `http://localhost:5000`

## Uso da API

### Endpoint Principal: POST /query

Envie uma pergunta em linguagem natural para obter dados financeiros.

**Request:**
```bash
curl -X POST http://localhost:5000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "Qual o total de despesas no último mês?"}'
```

**Response:**
```json
{
  "success": true,
  "question": "Qual o total de despesas no último mês?",
  "sql_query": "SELECT SUM(valor) as total FROM despesas WHERE data >= '2025-10-07'",
  "explanation": "Calculando total de despesas a partir de 2025-10-07.",
  "result": [
    {
      "total": 145678.90
    }
  ]
}
```

### Outros Endpoints

#### GET /

Informações da API e exemplos de perguntas.

```bash
curl http://localhost:5000/
```

#### GET /stats

Estatísticas gerais do banco de dados.

```bash
curl http://localhost:5000/stats
```

**Response:**
```json
{
  "success": true,
  "stats": {
    "despesas": {
      "total_registros": 600,
      "valor_total": 850000.00
    },
    "receitas": {
      "total_registros": 540,
      "valor_total": 1500000.00
    },
    "balanco": {
      "lucro": 650000.00
    }
  }
}
```

#### GET /categories

Lista todas as categorias disponíveis.

```bash
curl http://localhost:5000/categories
```

**Response:**
```json
{
  "success": true,
  "categories": {
    "despesas": ["Aluguel", "Escritório", "Marketing", "Salários", "Tecnologia", "Transporte"],
    "receitas": ["Assinaturas", "Consultoria", "Licenças", "Serviços", "Vendas"]
  }
}
```

## Exemplos de Perguntas

O sistema reconhece diversos tipos de perguntas em português:

### Consultas de Despesas

```bash
# Total de despesas
curl -X POST http://localhost:5000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "Qual o total de despesas no último mês?"}'

# Média de despesas
curl -X POST http://localhost:5000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "Qual a média de gastos esta semana?"}'

# Despesas por categoria
curl -X POST http://localhost:5000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "Quanto gastamos com Marketing nos últimos 30 dias?"}'
```

### Consultas de Receitas

```bash
# Total de receitas
curl -X POST http://localhost:5000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "Total de receitas hoje"}'

# Média de vendas
curl -X POST http://localhost:5000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "Qual a média de vendas no último trimestre?"}'

# Quantidade de receitas
curl -X POST http://localhost:5000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "Quantas receitas tivemos no último ano?"}'
```

## Palavras-chave Reconhecidas

### Tipos de Dados
- **Despesas:** despesas, despesa, gastos, gasto, custos, custo
- **Receitas:** receitas, receita, vendas, venda, faturamento, ganhos

### Agregações
- **Soma:** total, soma, somar
- **Média:** média, media, médio, medio
- **Máximo:** máximo, maximo, maior
- **Mínimo:** mínimo, minimo, menor
- **Contagem:** quantidade, contar, número, numero

### Períodos Temporais
- **hoje:** hoje (0 dias)
- **ontem:** ontem (1 dia)
- **semana:** semana (7 dias)
- **mês:** mês, mes (30 dias)
- **trimestre:** trimestre (90 dias)
- **semestre:** semestre (180 dias)
- **ano:** ano (365 dias)
- **últimos X dias:** "últimos 15 dias"
- **últimos X meses:** "últimos 3 meses"

### Categorias

**Despesas:**
- Salários
- Aluguel
- Marketing
- Tecnologia
- Escritório
- Transporte

**Receitas:**
- Vendas
- Serviços
- Consultoria
- Assinaturas
- Licenças

## Arquitetura

### database.py
Gerencia a conexão com SQLite e fornece métodos para:
- Criar e inicializar tabelas
- Popular banco com dados de exemplo
- Executar queries SQL

### query_processor.py
Processa linguagem natural e converte para SQL:
- Detecta tipo de consulta (despesas/receitas)
- Identifica agregações (soma, média, etc.)
- Reconhece períodos temporais
- Identifica categorias específicas
- Gera queries SQL apropriadas

### app.py
Aplicação Flask que:
- Expõe endpoints REST
- Integra processador e banco de dados
- Retorna resultados em JSON
- Fornece logging e tratamento de erros

## Desenvolvimento

### Testar o processador de queries

```bash
python query_processor.py
```

### Reinicializar o banco de dados

Para limpar e recriar o banco com novos dados:

```bash
rm financeiro.db
python database.py
```

## Limitações Conhecidas

- Processamento baseado em palavras-chave (não usa ML/NLP avançado)
- Suporta apenas português
- Queries limitadas a SELECT com agregações simples
- Não suporta JOINs ou subconsultas complexas
- Categorias fixas (não dinâmicas)

## Melhorias Futuras

- [ ] Integração com modelos de IA (GPT, Claude) para NLP avançado
- [ ] Autenticação e autorização de usuários
- [ ] Interface web frontend
- [ ] Suporte a múltiplos idiomas
- [ ] Visualização de dados (gráficos)
- [ ] Exportação de relatórios (PDF, Excel)
- [ ] Cache de queries frequentes
- [ ] Suporte a queries mais complexas

## Licença

MIT

## Autor

Desenvolvido com Flask e Python
