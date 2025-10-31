# Sistema de Análise de Perfis do LinkedIn

Sistema web para análise automatizada de perfis do LinkedIn e cálculo de aderência a vagas de emprego.

## Funcionalidades

- **Descrição completa da vaga**: Define grau de escolaridade, conhecimentos obrigatórios, conhecimentos desejáveis, tempo de experiência e observações
- **Análise automatizada**: Processa TODOS os perfis do dataset e calcula percentual de aderência
- **Ranking Top 5**: Lista os 5 candidatos mais aderentes com justificativas detalhadas
- **Interface intuitiva**: Página web responsiva e fácil de usar
- **Análise detalhada**: Apresenta breakdown completo da pontuação por critério

## Estrutura do Projeto

```
n2/
├── app.py                      # Backend Flask com lógica de análise
├── perfis_linkedin.json        # Dataset com perfis de candidatos
├── requirements.txt            # Dependências Python
├── templates/
│   └── index.html             # Interface web
├── static/
│   ├── css/
│   │   └── style.css          # Estilos da aplicação
│   └── js/
│       └── app.js             # Lógica frontend
└── README.md                  # Este arquivo
```

## Algoritmo de Análise

O sistema utiliza um **algoritmo de pontuação ponderada** que avalia 4 critérios principais:

### Critérios e Pesos

1. **Escolaridade (20%)**
   - Verifica se o candidato atende o grau mínimo exigido
   - Bonifica níveis superiores

2. **Conhecimentos Obrigatórios (35%)**
   - Calcula percentual de match com conhecimentos obrigatórios
   - Peso maior por ser requisito essencial

3. **Conhecimentos Desejáveis (20%)**
   - Calcula percentual de match com conhecimentos desejáveis
   - Diferencial competitivo entre candidatos

4. **Experiência (25%)**
   - Verifica se atende tempo mínimo exigido
   - Bonifica experiência adicional

### Fórmula de Cálculo

```
Pontuação Total = (Escolaridade × 0.20) +
                  (Conhecimentos Obrigatórios × 0.35) +
                  (Conhecimentos Desejáveis × 0.20) +
                  (Experiência × 0.25)
```

Resultado: **0 a 100%** de aderência à vaga

## Instalação

### Pré-requisitos

- Python 3.8 ou superior
- pip (gerenciador de pacotes Python)

### Passo a Passo

1. **Clone ou navegue até o diretório do projeto**

```bash
cd /home/hoengen/dev/aulas/analise-dados/n2
```

2. **Crie um ambiente virtual (recomendado)**

```bash
python -m venv venv
source venv/bin/activate  # No Linux/Mac
# ou
venv\Scripts\activate  # No Windows
```

3. **Instale as dependências**

```bash
pip install -r requirements.txt
```

## Como Usar

### 1. Iniciar o Servidor

```bash
python app.py
```

O servidor iniciará em `http://localhost:5000`

### 2. Acessar a Interface Web

Abra seu navegador e acesse:
```
http://localhost:5000
```

### 3. Preencher os Dados da Vaga

Na interface web, preencha:

- **Título da Vaga**: Nome/título da posição
- **Grau de Escolaridade**: Mínimo exigido (Técnico, Graduação, Especialização, Mestrado, Doutorado)
- **Tempo de Experiência**: Anos mínimos de experiência
- **Conhecimentos Obrigatórios**: Liste separados por vírgula (ex: Python, Machine Learning, SQL)
- **Conhecimentos Desejáveis**: Liste separados por vírgula (ex: TensorFlow, AWS, Docker)
- **Outras Observações**: Informações adicionais sobre a vaga

### 4. Analisar Candidatos

Clique em **"Analisar Candidatos"** e aguarde o processamento.

### 5. Visualizar Resultados

O sistema apresentará:

