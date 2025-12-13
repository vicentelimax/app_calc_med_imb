"""
APLICAÇÃO STREAMLIT - Calculadora de Custo Medicamentos Imunobiológicos
========================================================================

Interface interativa para cálculo de custos de tratamento com medicamentos
imunobiológicos utilizando a arquitetura POO implementada.

Execute com: streamlit run app.py
"""

import streamlit as st
import json
from pathlib import Path
from typing import Dict, List, Optional
import pandas as pd
from datetime import datetime

# Importa as classes da arquitetura POO
from imunobiologicals_calculator import (
    Apresentacao,
    IndeterminandoPosologia,
    RepositorioPrecosJSON,
    CalculadoraDoseBase,
    CalculadoraCustoTratamento,
    GeradorRelatorioCalculos,
    GerenciadorMedicamentos
)


# ============================================================================
# CONFIGURAÇÃO STREAMLIT
# ============================================================================

st.set_page_config(
    page_title="Calculadora Imunobiológicos",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilo customizado
st.markdown("""
    <style>
        .metrica {
            background-color: #f0f2f6;
            padding: 20px;
            border-radius: 10px;
            margin: 10px 0;
        }
        .destaque {
            background-color: #e8f4f8;
            padding: 15px;
            border-left: 5px solid #0891b2;
            border-radius: 5px;
        }
    </style>
""", unsafe_allow_html=True)


# ============================================================================
# FUNÇÕES UTILITÁRIAS
# ============================================================================

@st.cache_resource
def carregar_repositorio_precos() -> RepositorioPrecosJSON:
    """
    Carrega os preços do arquivo JSON de forma otimizada
    
    Returns:
        Instância do repositório de preços
    """
    try:
        caminho_precos = Path("precos.json")
        with open(caminho_precos, "r", encoding="utf-8") as arquivo:
            dados_precos = json.load(arquivo)
        return RepositorioPrecosJSON(dados_precos)
    except FileNotFoundError:
        st.error("❌ Arquivo 'precos.json' não encontrado!")
        st.stop()


@st.cache_resource
def obter_gerenciador_medicamentos() -> GerenciadorMedicamentos:
    """
    Obtém a instância do gerenciador de medicamentos
    
    Returns:
        Instância do gerenciador
    """
    return GerenciadorMedicamentos()


@st.cache_resource
def obter_calculadora() -> CalculadoraCustoTratamento:
    """
    Obtém a instância da calculadora de custo
    
    Returns:
        Instância da calculadora
    """
    repositorio = carregar_repositorio_precos()
    calculadora_dose = CalculadoraDoseBase()
    return CalculadoraCustoTratamento(repositorio, calculadora_dose)


def inicializar_estado_sessao() -> None:
    """Inicializa variáveis de estado da sessão"""
    if "historico" not in st.session_state:
        st.session_state.historico = []
    
    if "ultimos_precos_carregados" not in st.session_state:
        st.session_state.ultimos_precos_carregados = {}


def obter_posologias_padrao(medicamento: str, indicacao: str) -> Optional[IndeterminandoPosologia]:
    """
    Retorna as posologias padrão baseadas em informações das bulas
    
    Args:
        medicamento: Nome do medicamento
        indicacao: Indicação clínica
        
    Returns:
        Objeto com dados de posologia ou None
    """
    posologias = {
        "Remicade": {
            "Artrite Reumatoide": IndeterminandoPosologia(
                indicacao="Artrite Reumatoide",
                dose_mg_kg=3.0,
                dose_fixa_mg=None,
                intervalo_dias=56,  # 8 semanas
                semanas_indução=[0, 2, 6]
            ),
            "Doença de Crohn": IndeterminandoPosologia(
                indicacao="Doença de Crohn",
                dose_mg_kg=5.0,
                dose_fixa_mg=None,
                intervalo_dias=56,
                semanas_indução=[0, 2, 6]
            ),
            "Colite ou Retocolite Ulcerativa": IndeterminandoPosologia(
                indicacao="Colite ou Retocolite Ulcerativa",
                dose_mg_kg=5.0,
                dose_fixa_mg=None,
                intervalo_dias=56,
                semanas_indução=[0, 2, 6]
            )
        },
        "Humira": {
            "Artrite Reumatoide": IndeterminandoPosologia(
                indicacao="Artrite Reumatoide",
                dose_mg_kg=None,
                dose_fixa_mg=40.0,
                intervalo_dias=14,  # 2 semanas
                semanas_indução=[0]
            ),
            "Doença de Crohn": IndeterminandoPosologia(
                indicacao="Doença de Crohn",
                dose_mg_kg=None,
                dose_fixa_mg=40.0,
                intervalo_dias=14,
                semanas_indução=[0, 2]
            ),
            "Colite Ulcerativa": IndeterminandoPosologia(
                indicacao="Colite Ulcerativa",
                dose_mg_kg=None,
                dose_fixa_mg=40.0,
                intervalo_dias=14,
                semanas_indução=[0, 2]
            )
        },
        "Skyrizi": {
            "Psoríase em placas": IndeterminandoPosologia(
                indicacao="Psoríase em placas",
                dose_mg_kg=None,
                dose_fixa_mg=150.0,
                intervalo_dias=84,  # 12 semanas
                semanas_indução=[0, 4]
            ),
            "Artrite Psoriásica": IndeterminandoPosologia(
                indicacao="Artrite Psoriásica",
                dose_mg_kg=None,
                dose_fixa_mg=150.0,
                intervalo_dias=84,
                semanas_indução=[0, 4]
            ),
            "Doença de Crohn": IndeterminandoPosologia(
                indicacao="Doença de Crohn",
                dose_mg_kg=None,
                dose_fixa_mg=600.0,
                intervalo_dias=84,
                semanas_indução=[0]
            )
        },
        "Stelara": {
            "Psoríase em placa": IndeterminandoPosologia(
                indicacao="Psoríase em placa",
                dose_mg_kg=None,
                dose_fixa_mg=45.0,
                intervalo_dias=84,
                semanas_indução=[0, 4]
            ),
            "Artrite Psoriásica": IndeterminandoPosologia(
                indicacao="Artrite Psoriásica",
                dose_mg_kg=None,
                dose_fixa_mg=45.0,
                intervalo_dias=84,
                semanas_indução=[0, 4]
            ),
            "Doença de Crohn": IndeterminandoPosologia(
                indicacao="Doença de Crohn",
                dose_mg_kg=6.0,
                dose_fixa_mg=None,
                intervalo_dias=84,
                semanas_indução=[0]
            )
        }
    }
    
    if medicamento in posologias and indicacao in posologias[medicamento]:
        return posologias[medicamento][indicacao]
    return None


def formatar_moeda(valor: float) -> str:
    """Formata valor em moeda brasileira"""
    return f"R$ {valor:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")


