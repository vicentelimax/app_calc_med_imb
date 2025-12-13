"""
UI COMPONENTS MODULE
====================

Contains all Streamlit UI rendering functions for the application interface,
including panels for input, results, prices management, and history display.
"""

import streamlit as st
import pandas as pd
from typing import Dict, Optional
from datetime import datetime

from imunobiologicals_calculator import Posology
from util import load_price_repository, get_medicine_manager, get_calculator, format_currency
from posologies import get_standard_posologies
import config as cfg


# ============================================================================
# HEADER COMPONENT
# ============================================================================

def render_header() -> None:
    """Renders the application header with title and date"""
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.title("💊 Cost Calculator")
        st.markdown("**Immunobiological Medicines** | Calculate treatment doses and costs")
    
    with col2:
        st.markdown("---")
        st.caption(f"Date: {datetime.now().strftime('%m/%d/%Y')}")


# ============================================================================
# INPUT PANEL COMPONENT
# ============================================================================

def render_input_panel() -> Dict:
    """
    Renders the data input panel for medicine selection and parameters
    
    Returns:
        Dictionary with input data from the user
    """
    st.markdown("### 📋 Input Data")
    
    col1, col2, col3 = st.columns(cfg.COLUMNS_INPUT_PANEL)
    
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
    
    col1, col2, col3 = st.columns(cfg.COLUMNS_INPUT_PANEL)
    
    with col1:
        patient_weight = st.number_input(
            "Patient weight (kg)",
            min_value=cfg.PATIENT_WEIGHT_MIN,
            max_value=cfg.PATIENT_WEIGHT_MAX,
            value=cfg.PATIENT_WEIGHT_DEFAULT,
            step=1.0,
            help="Required for weight-based dose calculations"
        )
    
    with col2:
        duration_weeks = st.number_input(
            "Treatment duration (weeks)",
            min_value=cfg.TREATMENT_DURATION_MIN,
            max_value=cfg.TREATMENT_DURATION_MAX,
            value=cfg.TREATMENT_DURATION_DEFAULT,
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


# ============================================================================
# CUSTOM POSOLOGY COMPONENT
# ============================================================================

def render_custom_posology(medicine: str, indication: str) -> Posology:
    """
    Renders the panel for posology customization
    
    Args:
        medicine: Selected medicine name
        indication: Selected clinical indication
        
    Returns:
        Posology object with custom parameters
    """
    st.markdown("### ⚙️ Posology Customization")
    
    standard_posology = get_standard_posologies(medicine, indication)
    
    col1, col2, col3 = st.columns(cfg.COLUMNS_INPUT_PANEL)
    
    with col1:
        dose_mg_kg = st.number_input(
            "Dose (mg/kg)",
            min_value=cfg.DOSE_MG_KG_MIN,
            max_value=cfg.DOSE_MG_KG_MAX,
            value=standard_posology.dose_mg_kg if standard_posology and standard_posology.dose_mg_kg else 0.0,
            step=0.5,
            help="Leave 0 if using fixed dose"
        )
    
    with col2:
        fixed_dose = st.number_input(
            "Fixed dose (mg)",
            min_value=cfg.FIXED_DOSE_MIN,
            max_value=cfg.FIXED_DOSE_MAX,
            value=standard_posology.fixed_dose_mg if standard_posology and standard_posology.fixed_dose_mg else 0.0,
            step=5.0,
            help="Leave 0 if using weight-based dose"
        )
    
    with col3:
        interval_days = st.number_input(
            "Interval between doses (days)",
            min_value=cfg.INTERVAL_DAYS_MIN,
            max_value=cfg.INTERVAL_DAYS_MAX,
            value=standard_posology.interval_days if standard_posology else cfg.INTERVAL_DAYS_DEFAULT,
            step=1
        )
    
    return Posology(
        indication=indication,
        dose_mg_kg=dose_mg_kg if dose_mg_kg > 0 else None,
        fixed_dose_mg=fixed_dose if fixed_dose > 0 else None,
        interval_days=interval_days,
        induction_weeks=[0, 2, 6]  # Simplified standard
    )


# ============================================================================
# CALCULATION RESULT COMPONENT
# ============================================================================

def render_calculation_result(result: Dict) -> None:
    """
    Renders the calculation result with metrics, details, and cost analysis
    
    Args:
        result: Dictionary with calculation result data
    """
    st.markdown("### ✅ Calculation Result")
    
    # Main metrics
    col1, col2, col3, col4 = st.columns(cfg.COLUMNS_METRICS)
    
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
    
    col1, col2 = st.columns(cfg.COLUMNS_DETAILS)
    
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


# ============================================================================
# PRICE MANAGER COMPONENT
# ============================================================================

def render_price_manager() -> None:
    """Renders the price management interface with view and edit tabs"""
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
            step=cfg.PRICE_STEP
        )
        
        if st.button("💾 Save Price", use_container_width=True):
            repositorio.update_price(medicamento_editar, apresentacao_editar, novo_preco)
            
            # Update JSON file
            with open("precos.json", "w", encoding="utf-8") as f:
                json.dump(repositorio.get_all_prices(), f, indent=2, ensure_ascii=False)
            
            st.success(f"✅ Price updated to {format_currency(novo_preco)}")


# ============================================================================
# HISTORY COMPONENT
# ============================================================================

def render_history() -> None:
    """Renders the calculation history with ability to clear"""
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
# INFORMATION TAB COMPONENT
# ============================================================================

def render_information() -> None:
    """Renders the information tab with application details"""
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
