"""
STREAMLIT APPLICATION - Cost Calculator for Immunobiological Medicines
========================================================================

Interactive interface for calculating treatment costs with immunobiological
medicines using the OOP architecture implemented.

Execute with: streamlit run app.py
"""

import streamlit as st
import json
from pathlib import Path
from typing import Dict, List, Optional
import pandas as pd
from datetime import datetime

# Imports the classes from OOP architecture
from imunobiologicals_calculator import (
    Presentation,
    Posology,
    PriceRepositoryJSON,
    BaseDoseCalculator,
    TreatmentCostCalculator,
    CalculationReportGenerator,
    MedicineManager
)


# ============================================================================
# STREAMLIT CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title="Immunobiological Calculator",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom styling
st.markdown("""
    <style>
        .metric {
            background-color: #f0f2f6;
            padding: 20px;
            border-radius: 10px;
            margin: 10px 0;
        }
        .highlight {
            background-color: #e8f4f8;
            padding: 15px;
            border-left: 5px solid #0891b2;
            border-radius: 5px;
        }
    </style>
""", unsafe_allow_html=True)


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

@st.cache_resource
def load_price_repository() -> PriceRepositoryJSON:
    """
    Loads prices from the JSON file in an optimized way
    
    Returns:
        Instance of the price repository
    """
    try:
        price_path = Path("precos.json")
        with open(price_path, "r", encoding="utf-8") as file:
            price_data = json.load(file)
        return PriceRepositoryJSON(price_data)
    except FileNotFoundError:
        st.error("❌ File 'precos.json' not found!")
        st.stop()


@st.cache_resource
def get_medicine_manager() -> MedicineManager:
    """
    Gets the instance of the medicine manager
    
    Returns:
        Instance of the manager
    """
    return MedicineManager()


@st.cache_resource
def get_calculator() -> TreatmentCostCalculator:
    """
    Gets the instance of the cost calculator
    
    Returns:
        Instance of the calculator
    """
    repository = load_price_repository()
    dose_calculator = BaseDoseCalculator()
    return TreatmentCostCalculator(repository, dose_calculator)


def initialize_session_state() -> None:
    """Initializes session state variables"""
    if "history" not in st.session_state:
        st.session_state.history = []
    
    if "last_loaded_prices" not in st.session_state:
        st.session_state.last_loaded_prices = {}


def get_standard_posologies(medicine: str, indication: str) -> Optional[Posology]:
    """
    Returns standard posologies based on package insert information
    
    Args:
        medicine: Medicine name
        indication: Clinical indication
        
    Returns:
        Object with posology data or None
    """
    posologies = {
        "Remicade": {
            "Rheumatoid Arthritis": Posology(
                indication="Rheumatoid Arthritis",
                dose_mg_kg=3.0,
                fixed_dose_mg=None,
                interval_days=56,  # 8 weeks
                induction_weeks=[0, 2, 6]
            ),
            "Crohn's Disease": Posology(
                indication="Crohn's Disease",
                dose_mg_kg=5.0,
                fixed_dose_mg=None,
                interval_days=56,
                induction_weeks=[0, 2, 6]
            ),
            "Ulcerative Colitis": Posology(
                indication="Ulcerative Colitis",
                dose_mg_kg=5.0,
                fixed_dose_mg=None,
                interval_days=56,
                induction_weeks=[0, 2, 6]
            )
        },
        "Humira": {
            "Rheumatoid Arthritis": Posology(
                indication="Rheumatoid Arthritis",
                dose_mg_kg=None,
                fixed_dose_mg=40.0,
                interval_days=14,  # 2 weeks
                induction_weeks=[0]
            ),
            "Crohn's Disease": Posology(
                indication="Crohn's Disease",
                dose_mg_kg=None,
                fixed_dose_mg=40.0,
                interval_days=14,
                induction_weeks=[0, 2]
            ),
            "Ulcerative Colitis": Posology(
                indication="Ulcerative Colitis",
                dose_mg_kg=None,
                fixed_dose_mg=40.0,
                interval_days=14,
                induction_weeks=[0, 2]
            )
        },
        "Skyrizi": {
            "Plaque Psoriasis": Posology(
                indication="Plaque Psoriasis",
                dose_mg_kg=None,
                fixed_dose_mg=150.0,
                interval_days=84,  # 12 weeks
                induction_weeks=[0, 4]
            ),
            "Psoriatic Arthritis": Posology(
                indication="Psoriatic Arthritis",
                dose_mg_kg=None,
                fixed_dose_mg=150.0,
                interval_days=84,
                induction_weeks=[0, 4]
            ),
            "Crohn's Disease": Posology(
                indication="Crohn's Disease",
                dose_mg_kg=None,
                fixed_dose_mg=600.0,
                interval_days=84,
                induction_weeks=[0]
            )
        },
        "Stelara": {
            "Plaque Psoriasis": Posology(
                indication="Plaque Psoriasis",
                dose_mg_kg=None,
                fixed_dose_mg=45.0,
                interval_days=84,
                induction_weeks=[0, 4]
            ),
            "Psoriatic Arthritis": Posology(
                indication="Psoriatic Arthritis",
                dose_mg_kg=None,
                fixed_dose_mg=45.0,
                interval_days=84,
                induction_weeks=[0, 4]
            ),
            "Crohn's Disease": Posology(
                indication="Crohn's Disease",
                dose_mg_kg=6.0,
                fixed_dose_mg=None,
                interval_days=84,
                induction_weeks=[0]
            )
        }
    }
    
    if medicine in posologies and indication in posologies[medicine]:
        return posologies[medicine][indication]
    return None