# ============================================================================
# COMPONENTES DA INTERFACE
# ============================================================================

def renderizar_cabecalho() -> None:
    """Renderiza o cabeçalho da aplicação"""
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.title("💊 Calculadora de Custo")
        st.markdown("**Medicamentos Imunobiológicos** | Cálculo de doses e custos de tratamento")
    
    with col2:
        st.markdown("---")
        st.caption(f"Data: {datetime.now().strftime('%d/%m/%Y')}")


def renderizar_painel_entrada() -> Dict:
    """
    Renderiza painel de entrada de dados
    
    Returns:
        Dicionário com dados de entrada
    """
    st.markdown("### 📋 Dados de Entrada")
    
    col1, col2, col3 = st.columns(3)
    
    gerenciador = obter_gerenciador_medicamentos()
    
    with col1:
        medicamento_selecionado = st.selectbox(
            "Selecione o medicamento",
            options=gerenciador.obter_medicamentos(),
            help="Escolha entre os medicamentos imunobiológicos disponíveis"
        )
    
    with col2:
        apresentacoes = gerenciador.obter_apresentacoes(medicamento_selecionado)
        apresentacao_selecionada = st.selectbox(
            "Forma farmacêutica",
            options=list(apresentacoes.keys()),
            help="Selecione a apresentação desejada"
        )
    
    with col3:
        indicacoes = gerenciador.obter_indicacoes(medicamento_selecionado)
        indicacao_selecionada = st.selectbox(
            "Indicação clínica",
            options=indicacoes,
            help="Indicação terapêutica baseada nas bulas"
        )
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        peso_paciente = st.number_input(
            "Peso do paciente (kg)",
            min_value=1.0,
            max_value=300.0,
            value=70.0,
            step=1.0,
            help="Necessário para cálculos de dose por quilograma"
        )
    
    with col2:
        duracao_semanas = st.number_input(
            "Duração do tratamento (semanas)",
            min_value=1,
            max_value=104,
            value=12,
            help="Duração total do ciclo de tratamento"
        )
    
    with col3:
        st.markdown("##### Opções de Cálculo")
        modo_calculo = st.radio(
            "Usar posologia padrão?",
            options=["Sim", "Customizada"],
            horizontal=True,
            help="Usar posologia definida nas bulas ou personalizar"
        )
    
    return {
        "medicamento": medicamento_selecionado,
        "apresentacao_chave": apresentacao_selecionada,
        "apresentacao": gerenciador.obter_apresentacoes(medicamento_selecionado)[apresentacao_selecionada],
        "indicacao": indicacao_selecionada,
        "peso": peso_paciente,
        "duracao_semanas": duracao_semanas,
        "modo_calculo": modo_calculo
    }