- **Estatísticas gerais**: Total de perfis analisados, pontuação média e máxima
- **Top 5 Candidatos**: Lista ranqueada com:
  - Posição e medalha
  - Nome e cargo atual
  - Link para perfil do LinkedIn
  - Pontuação total de aderência
  - Breakdown detalhado por critério
  - Justificativa da classificação
  - Resumo do perfil profissional

## Dataset de Perfis

O arquivo [perfis_linkedin.json](perfis_linkedin.json) contém 10 perfis de exemplo com a seguinte estrutura:

```json
{
  "id": 1,
  "nome": "Nome do Candidato",
  "linkedin_url": "https://www.linkedin.com/in/...",
  "escolaridade": "Mestrado",
  "area_formacao": "Ciência da Computação",
  "conhecimentos": ["Python", "Machine Learning", "..."],
  "anos_experiencia": 8,
  "cargo_atual": "Senior Data Scientist",
  "empresa_atual": "Tech Solutions Inc.",
  "resumo": "Descrição profissional...",
  "certificacoes": ["Certificação 1", "..."]
}
```

### Adicionar Novos Perfis

Para adicionar novos candidatos, edite o arquivo `perfis_linkedin.json` seguindo a estrutura acima.

## API Endpoints

### `GET /`
Retorna a página principal da aplicação

### `POST /api/analisar`
Analisa candidatos baseado na descrição da vaga

**Request Body:**
```json
{
  "titulo": "Cientista de Dados Sênior",
  "escolaridade": "Mestrado",
  "experiencia_minima": 5,
  "conhecimentos_obrigatorios": ["Python", "Machine Learning", "SQL"],
  "conhecimentos_desejaveis": ["TensorFlow", "AWS"],
  "observacoes": "Experiência com projetos de IA"
}
```

**Response:**
```json
{
  "total_analisados": 10,
  "top5": [...],
  "estatisticas": {
    "pontuacao_media": 65.5,
    "pontuacao_maxima": 87.2,
    "pontuacao_minima": 32.1
  }
}
```

### `GET /api/perfis`
Lista todos os perfis disponíveis no dataset

## Exemplo de Uso Prático

**Cenário**: Vaga para Cientista de Dados

1. **Preencha a vaga**:
   - Título: "Cientista de Dados Pleno"
   - Escolaridade: "Mestrado"
   - Experiência: 5 anos
   - Conhecimentos Obrigatórios: Python, Machine Learning, SQL
   - Conhecimentos Desejáveis: TensorFlow, AWS, Docker

2. **Clique em Analisar**

3. **Resultado esperado**:
   - Maria Silva Santos (8 anos, Mestrado) - Alta aderência
   - Ana Carolina Mendes (12 anos, Doutorado) - Alta aderência
   - Juliana Ferreira Santos (7 anos, Mestrado) - Alta aderência
   - Fernanda Costa Rodrigues (6 anos, Mestrado) - Aderência média
   - Mariana Souza Lima (5 anos, Graduação) - Aderência média

## Tecnologias Utilizadas

- **Backend**: Python 3 + Flask
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Dados**: JSON
- **Estilização**: CSS Grid, Flexbox, Animations

## Características Técnicas

- Sistema de pontuação ponderada inteligente
- Normalização de texto para comparações
- Interface responsiva (mobile-friendly)
- Validação de formulários
- Feedback visual de loading
- Animações suaves
- Sistema de cores baseado em performance
- Tratamento de erros

## Melhorias Futuras

- [ ] Integração real com API do LinkedIn
- [ ] Exportar resultados para PDF/Excel
- [ ] Filtros adicionais (localização, idiomas)
- [ ] Machine Learning para otimizar pesos
- [ ] Histórico de análises
- [ ] Comparação entre candidatos
- [ ] Envio automático de emails para top candidatos

## Licença

Projeto acadêmico - Análise de Dados N2

## Autor

Desenvolvido para a disciplina de Análise de Dados

---

**Nota**: Os perfis do LinkedIn incluídos no dataset são fictícios e criados apenas para fins demonstrativos e educacionais.