def format_currency(value: float) -> str:
    """Formats value in Brazilian currency"""
    return f"R$ {value:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")


# ============================================================================
# INTERFACE COMPONENTS
# ============================================================================

def render_header() -> None:
    """Renders the application header"""
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.title("💊 Cost Calculator")
        st.markdown("**Immunobiological Medicines** | Calculate treatment doses and costs")
    
    with col2:
        st.markdown("---")
        st.caption(f"Date: {datetime.now().strftime('%m/%d/%Y')}")


def render_input_panel() -> Dict:
    """
    Renders the data input panel
    
    Returns:
        Dictionary with input data
    """
    st.markdown("### 📋 Input Data")
    
    col1, col2, col3 = st.columns(3)
    
    manager = get_medicine_manager()
    
    with col1:
        selected_medicine = st.selectbox(
            "Select the medicine",
            options=manager.get_medicines(),
            help="Choose from available immunobiological medicines"
        )
    
    with col2:
        presentations = manager.get_presentations(selected_medicine)
        selected_presentation = st.selectbox(
            "Pharmaceutical form",
            options=list(presentations.keys()),
            help="Select the desired presentation"
        )
    
    with col3:
        indications = manager.get_indications(selected_medicine)
        selected_indication = st.selectbox(
            "Clinical indication",
            options=indications,
            help="Therapeutic indication based on package inserts"
        )
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        patient_weight = st.number_input(
            "Patient weight (kg)",
            min_value=1.0,
            max_value=300.0,
            value=70.0,
            step=1.0,
            help="Required for weight-based dose calculations"
        )
    
    with col2:
        duration_weeks = st.number_input(
            "Treatment duration (weeks)",
            min_value=1,
            max_value=104,
            value=12,
            help="Total duration of treatment cycle"
        )
    
    with col3:
        st.markdown("##### Calculation Options")
        calculation_mode = st.radio(
            "Use standard posology?",
            options=["Yes", "Custom"],
            horizontal=True,
            help="Use posology defined in package inserts or customize"
        )
    
    return {
        "medicamento": selected_medicine,
        "apresentacao_chave": selected_presentation,
        "apresentacao": manager.get_presentations(selected_medicine)[selected_presentation],
        "indicacao": selected_indication,
        "peso": patient_weight,
        "duracao_semanas": duration_weeks,
        "modo_calculo": calculation_mode
    }


def render_custom_posology(medicine: str, indication: str) -> Posology:
    """
    Renders the panel for posology customization
    
    Args:
        medicine: Selected medicine
        indication: Selected indication
        
    Returns:
        Object with custom posology
    """
    st.markdown("### ⚙️ Posology Customization")
    
    standard_posology = get_standard_posologies(medicine, indication)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        dose_mg_kg = st.number_input(
            "Dose (mg/kg)",
            min_value=0.0,
            max_value=20.0,
            value=standard_posology.dose_mg_kg if standard_posology and standard_posology.dose_mg_kg else 0.0,
            step=0.5,
            help="Leave 0 if using fixed dose"
        )
    
    with col2:
        fixed_dose = st.number_input(
            "Fixed dose (mg)",
            min_value=0.0,
            max_value=2000.0,
            value=standard_posology.fixed_dose_mg if standard_posology and standard_posology.fixed_dose_mg else 0.0,
            step=5.0,
            help="Leave 0 if using weight-based dose"
        )
    
    with col3:
        interval_days = st.number_input(
            "Interval between doses (days)",
            min_value=1,
            max_value=365,
            value=standard_posology.interval_days if standard_posology else 14,
            step=1
        )
    
    return Posology(
        indication=indication,
        dose_mg_kg=dose_mg_kg if dose_mg_kg > 0 else None,
        fixed_dose_mg=fixed_dose if fixed_dose > 0 else None,
        interval_days=interval_days,
        induction_weeks=[0, 2, 6]  # Simplified standard
    )