def renderizar_posologia_customizada(medicamento: str, indicacao: str) -> IndeterminandoPosologia:
    """
    Renderiza painel para customização de posologia
    
    Args:
        medicamento: Medicamento selecionado
        indicacao: Indicação selecionada
        
    Returns:
        Objeto com posologia customizada
    """
    st.markdown("### ⚙️ Customização de Posologia")
    
    posologia_padrao = obter_posologias_padrao(medicamento, indicacao)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        dose_mg_kg = st.number_input(
            "Dose (mg/kg)",
            min_value=0.0,
            max_value=20.0,
            value=posologia_padrao.dose_mg_kg if posologia_padrao and posologia_padrao.dose_mg_kg else 0.0,
            step=0.5,
            help="Deixe 0 se usar dose fixa"
        )
    
    with col2:
        dose_fixa = st.number_input(
            "Dose fixa (mg)",
            min_value=0.0,
            max_value=2000.0,
            value=posologia_padrao.dose_fixa_mg if posologia_padrao and posologia_padrao.dose_fixa_mg else 0.0,
            step=5.0,
            help="Deixe 0 se usar dose por kg"
        )
    
    with col3:
        intervalo_dias = st.number_input(
            "Intervalo entre doses (dias)",
            min_value=1,
            max_value=365,
            value=posologia_padrao.intervalo_dias if posologia_padrao else 14,
            step=1
        )
    
    return IndeterminandoPosologia(
        indicacao=indicacao,
        dose_mg_kg=dose_mg_kg if dose_mg_kg > 0 else None,
        dose_fixa_mg=dose_fixa if dose_fixa > 0 else None,
        intervalo_dias=intervalo_dias,
        semanas_indução=[0, 2, 6]  # Padrão simplificado
    )


