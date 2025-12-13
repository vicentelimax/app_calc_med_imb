"""
UTILITY FUNCTIONS MODULE
=========================

Contains utility functions for repository management, session handling,
formatting, and other helper operations.
"""

import streamlit as st
import json
from pathlib import Path
from typing import Optional
from imunobiologicals_calculator import (
    PriceRepositoryJSON,
    BaseDoseCalculator,
    TreatmentCostCalculator,
    MedicineManager
)


# ============================================================================
# REPOSITORY AND MANAGER FUNCTIONS
# ============================================================================

@st.cache_resource
def load_price_repository() -> PriceRepositoryJSON:
    """
    Loads prices from the JSON file in an optimized way
    
    Returns:
        Instance of the price repository
        
    Raises:
        FileNotFoundError: If precos.json is not found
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
        Instance of the MedicineManager
    """
    return MedicineManager()


@st.cache_resource
def get_calculator() -> TreatmentCostCalculator:
    """
    Gets the instance of the cost calculator
    
    Returns:
        Instance of the TreatmentCostCalculator
    """
    repository = load_price_repository()
    dose_calculator = BaseDoseCalculator()
    return TreatmentCostCalculator(repository, dose_calculator)


# ============================================================================
# SESSION STATE FUNCTIONS
# ============================================================================

def initialize_session_state() -> None:
    """
    Initializes session state variables for the Streamlit application
    """
    if "history" not in st.session_state:
        st.session_state.history = []
    
    if "last_loaded_prices" not in st.session_state:
        st.session_state.last_loaded_prices = {}


# ============================================================================
# FORMATTING FUNCTIONS
# ============================================================================

def format_currency(value: float) -> str:
    """
    Formats a numeric value as Brazilian currency (R$)
    
    Args:
        value: Numeric value to format
        
    Returns:
        Formatted currency string
    """
    return f"R$ {value:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