def render_calculation_result(result: Dict) -> None:
    """
    Renders the calculation result
    
    Args:
        result: Dictionary with calculation result
    """
    st.markdown("### ✅ Calculation Result")
    
    # Main metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Dose per Application",
            value=f"{result['dose_per_application_mg']:.2f} mg"
        )
    
    with col2:
        st.metric(
            label="Number of Applications",
            value=f"{result['number_of_applications']}"
        )
    
    with col3:
        st.metric(
            label="Presentations Needed",
            value=f"{result['presentations_needed']}"
        )
    
    with col4:
        st.metric(
            label="Total Cost",
            value=format_currency(result['total_cost']),
            delta=f"R$ {result['cost_per_application']:.2f}/application"
        )
    
    # Details
    st.markdown("##### Technical Details")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"""
        **Medicine:** {result['medicine']}
        
        **Presentation:** {result['presentation']}
        
        **Patient Weight:** {result['patient_weight_kg']:.2f} kg
        
        **Dose per Application:** {result['dose_per_application_mg']:.2f} mg
        
        **Number of Applications:** {result['number_of_applications']}
        """)
    
    with col2:
        st.markdown(f"""
        **Total Period Dose:** {result['total_period_dose_mg']:.2f} mg
        
        **Dose per Presentation:** {result['presentation_dose_mg']:.2f} mg
        
        **Presentations Needed:** {result['presentations_needed']}
        
        **Treatment Duration:** {result['duration_weeks']} weeks
        """)
    
    # Costs
    st.markdown("##### Cost Analysis")
    
    cost_data = {
        "Unit Price": format_currency(result['unit_price']),
        "Total Cost": format_currency(result['total_cost']),
        "Cost per Application": format_currency(result['cost_per_application']),
        "Total Cost per Week": format_currency(result['total_cost'] / (result['duration_weeks'] if result['duration_weeks'] > 0 else 1))
    }
    
    for label, value in cost_data.items():
        st.markdown(f"**{label}:** {value}")


def render_price_manager() -> None:
    """Renders price management panel"""
    st.markdown("### 💰 Price Manager")
    
    repositorio = load_price_repository()
    gerenciador = get_medicine_manager()
    
    tab1, tab2 = st.tabs(["📊 View Prices", "✏️ Edit Prices"])
    
    with tab1:
        st.markdown("#### Current Prices")
        
        precos = repositorio.get_all_prices()
        df_precos = []
        
        for medicamento, apresentacoes in precos.items():
            for apresentacao, preco in apresentacoes.items():
                df_precos.append({
                    "Medicine": medicamento.upper(),
                    "Presentation": apresentacao,
                    "Unit Price": format_currency(preco)
                })
        
        st.dataframe(
            pd.DataFrame(df_precos),
            use_container_width=True,
            hide_index=True
        )
    
    with tab2:
        st.markdown("#### Update Prices")
        
        medicamentos = gerenciador.get_medicines()
        medicamento_editar = st.selectbox("Select medicine", medicamentos, key="editar_medicamento")
        
        apresentacoes = gerenciador.get_presentations(medicamento_editar)
        apresentacao_editar = st.selectbox("Select presentation", list(apresentacoes.keys()), key="editar_apresentacao")
        
        preco_atual = repositorio.get_price(medicamento_editar, apresentacao_editar)
        
        novo_preco = st.number_input(
            f"New price for {medicamento_editar} - {apresentacao_editar}",
            min_value=0.0,
            value=preco_atual,
            step=10.0
        )
        
        if st.button("💾 Save Price", use_container_width=True):
            repositorio.update_price(medicamento_editar, apresentacao_editar, novo_preco)
            
            # Update JSON file
            with open("precos.json", "w", encoding="utf-8") as f:
                json.dump(repositorio.get_all_prices(), f, indent=2, ensure_ascii=False)
            
            st.success(f"✅ Price updated to {format_currency(novo_preco)}")