def renderizar_resultado_calculo(resultado: Dict) -> None:
    """
    Renderiza resultado do cálculo
    
    Args:
        resultado: Dicionário com resultado do cálculo
    """
    st.markdown("### ✅ Resultado do Cálculo")
    
    # Métricas principais
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Dose por Aplicação",
            value=f"{resultado['dose_por_aplicacao_mg']:.2f} mg"
        )
    
    with col2:
        st.metric(
            label="Número de Aplicações",
            value=f"{resultado['numero_aplicacoes']}"
        )
    
    with col3:
        st.metric(
            label="Apresentações Necessárias",
            value=f"{resultado['apresentacoes_necessarias']}"
        )
    
    with col4:
        st.metric(
            label="Custo Total",
            value=formatar_moeda(resultado['custo_total']),
            delta=f"R$ {resultado['custo_por_aplicacao']:.2f}/aplicação"
        )
    
    # Detalhamento
    st.markdown("##### Detalhamento Técnico")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"""
        **Medicamento:** {resultado['medicamento']}
        
        **Apresentação:** {resultado['apresentacao']}
        
        **Peso do Paciente:** {resultado['peso_paciente_kg']:.2f} kg
        
        **Dose por Aplicação:** {resultado['dose_por_aplicacao_mg']:.2f} mg
        
        **Número de Aplicações:** {resultado['numero_aplicacoes']}
        """)
    
    with col2:
        st.markdown(f"""
        **Dose Total do Período:** {resultado['dose_total_periodo_mg']:.2f} mg
        
        **Dose por Apresentação:** {resultado['dose_apresentacao_mg']:.2f} mg
        
        **Apresentações Necessárias:** {resultado['apresentacoes_necessarias']}
        
        **Duração do Tratamento:** {resultado['duracao_semanas']} semanas
        """)
    
    # Custos
    st.markdown("##### Análise de Custos")
    
    dados_custos = {
        "Preço Unitário": formatar_moeda(resultado['preco_unitario']),
        "Custo Total": formatar_moeda(resultado['custo_total']),
        "Custo por Aplicação": formatar_moeda(resultado['custo_por_aplicacao']),
        "Custo Total por Semana": formatar_moeda(resultado['custo_total'] / (resultado['duracao_semanas'] if resultado['duracao_semanas'] > 0 else 1))
    }
    
    for label, valor in dados_custos.items():
        st.markdown(f"**{label}:** {valor}")


def renderizar_gerenciador_precos() -> None:
    """Renderiza painel para gerenciamento de preços"""
    st.markdown("### 💰 Gerenciador de Preços")
    
    repositorio = carregar_repositorio_precos()
    gerenciador = obter_gerenciador_medicamentos()
    
    tab1, tab2 = st.tabs(["📊 Visualizar Preços", "✏️ Editar Preços"])
    
    with tab1:
        st.markdown("#### Preços Atuais")
        
        precos = repositorio.obter_todos_precos()
        df_precos = []
        
        for medicamento, apresentacoes in precos.items():
            for apresentacao, preco in apresentacoes.items():
                df_precos.append({
                    "Medicamento": medicamento.upper(),
                    "Apresentação": apresentacao,
                    "Preço Unitário": formatar_moeda(preco)
                })
        
        st.dataframe(
            pd.DataFrame(df_precos),
            use_container_width=True,
            hide_index=True
        )
    
    with tab2:
        st.markdown("#### Atualizar Preços")
        
        medicamentos = gerenciador.obter_medicamentos()
        medicamento_editar = st.selectbox("Selecione medicamento", medicamentos, key="editar_medicamento")
        
        apresentacoes = gerenciador.obter_apresentacoes(medicamento_editar)
        apresentacao_editar = st.selectbox("Selecione apresentação", list(apresentacoes.keys()), key="editar_apresentacao")
        
        preco_atual = repositorio.obter_preco(medicamento_editar, apresentacao_editar)
        
        novo_preco = st.number_input(
            f"Novo preço para {medicamento_editar} - {apresentacao_editar}",
            min_value=0.0,
            value=preco_atual,
            step=10.0
        )
        
        if st.button("💾 Salvar Preço", use_container_width=True):
            repositorio.atualizar_preco(medicamento_editar, apresentacao_editar, novo_preco)
            
            # Atualiza arquivo JSON
            with open("precos.json", "w", encoding="utf-8") as f:
                json.dump(repositorio.obter_todos_precos(), f, indent=2, ensure_ascii=False)
            
            st.success(f"✅ Preço atualizado para {formatar_moeda(novo_preco)}")


def renderizar_historico() -> None:
    """Renderiza histórico de cálculos"""
    st.markdown("### 📝 Histórico de Cálculos")
    
    calculadora = obter_calculadora()
    historico = calculadora.obter_historico()
    
    if not historico:
        st.info("Nenhum cálculo realizado ainda.")
        return
    
    # Criar DataFrame do histórico
    dados_historico = []
    for calc in historico:
        dados_historico.append({
            "Data": calc["data_calculo"],
            "Medicamento": calc["medicamento"],
            "Apresentação": calc["apresentacao"],
            "Peso (kg)": calc["peso_paciente_kg"],
            "Aplicações": calc["numero_aplicacoes"],
            "Custo Total": formatar_moeda(calc["custo_total"]),
            "Custo/Aplicação": formatar_moeda(calc["custo_por_aplicacao"])
        })
    
    st.dataframe(
        pd.DataFrame(dados_historico),
        use_container_width=True,
        hide_index=True
    )
    
    if st.button("🗑️ Limpar Histórico", use_container_width=True):
        calculadora.limpar_historico()
        st.success("Histórico limpo com sucesso!")
        st.rerun()


