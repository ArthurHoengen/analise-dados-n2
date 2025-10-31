document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('vagaForm');
    const btnAnalisar = document.getElementById('btnAnalisar');
    const btnText = document.getElementById('btnText');
    const btnLoading = document.getElementById('btnLoading');
    const resultadosSection = document.getElementById('resultados');
    const errorMessage = document.getElementById('errorMessage');

    form.addEventListener('submit', async function(e) {
        e.preventDefault();

        // Esconder mensagens anteriores
        errorMessage.style.display = 'none';
        resultadosSection.style.display = 'none';

        // Coletar dados do formulário
        const formData = {
            titulo: document.getElementById('titulo').value.trim(),
            escolaridade: document.getElementById('escolaridade').value,
            experiencia_minima: parseInt(document.getElementById('experiencia_minima').value),
            conhecimentos_obrigatorios: document.getElementById('conhecimentos_obrigatorios').value
                .split(',')
                .map(k => k.trim())
                .filter(k => k.length > 0),
            conhecimentos_desejaveis: document.getElementById('conhecimentos_desejaveis').value
                .split(',')
                .map(k => k.trim())
                .filter(k => k.length > 0),
            observacoes: document.getElementById('observacoes').value.trim()
        };

        // Validar
        if (!formData.titulo || !formData.escolaridade ||
            formData.conhecimentos_obrigatorios.length === 0) {
            mostrarErro('Por favor, preencha todos os campos obrigatórios.');
            return;
        }

        // Mostrar loading
        btnAnalisar.disabled = true;
        btnText.style.display = 'none';
        btnLoading.style.display = 'inline';

        try {
            const response = await fetch('/api/analisar', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(formData)
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.erro || 'Erro ao processar análise');
            }

            const data = await response.json();
            exibirResultados(data);

        } catch (error) {
            mostrarErro('Erro ao analisar candidatos: ' + error.message);
        } finally {
            // Restaurar botão
            btnAnalisar.disabled = false;
            btnText.style.display = 'inline';
            btnLoading.style.display = 'none';
        }
    });

    function mostrarErro(mensagem) {
        errorMessage.textContent = mensagem;
        errorMessage.style.display = 'block';
        errorMessage.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }

    function exibirResultados(data) {
        // Atualizar estatísticas
        document.getElementById('totalAnalisados').textContent = data.total_analisados;
        document.getElementById('pontuacaoMedia').textContent = data.estatisticas.pontuacao_media + '%';
        document.getElementById('pontuacaoMaxima').textContent = data.estatisticas.pontuacao_maxima + '%';

        // Renderizar candidatos
        const candidatosList = document.getElementById('candidatosList');
        candidatosList.innerHTML = '';

        data.top5.forEach(candidato => {
            const card = criarCardCandidato(candidato);
            candidatosList.appendChild(card);
        });

        // Mostrar seção de resultados
        resultadosSection.style.display = 'block';
        resultadosSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    function criarCardCandidato(candidato) {
        const div = document.createElement('div');
        div.className = 'candidato-card';

        const corPontuacao = obterCorPontuacao(candidato.pontuacao_total);
        const medalha = obterMedalha(candidato.posicao);

        div.innerHTML = `
            <div class="candidato-header">
                <div class="candidato-info">
                    <h3>${medalha} ${candidato.nome}</h3>
                    <p class="cargo">${candidato.cargo_atual} - ${candidato.empresa_atual}</p>
                    <a href="${candidato.linkedin_url}" target="_blank" class="linkedin-link">
                        Ver perfil no LinkedIn →
                    </a>
                    <div class="info-badges">
                        <span class="badge badge-escolaridade">${candidato.escolaridade}</span>
                        <span class="badge badge-experiencia">${candidato.anos_experiencia} anos de experiência</span>
                    </div>
                </div>
                <div class="posicao-badge" style="background: ${corPontuacao}">
                    #${candidato.posicao}
                </div>
            </div>

            <div class="pontuacao-geral">
                <div class="pontuacao-valor" style="color: ${corPontuacao}">
                    ${candidato.pontuacao_total}%
                </div>
                <div class="pontuacao-label">Aderência à Vaga</div>
            </div>

            <div class="detalhes-grid">
                <div class="detalhe-item">
                    <h4>Escolaridade</h4>
                    <div class="detalhe-percentual">${candidato.detalhes.escolaridade.percentual}%</div>
                    <div class="detalhe-pontos">
                        Pontos: ${candidato.detalhes.escolaridade.pontos}
                        (peso: ${(candidato.detalhes.escolaridade.peso * 100)}%)
                    </div>
                </div>

                <div class="detalhe-item">
                    <h4>Conhecimentos Obrigatórios</h4>
                    <div class="detalhe-percentual">${candidato.detalhes.conhecimentos_obrigatorios.percentual}%</div>
                    <div class="detalhe-pontos">
                        Pontos: ${candidato.detalhes.conhecimentos_obrigatorios.pontos}
                        (peso: ${(candidato.detalhes.conhecimentos_obrigatorios.peso * 100)}%)
                    </div>
                </div>

                <div class="detalhe-item">
                    <h4>Conhecimentos Desejáveis</h4>
                    <div class="detalhe-percentual">${candidato.detalhes.conhecimentos_desejaveis.percentual}%</div>
                    <div class="detalhe-pontos">
                        Pontos: ${candidato.detalhes.conhecimentos_desejaveis.pontos}
                        (peso: ${(candidato.detalhes.conhecimentos_desejaveis.peso * 100)}%)
                    </div>
                </div>

                <div class="detalhe-item">
                    <h4>Experiência</h4>
                    <div class="detalhe-percentual">${candidato.detalhes.experiencia.percentual}%</div>
                    <div class="detalhe-pontos">
                        Pontos: ${candidato.detalhes.experiencia.pontos}
                        (peso: ${(candidato.detalhes.experiencia.peso * 100)}%)
                    </div>
                </div>
            </div>

            <div class="justificativa-box">
                <h4>Análise Detalhada</h4>
                <p>${candidato.justificativa}</p>
            </div>

            <div class="resumo-perfil">
                <strong>Resumo do Perfil:</strong> ${candidato.resumo_perfil}
            </div>
        `;

        return div;
    }

    function obterCorPontuacao(pontuacao) {
        if (pontuacao >= 80) return '#28a745'; // Verde
        if (pontuacao >= 60) return '#ffc107'; // Amarelo
        if (pontuacao >= 40) return '#fd7e14'; // Laranja
        return '#dc3545'; // Vermelho
    }

    function obterMedalha(posicao) {
        const medalhas = {
            1: '🥇',
            2: '🥈',
            3: '🥉',
            4: '🏅',
            5: '🏅'
        };
        return medalhas[posicao] || '';
    }
});