def render_history() -> None:
    """Renders calculation history"""
    st.markdown("### 📝 Calculation History")
    
    calculadora = get_calculator()
    historico = calculadora.get_history()
    
    if not historico:
        st.info("No calculations performed yet.")
        return
    
    # Create history DataFrame
    dados_historico = []
    for calc in historico:
        dados_historico.append({
            "Date": calc.get("calculation_date", calc.get("data_calculo", "N/A")),
            "Medicine": calc.get("medicine", calc.get("medicamento", "N/A")),
            "Presentation": calc.get("presentation", calc.get("apresentacao", "N/A")),
            "Weight (kg)": calc.get("patient_weight_kg", calc.get("peso_paciente_kg", 0)),
            "Applications": calc.get("number_of_applications", calc.get("numero_aplicacoes", 0)),
            "Total Cost": format_currency(calc.get("total_cost", calc.get("custo_total", 0))),
            "Cost/Application": format_currency(calc.get("cost_per_application", calc.get("custo_por_aplicacao", 0)))
        })
    
    st.dataframe(
        pd.DataFrame(dados_historico),
        use_container_width=True,
        hide_index=True
    )
    
    if st.button("🗑️ Clear History", use_container_width=True):
        calculadora.clear_history()
        st.success("History cleared successfully!")
        st.rerun()


# ============================================================================
# FUNÇÃO PRINCIPAL
# ============================================================================

def main() -> None:
    """Main function of the application"""
    
    # Initialization
    initialize_session_state()
    
    # Header
    render_header()
    
    # Main tabs
    tab_calc, tab_prices, tab_history, tab_info = st.tabs([
        "🧮 Calculator",
        "💰 Prices",
        "📝 History",
        "ℹ️ Information"
    ])
    
    # =====================================================================
    # CALCULATOR TAB
    # =====================================================================
    with tab_calc:
        st.markdown("---")
        
        # Input panel
        input_data = render_input_panel()
        
        st.markdown("---")
        
        # Posology
        if input_data["modo_calculo"] == "Customizada":
            posology = render_custom_posology(
                input_data["medicamento"],
                input_data["indicacao"]
            )
        else:
            posology = get_standard_posologies(
                input_data["medicamento"],
                input_data["indicacao"]
            )
            
            if posology is None:
                st.error("⚠️ Standard posology not available for this combination")
                st.stop()
        
        st.markdown("---")
        
        # Calculate button
        if st.button("🧮 Calculate Cost", use_container_width=True, key="btn_calculate"):
            try:
                calculator = get_calculator()
                
                result = calculator.calculate_full_treatment_cost(
                    medicine=input_data["medicamento"],
                    presentation_name=input_data["apresentacao_chave"],
                    presentation=input_data["apresentacao"],
                    patient_weight=input_data["peso"],
                    posology=posology,
                    duration_weeks=input_data["duracao_semanas"]
                )
                
                # Render result
                render_calculation_result(result)
                
                st.success("✅ Calculation completed successfully!")
                
            except Exception as error:
                st.error(f"❌ Error during calculation: {str(error)}")
    
    # =====================================================================
    # PRICES TAB
    # =====================================================================
    with tab_prices:
        st.markdown("---")
        render_price_manager()
    
    # =====================================================================
    # HISTORY TAB
    # =====================================================================
    with tab_history:
        st.markdown("---")
        render_history()
    
    # =====================================================================
    # INFORMATION TAB
    # =====================================================================
    with tab_info:
        st.markdown("---")
        
        st.markdown("""
        ### About the Application
        
        **Cost Calculator - Immunobiological Medicines**
        
        Tool developed for healthcare professionals working with immunobiological medicines.
        
        #### Available Medicines
        
        - **Remicade** (Infliximab) - TNF-α Inhibitor
        - **Humira** (Adalimumab) - TNF-α Inhibitor
        - **Skyrizi** (Risankizumab) - IL-23 Inhibitor
        - **Stelara** (Ustekinumab) - IL-12/23 Inhibitor
        
        #### Covered Indications
        
        - Rheumatoid Arthritis
        - Psoriatic Arthritis
        - Plaque Psoriasis
        - Crohn's Disease
        - Ulcerative/Inflammatory Bowel Disease
        - Ankylosing Spondylitis
        - And others
        
        #### Features
        
        ✅ Calculations based on package insert posologies
        ✅ Support for weight-based dosing
        ✅ Flexible price management
        ✅ Calculation history
        ✅ Modular and scalable architecture
        
        ---
        
        **Developed with Python, Streamlit, OOP and SOLID principles**
        """)


if __name__ == "__main__":
    main()
