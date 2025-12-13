"""
APPLICATION CONFIGURATION
==========================

Centralized configuration for the Streamlit application including
page settings, styling, and application constants.
"""

import streamlit as st


# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

def configure_page() -> None:
    """Configures the Streamlit page settings"""
    st.set_page_config(
        page_title="Immunobiological Calculator",
        page_icon="💊",
        layout="wide",
        initial_sidebar_state="expanded"
    )


# ============================================================================
# CUSTOM STYLING
# ============================================================================

def apply_custom_styling() -> None:
    """Applies custom CSS styling to the application"""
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
# APPLICATION CONSTANTS
# ============================================================================

# Maximum and minimum values for calculations
PATIENT_WEIGHT_MIN = 1.0
PATIENT_WEIGHT_MAX = 300.0
PATIENT_WEIGHT_DEFAULT = 70.0

TREATMENT_DURATION_MIN = 1
TREATMENT_DURATION_MAX = 104
TREATMENT_DURATION_DEFAULT = 12

DOSE_MG_KG_MIN = 0.0
DOSE_MG_KG_MAX = 20.0

FIXED_DOSE_MIN = 0.0
FIXED_DOSE_MAX = 2000.0

INTERVAL_DAYS_MIN = 1
INTERVAL_DAYS_MAX = 365
INTERVAL_DAYS_DEFAULT = 14

PRICE_STEP = 10.0

# UI Configuration
COLUMNS_INPUT_PANEL = 3
COLUMNS_METRICS = 4
COLUMNS_DETAILS = 2

# Application metadata
APP_NAME = "Immunobiological Calculator"
APP_DESCRIPTION = "Calculate treatment doses and costs"
APP_VERSION = "1.0.0"
