"""
Aplicação Flask para SaaS de consultas em linguagem natural ao banco de dados.
Permite consultas financeiras através de um endpoint REST.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from database import Database
from query_processor import QueryProcessor
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Inicializar aplicação Flask
app = Flask(__name__)
CORS(app)  # Permitir CORS para acesso de diferentes origens

# Inicializar componentes
db = Database()
processor = QueryProcessor()


@app.route('/')
def home():
    """Rota principal com informações da API."""
    return jsonify({
        'name': 'AI Financial Query SaaS',
        'version': '1.0.0',
        'description': 'Consulte dados financeiros usando linguagem natural',
        'endpoints': {
            'POST /query': 'Enviar uma pergunta em linguagem natural',
            'GET /stats': 'Obter estatísticas do banco de dados',
            'GET /categories': 'Listar categorias disponíveis'
        },
        'example_questions': [
            'Qual o total de despesas no último mês?',
            'Quanto gastamos com Marketing esta semana?',
            'Qual a média de receitas nos últimos 30 dias?',
            'Total de vendas hoje',
            'Quantidade de despesas com Tecnologia no último trimestre'
        ]
    })


@app.route('/query', methods=['POST'])
def query():
    """
    Endpoint principal para processar perguntas em linguagem natural.

    Espera JSON:
    {
        "question": "Qual o total de despesas no último mês?"
    }

    Retorna JSON:
    {
        "question": "pergunta original",
        "sql_query": "query SQL gerada",
        "explanation": "explicação da query",
        "result": resultado da consulta,
        "success": true/false
    }
    """
    try:
        # Validar request
        if not request.json:
            return jsonify({
                'success': False,
                'error': 'Request deve conter JSON'
            }), 400

        question = request.json.get('question', '').strip()

        if not question:
            return jsonify({
                'success': False,
                'error': 'Campo "question" é obrigatório'
            }), 400

        logger.info(f'Pergunta recebida: {question}')

        # Processar pergunta e gerar SQL
        query_result = processor.process(question)

        if query_result.get('error'):
            return jsonify({
                'success': False,
                'question': question,
                'error': query_result['explanation']
            }), 400

        sql_query = query_result['query']
        explanation = query_result['explanation']

        logger.info(f'Query SQL gerada: {sql_query}')

        # Executar query no banco de dados
        try:
            result = db.execute_query(sql_query)
            logger.info(f'Query executada com sucesso. Resultado: {result}')

            return jsonify({
                'success': True,
                'question': question,
                'sql_query': sql_query,
                'explanation': explanation,
                'result': result
            })

        except Exception as db_error:
            logger.error(f'Erro ao executar query: {str(db_error)}')
            return jsonify({
                'success': False,
                'question': question,
                'sql_query': sql_query,
                'error': f'Erro ao executar query: {str(db_error)}'
            }), 500

    except Exception as e:
        logger.error(f'Erro no processamento: {str(e)}')
        return jsonify({
            'success': False,
            'error': f'Erro interno: {str(e)}'
        }), 500


@app.route('/stats', methods=['GET'])
def stats():
    """Retorna estatísticas gerais do banco de dados."""
    try:
        stats_data = {}

        # Total de despesas
        despesas_result = db.execute_query('SELECT COUNT(*) as total, SUM(valor) as soma FROM despesas')
        stats_data['despesas'] = {
            'total_registros': despesas_result[0]['total'],
            'valor_total': despesas_result[0]['soma']
        }

        # Total de receitas
        receitas_result = db.execute_query('SELECT COUNT(*) as total, SUM(valor) as soma FROM receitas')
        stats_data['receitas'] = {
            'total_registros': receitas_result[0]['total'],
            'valor_total': receitas_result[0]['soma']
        }

        # Balanço
        stats_data['balanco'] = {
            'lucro': stats_data['receitas']['valor_total'] - stats_data['despesas']['valor_total']
        }

        return jsonify({
            'success': True,
            'stats': stats_data
        })

    except Exception as e:
        logger.error(f'Erro ao obter estatísticas: {str(e)}')
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/categories', methods=['GET'])
def categories():
    """Retorna as categorias disponíveis."""
    try:
        # Categorias de despesas
        despesas_categories = db.execute_query(
            'SELECT DISTINCT categoria FROM despesas ORDER BY categoria'
        )

        # Categorias de receitas
        receitas_categories = db.execute_query(
            'SELECT DISTINCT categoria FROM receitas ORDER BY categoria'
        )

        return jsonify({
            'success': True,
            'categories': {
                'despesas': [row['categoria'] for row in despesas_categories],
                'receitas': [row['categoria'] for row in receitas_categories]
            }
        })

    except Exception as e:
        logger.error(f'Erro ao obter categorias: {str(e)}')
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.errorhandler(404)
def not_found(error):
    """Handler para rotas não encontradas."""
    return jsonify({
        'success': False,
        'error': 'Endpoint não encontrado'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handler para erros internos."""
    return jsonify({
        'success': False,
        'error': 'Erro interno do servidor'
    }), 500


def init_app():
    """Inicializa o banco de dados antes de iniciar a aplicação."""
    logger.info('Inicializando banco de dados...')
    db.init_db()
    logger.info('Banco de dados pronto!')


if __name__ == '__main__':
    # Inicializar banco de dados
    init_app()

    # Iniciar servidor Flask
    logger.info('Iniciando servidor Flask...')
    app.run(host='0.0.0.0', port=5000, debug=True)