# ============================================================================
# FUNÇÃO PRINCIPAL
# ============================================================================

def main() -> None:
    """Função principal da aplicação"""
    
    # Inicialização
    inicializar_estado_sessao()
    
    # Cabeçalho
    renderizar_cabecalho()
    
    # Tabs principais
    tab_calculo, tab_precos, tab_historico, tab_info = st.tabs([
        "🧮 Calculadora",
        "💰 Preços",
        "📝 Histórico",
        "ℹ️ Informações"
    ])
    
    # =====================================================================
    # TAB CALCULADORA
    # =====================================================================
    with tab_calculo:
        st.markdown("---")
        
        # Painel de entrada
        dados_entrada = renderizar_painel_entrada()
        
        st.markdown("---")
        
        # Posologia
        if dados_entrada["modo_calculo"] == "Customizada":
            posologia = renderizar_posologia_customizada(
                dados_entrada["medicamento"],
                dados_entrada["indicacao"]
            )
        else:
            posologia = obter_posologias_padrao(
                dados_entrada["medicamento"],
                dados_entrada["indicacao"]
            )
            
            if posologia is None:
                st.error("⚠️ Posologia padrão não disponível para esta combinação")
                st.stop()
        
        st.markdown("---")
        
        # Botão de cálculo
        if st.button("🧮 Calcular Custo", use_container_width=True, key="btn_calcular"):
            try:
                calculadora = obter_calculadora()
                
                resultado = calculadora.calcular_custo_ciclo_completo(
                    medicamento=dados_entrada["medicamento"],
                    apresentacao_nome=dados_entrada["apresentacao_chave"],
                    apresentacao=dados_entrada["apresentacao"],
                    peso_paciente=dados_entrada["peso"],
                    posologia=posologia,
                    duracao_semanas=dados_entrada["duracao_semanas"]
                )
                
                # Renderiza resultado
                renderizar_resultado_calculo(resultado)
                
                st.success("✅ Cálculo realizado com sucesso!")
                
            except Exception as erro:
                st.error(f"❌ Erro ao calcular: {str(erro)}")
    
    # =====================================================================
    # TAB PREÇOS
    # =====================================================================
    with tab_precos:
        st.markdown("---")
        renderizar_gerenciador_precos()
    
    # =====================================================================
    # TAB HISTÓRICO
    # =====================================================================
    with tab_historico:
        st.markdown("---")
        renderizar_historico()
    
    # =====================================================================
    # TAB INFORMAÇÕES
    # =====================================================================
    with tab_info:
        st.markdown("---")
        
        st.markdown("""
        ### Sobre a Aplicação
        
        **Calculadora de Custo - Medicamentos Imunobiológicos**
        
        Ferramenta desenvolvida para profissionais da saúde que trabalham com medicamentos imunobiológicos.
        
        #### Medicamentos Disponíveis
        
        - **Remicade** (Infliximabe) - Inibidor de TNF-α
        - **Humira** (Adalimumabe) - Inibidor de TNF-α
        - **Skyrizi** (Risanquizumabe) - Inibidor de IL-23
        - **Stelara** (Ustequinumabe) - Inibidor de IL-12/23
        
        #### Indicações Cobertas
        
        - Artrite Reumatoide
        - Artrite Psoriásica
        - Psoríase em placa
        - Doença de Crohn
        - Colite/Retocolite Ulcerativa
        - Espondilite Anquilosante
        - E outras
        
        #### Características
        
        ✅ Cálculos baseados em posologias de bulas
        ✅ Suporte para doses por kg de peso
        ✅ Gerenciamento flexível de preços
        ✅ Histórico de cálculos
        ✅ Arquitetura modular e escalável
        
        ---
        
        **Desenvolvido com Python, Streamlit, POO e princípios SOLID**
        """)


if __name__ == "__main__":
    main()
