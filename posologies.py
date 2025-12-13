"""
STANDARD POSOLOGIES MODULE
===========================

Contains standard treatment posologies based on official package inserts
for all supported immunobiological medicines and their indications.
"""

from typing import Dict, Optional
from imunobiologicals_calculator import Posology


def get_standard_posologies(medicine: str, indication: str) -> Optional[Posology]:
    """
    Returns standard posologies based on package insert information
    
    Args:
        medicine: Medicine name
        indication: Clinical indication
        
    Returns:
        Object with posology data or None if not found
    """
    posologies: Dict[str, Dict[str, Posology]] = {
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
