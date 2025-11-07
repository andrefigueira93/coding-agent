"""
Módulo de gerenciamento do banco de dados SQLite.
Cria e popula tabelas de despesas e receitas com dados de exemplo.
"""

import sqlite3
from datetime import datetime, timedelta
import random


class Database:
    def __init__(self, db_name="financeiro.db"):
        """Inicializa conexão com o banco de dados."""
        self.db_name = db_name
        self.conn = None

    def connect(self):
        """Estabelece conexão com o banco de dados."""
        self.conn = sqlite3.connect(self.db_name)
        self.conn.row_factory = sqlite3.Row
        return self.conn

    def close(self):
        """Fecha conexão com o banco de dados."""
        if self.conn:
            self.conn.close()

    def init_db(self):
        """Cria as tabelas e popula com dados de exemplo."""
        conn = self.connect()
        cursor = conn.cursor()

        # Criar tabela de despesas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS despesas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                descricao TEXT NOT NULL,
                valor REAL NOT NULL,
                categoria TEXT NOT NULL,
                data DATE NOT NULL
            )
        ''')

        # Criar tabela de receitas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS receitas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                descricao TEXT NOT NULL,
                valor REAL NOT NULL,
                categoria TEXT NOT NULL,
                data DATE NOT NULL
            )
        ''')

        # Verificar se já existem dados
        cursor.execute('SELECT COUNT(*) as count FROM despesas')
        despesas_count = cursor.fetchone()['count']

        cursor.execute('SELECT COUNT(*) as count FROM receitas')
        receitas_count = cursor.fetchone()['count']

        # Popular com dados de exemplo se estiver vazio
        if despesas_count == 0:
            self._populate_despesas(cursor)

        if receitas_count == 0:
            self._populate_receitas(cursor)

        conn.commit()
        self.close()
        print("✓ Banco de dados inicializado com sucesso!")

    def _populate_despesas(self, cursor):
        """Popula tabela de despesas com dados de exemplo."""
        categorias_despesas = ['Salários', 'Aluguel', 'Marketing', 'Tecnologia', 'Escritório', 'Transporte']

        # Gerar despesas dos últimos 6 meses
        hoje = datetime.now()
        despesas = []

        for i in range(180):  # 6 meses
            data = hoje - timedelta(days=i)
            # 3-5 despesas por dia
            for _ in range(random.randint(3, 5)):
                categoria = random.choice(categorias_despesas)
                valor = round(random.uniform(100, 5000), 2)
                descricao = f'{categoria} - {data.strftime("%d/%m/%Y")}'
                despesas.append((descricao, valor, categoria, data.strftime('%Y-%m-%d')))

        cursor.executemany(
            'INSERT INTO despesas (descricao, valor, categoria, data) VALUES (?, ?, ?, ?)',
            despesas
        )
        print(f"  → {len(despesas)} despesas inseridas")

    def _populate_receitas(self, cursor):
        """Popula tabela de receitas com dados de exemplo."""
        categorias_receitas = ['Vendas', 'Serviços', 'Consultoria', 'Assinaturas', 'Licenças']

        # Gerar receitas dos últimos 6 meses
        hoje = datetime.now()
        receitas = []

        for i in range(180):  # 6 meses
            data = hoje - timedelta(days=i)
            # 2-4 receitas por dia
            for _ in range(random.randint(2, 4)):
                categoria = random.choice(categorias_receitas)
                valor = round(random.uniform(500, 10000), 2)
                descricao = f'{categoria} - {data.strftime("%d/%m/%Y")}'
                receitas.append((descricao, valor, categoria, data.strftime('%Y-%m-%d')))

        cursor.executemany(
            'INSERT INTO receitas (descricao, valor, categoria, data) VALUES (?, ?, ?, ?)',
            receitas
        )
        print(f"  → {len(receitas)} receitas inseridas")

    def execute_query(self, query, params=()):
        """Executa uma consulta SQL e retorna os resultados."""
        conn = self.connect()
        cursor = conn.cursor()

        try:
            cursor.execute(query, params)

            # Se for SELECT, retornar resultados
            if query.strip().upper().startswith('SELECT'):
                rows = cursor.fetchall()
                # Converter Row objects para dicionários
                results = [dict(row) for row in rows]
                self.close()
                return results
            else:
                # Para INSERT, UPDATE, DELETE
                conn.commit()
                self.close()
                return {"affected_rows": cursor.rowcount}

        except Exception as e:
            self.close()
            raise e


if __name__ == '__main__':
    # Inicializar banco de dados se executado diretamente
    db = Database()
    db.init_db()
