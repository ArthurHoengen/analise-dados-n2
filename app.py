from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import json
from typing import List, Dict
import re

app = Flask(__name__)
CORS(app)

# Mapeamento de escolaridade para pontuação
ESCOLARIDADE_PONTOS = {
    'Técnico': 1,
    'Graduação': 2,
    'Especialização': 3,
    'Mestrado': 4,
    'Doutorado': 5
}

class AnalisadorPerfil:
    """Classe responsável por analisar perfis e calcular aderência à vaga"""

    def __init__(self, vaga: Dict):
        self.vaga = vaga
        self.peso_escolaridade = 0.20
        self.peso_conhecimentos_obrigatorios = 0.35
        self.peso_conhecimentos_desejaveis = 0.20
        self.peso_experiencia = 0.25

    def normalizar_texto(self, texto: str) -> str:
        """Normaliza texto para comparação (remove acentos, lowercase)"""
        return texto.lower().strip()

    def calcular_aderencia_escolaridade(self, perfil: Dict) -> tuple:
        """Calcula pontuação da escolaridade e retorna (pontos, justificativa)"""
        escolaridade_vaga = self.vaga.get('escolaridade', '')
        escolaridade_perfil = perfil.get('escolaridade', '')

        pontos_vaga = ESCOLARIDADE_PONTOS.get(escolaridade_vaga, 0)
        pontos_perfil = ESCOLARIDADE_PONTOS.get(escolaridade_perfil, 0)

        if pontos_perfil >= pontos_vaga:
            percentual = 100
            justificativa = f"Escolaridade compatível: {escolaridade_perfil} (atende {escolaridade_vaga})"
        else:
            percentual = (pontos_perfil / pontos_vaga) * 100 if pontos_vaga > 0 else 0
            justificativa = f"Escolaridade abaixo do esperado: {escolaridade_perfil} (requisito: {escolaridade_vaga})"

        return percentual, justificativa

    def calcular_aderencia_conhecimentos(self, perfil: Dict, obrigatorios: bool = True) -> tuple:
        """Calcula aderência dos conhecimentos e retorna (percentual, conhecimentos_matched, justificativa)"""
        campo = 'conhecimentos_obrigatorios' if obrigatorios else 'conhecimentos_desejaveis'
        conhecimentos_vaga = [self.normalizar_texto(c) for c in self.vaga.get(campo, [])]
        conhecimentos_perfil = [self.normalizar_texto(c) for c in perfil.get('conhecimentos', [])]

        if not conhecimentos_vaga:
            return 100, [], "Nenhum conhecimento especificado"

        matched = []
        for conhecimento in conhecimentos_vaga:
            if conhecimento in conhecimentos_perfil:
                matched.append(conhecimento)

        percentual = (len(matched) / len(conhecimentos_vaga)) * 100

        tipo = "obrigatórios" if obrigatorios else "desejáveis"
        if percentual == 100:
            justificativa = f"Possui todos os conhecimentos {tipo} ({len(matched)}/{len(conhecimentos_vaga)})"
        elif percentual >= 50:
            justificativa = f"Possui maioria dos conhecimentos {tipo} ({len(matched)}/{len(conhecimentos_vaga)})"
        else:
            faltantes = len(conhecimentos_vaga) - len(matched)
            justificativa = f"Conhecimentos {tipo} insuficientes: faltam {faltantes} de {len(conhecimentos_vaga)}"

        return percentual, matched, justificativa

    def calcular_aderencia_experiencia(self, perfil: Dict) -> tuple:
        """Calcula aderência da experiência e retorna (percentual, justificativa)"""
        exp_minima = self.vaga.get('experiencia_minima', 0)
        exp_perfil = perfil.get('anos_experiencia', 0)

        if exp_perfil >= exp_minima:
            # Bonificação por experiência adicional (máximo 100%)
            percentual = min(100, 100 + (exp_perfil - exp_minima) * 5)
            justificativa = f"Experiência adequada: {exp_perfil} anos (mínimo: {exp_minima} anos)"
        else:
            percentual = (exp_perfil / exp_minima) * 100 if exp_minima > 0 else 0
            diferenca = exp_minima - exp_perfil
            justificativa = f"Experiência insuficiente: {exp_perfil} anos (faltam {diferenca} anos)"

        return min(percentual, 100), justificativa

    def analisar_perfil(self, perfil: Dict) -> Dict:
        """Analisa um perfil completo e retorna resultado detalhado"""

        # Calcular cada critério
        esc_percentual, esc_just = self.calcular_aderencia_escolaridade(perfil)
        obr_percentual, obr_matched, obr_just = self.calcular_aderencia_conhecimentos(perfil, obrigatorios=True)
        des_percentual, des_matched, des_just = self.calcular_aderencia_conhecimentos(perfil, obrigatorios=False)
        exp_percentual, exp_just = self.calcular_aderencia_experiencia(perfil)

        # Calcular pontuação total ponderada
        pontuacao_total = (
            esc_percentual * self.peso_escolaridade +
            obr_percentual * self.peso_conhecimentos_obrigatorios +
            des_percentual * self.peso_conhecimentos_desejaveis +
            exp_percentual * self.peso_experiencia
        )

        # Gerar justificativa geral
        justificativas = [esc_just, obr_just, des_just, exp_just]

        # Adicionar informações sobre certificações
        if perfil.get('certificacoes'):
            cert_text = f"Possui {len(perfil['certificacoes'])} certificação(ões) relevante(s)"
            justificativas.append(cert_text)

        return {
            'perfil': perfil,
            'pontuacao_total': round(pontuacao_total, 2),
            'detalhes': {
                'escolaridade': {
                    'percentual': round(esc_percentual, 2),
                    'peso': self.peso_escolaridade,
                    'pontos': round(esc_percentual * self.peso_escolaridade, 2)
                },
                'conhecimentos_obrigatorios': {
                    'percentual': round(obr_percentual, 2),
                    'peso': self.peso_conhecimentos_obrigatorios,
                    'pontos': round(obr_percentual * self.peso_conhecimentos_obrigatorios, 2),
                    'matched': obr_matched
                },
                'conhecimentos_desejaveis': {
                    'percentual': round(des_percentual, 2),
                    'peso': self.peso_conhecimentos_desejaveis,
                    'pontos': round(des_percentual * self.peso_conhecimentos_desejaveis, 2),
                    'matched': des_matched
                },
                'experiencia': {
                    'percentual': round(exp_percentual, 2),
                    'peso': self.peso_experiencia,
                    'pontos': round(exp_percentual * self.peso_experiencia, 2)
                }
            },
            'justificativas': justificativas
        }

