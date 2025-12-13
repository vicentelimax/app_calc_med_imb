"""
STREAMLIT APPLICATION - Cost Calculator for Immunobiological Medicines
========================================================================

Interactive interface for calculating treatment costs with immunobiological
medicines using the OOP architecture implemented.

This module orchestrates the main application flow, combining utility functions,
UI components, and business logic into a cohesive web application.

Execute with: streamlit run app.py
"""

import streamlit as st
from imunobiologicals_calculator import Posology

# Import configuration
import config as cfg
from config import configure_page, apply_custom_styling

# Import utility functions
from util import load_price_repository, get_medicine_manager, get_calculator, initialize_session_state

# Import UI components
from ui_components import (
    render_header,
    render_input_panel,
    render_custom_posology,
    render_calculation_result,
    render_price_manager,
    render_history,
    render_information
)

# Import posologies
from posologies import get_standard_posologies

# ============================================================================
# APPLICATION CONFIGURATION
# ============================================================================

configure_page()
apply_custom_styling()


# ============================================================================
# MAIN APPLICATION FUNCTION
# ============================================================================

def main() -> None:
    """Main function that orchestrates the application flow"""
    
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
        if input_data["modo_calculo"] == "Custom":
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
        render_information()


if __name__ == "__main__":
    main()
