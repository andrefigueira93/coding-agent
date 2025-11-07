"""
Processador de linguagem natural para converter perguntas em queries SQL.
Utiliza correspondência de palavras-chave para gerar consultas apropriadas.
"""

import re
from datetime import datetime, timedelta


class QueryProcessor:
    def __init__(self):
        """Inicializa o processador de queries."""
        self.keywords = {
            'despesas': 'despesas',
            'despesa': 'despesas',
            'gastos': 'despesas',
            'gasto': 'despesas',
            'gastamos': 'despesas',
            'gastar': 'despesas',
            'custos': 'despesas',
            'custo': 'despesas',
            'pagamos': 'despesas',
            'pagar': 'despesas',
            'pagamento': 'despesas',
            'receitas': 'receitas',
            'receita': 'receitas',
            'vendas': 'receitas',
            'venda': 'receitas',
            'faturamento': 'receitas',
            'ganhos': 'receitas',
            'recebemos': 'receitas',
            'receber': 'receitas',
        }

        self.aggregations = {
            'total': 'SUM',
            'soma': 'SUM',
            'somar': 'SUM',
            'média': 'AVG',
            'media': 'AVG',
            'médio': 'AVG',
            'medio': 'AVG',
            'máximo': 'MAX',
            'maximo': 'MAX',
            'maior': 'MAX',
            'mínimo': 'MIN',
            'minimo': 'MIN',
            'menor': 'MIN',
            'quantidade': 'COUNT',
            'contar': 'COUNT',
            'número': 'COUNT',
            'numero': 'COUNT',
        }

        self.time_periods = {
            'hoje': 0,
            'ontem': 1,
            'semana': 7,
            'mês': 30,
            'mes': 30,
            'trimestre': 90,
            'semestre': 180,
            'ano': 365,
        }

        self.categories = {
            'despesas': ['Salários', 'Aluguel', 'Marketing', 'Tecnologia', 'Escritório', 'Transporte'],
            'receitas': ['Vendas', 'Serviços', 'Consultoria', 'Assinaturas', 'Licenças']
        }

    def process(self, question):
        """
        Processa uma pergunta em linguagem natural e retorna uma query SQL.

        Args:
            question (str): Pergunta do usuário

        Returns:
            dict: Dicionário com 'query' (SQL) e 'explanation' (explicação)
        """
        question_lower = question.lower()

        # Detectar tipo de tabela (despesas ou receitas)
        table = self._detect_table(question_lower)
        if not table:
            return {
                'query': None,
                'explanation': 'Não foi possível identificar se a pergunta é sobre despesas ou receitas.',
                'error': True
            }

        # Detectar tipo de agregação
        aggregation = self._detect_aggregation(question_lower)

        # Detectar período de tempo
        date_filter = self._detect_time_period(question_lower)

        # Detectar categoria específica
        category = self._detect_category(question_lower, table)

        # Construir query SQL
        query = self._build_query(table, aggregation, date_filter, category)

        # Gerar explicação
        explanation = self._generate_explanation(table, aggregation, date_filter, category)

        return {
            'query': query,
            'explanation': explanation,
            'error': False
        }

    def _detect_table(self, question):
        """Detecta se a pergunta é sobre despesas ou receitas."""
        for keyword, table in self.keywords.items():
            if keyword in question:
                return table
        return None

    def _detect_aggregation(self, question):
        """Detecta o tipo de agregação (SUM, AVG, MAX, MIN, COUNT)."""
        for keyword, agg_type in self.aggregations.items():
            if keyword in question:
                return agg_type
        return 'SUM'  # Default: soma

    def _detect_time_period(self, question):
        """Detecta o período de tempo mencionado na pergunta."""
        for period, days in self.time_periods.items():
            if period in question:
                date = datetime.now() - timedelta(days=days)
                return date.strftime('%Y-%m-%d')

        # Procurar por "último X dias/meses"
        match_days = re.search(r'últimos?\s+(\d+)\s+dias?', question)
        if match_days:
            days = int(match_days.group(1))
            date = datetime.now() - timedelta(days=days)
            return date.strftime('%Y-%m-%d')

        match_months = re.search(r'últimos?\s+(\d+)\s+m[eê]s(?:es)?', question)
        if match_months:
            months = int(match_months.group(1))
            date = datetime.now() - timedelta(days=months * 30)
            return date.strftime('%Y-%m-%d')

        return None

    def _detect_category(self, question, table):
        """Detecta se há menção a uma categoria específica."""
        if table not in self.categories:
            return None

        for category in self.categories[table]:
            if category.lower() in question:
                return category

        return None

    def _build_query(self, table, aggregation, date_filter, category):
        """Constrói a query SQL baseada nos parâmetros detectados."""
        if aggregation == 'COUNT':
            select_clause = f'SELECT COUNT(*) as total'
        else:
            select_clause = f'SELECT {aggregation}(valor) as total'

        from_clause = f'FROM {table}'

        where_clauses = []
        if date_filter:
            where_clauses.append(f"data >= '{date_filter}'")
        if category:
            where_clauses.append(f"categoria = '{category}'")

        if where_clauses:
            where_clause = 'WHERE ' + ' AND '.join(where_clauses)
        else:
            where_clause = ''

        query = f'{select_clause} {from_clause} {where_clause}'.strip()
        return query

    def _generate_explanation(self, table, aggregation, date_filter, category):
        """Gera uma explicação legível da query."""
        agg_map = {
            'SUM': 'total',
            'AVG': 'média',
            'MAX': 'máximo',
            'MIN': 'mínimo',
            'COUNT': 'quantidade'
        }

        explanation_parts = [f'Calculando {agg_map.get(aggregation, "total")} de {table}']

        if category:
            explanation_parts.append(f'na categoria "{category}"')

        if date_filter:
            explanation_parts.append(f'a partir de {date_filter}')

        return ' '.join(explanation_parts) + '.'


if __name__ == '__main__':
    # Testes
    processor = QueryProcessor()

    test_questions = [
        "Qual o total de despesas no último mês?",
        "Quanto gastamos com Marketing esta semana?",
        "Qual a média de receitas nos últimos 30 dias?",
        "Total de vendas hoje",
        "Quantidade de despesas com Tecnologia no último trimestre"
    ]

    print("Testando processador de queries:\n")
    for question in test_questions:
        result = processor.process(question)
        print(f"Pergunta: {question}")
        print(f"Query: {result['query']}")
        print(f"Explicação: {result['explanation']}\n")