def carregar_perfis() -> List[Dict]:
    """Carrega perfis do arquivo JSON"""
    try:
        with open('perfis_linkedin.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return []

@app.route('/')
def index():
    """Página principal"""
    return render_template('index.html')

@app.route('/api/analisar', methods=['POST'])
def analisar_candidatos():
    """Endpoint para analisar candidatos baseado na descrição da vaga"""
    try:
        vaga = request.json

        # Validar dados da vaga
        if not vaga:
            return jsonify({'erro': 'Dados da vaga não fornecidos'}), 400

        # Carregar perfis
        perfis = carregar_perfis()

        if not perfis:
            return jsonify({'erro': 'Nenhum perfil encontrado no dataset'}), 404

        # Criar analisador
        analisador = AnalisadorPerfil(vaga)

        # Analisar todos os perfis
        resultados = []
        for perfil in perfis:
            resultado = analisador.analisar_perfil(perfil)
            resultados.append(resultado)

        # Ordenar por pontuação (decrescente)
        resultados.sort(key=lambda x: x['pontuacao_total'], reverse=True)

        # Pegar top 5
        top5 = resultados[:5]

        # Preparar resposta
        resposta = {
            'total_analisados': len(perfis),
            'top5': [
                {
                    'posicao': idx + 1,
                    'nome': r['perfil']['nome'],
                    'linkedin_url': r['perfil']['linkedin_url'],
                    'cargo_atual': r['perfil']['cargo_atual'],
                    'empresa_atual': r['perfil']['empresa_atual'],
                    'escolaridade': r['perfil']['escolaridade'],
                    'anos_experiencia': r['perfil']['anos_experiencia'],
                    'pontuacao_total': r['pontuacao_total'],
                    'detalhes': r['detalhes'],
                    'justificativa': ' | '.join(r['justificativas']),
                    'resumo_perfil': r['perfil']['resumo']
                }
                for idx, r in enumerate(top5)
            ],
            'estatisticas': {
                'pontuacao_media': round(sum(r['pontuacao_total'] for r in resultados) / len(resultados), 2),
                'pontuacao_maxima': round(resultados[0]['pontuacao_total'], 2) if resultados else 0,
                'pontuacao_minima': round(resultados[-1]['pontuacao_total'], 2) if resultados else 0
            }
        }

        return jsonify(resposta)

    except Exception as e:
        return jsonify({'erro': f'Erro ao processar análise: {str(e)}'}), 500

@app.route('/api/perfis', methods=['GET'])
def listar_perfis():
    """Endpoint para listar todos os perfis disponíveis"""
    perfis = carregar_perfis()
    return jsonify({
        'total': len(perfis),
        'perfis': perfis
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
