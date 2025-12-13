"""
Cost Calculator - Immunobiological Medicines
======================================================

Streamlit application for calculating total treatment cost with immunobiological
medicines, considering doses, posologies and indications described in package inserts.

Architecture: OOP with SOLID principles
Language: Python
"""

import streamlit as st
import json
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import pandas as pd


# ============================================================================
# DATA MODELS (Data Classes)
# ============================================================================

@dataclass
class Presentation:
    """Represents a medicine presentation with dose and pharmaceutical form"""
    name: str
    dose: float
    dose_unit: str
    volume: float
    volume_unit: str
    route_of_administration: str
    unit_price: float


@dataclass
class Posology:
    """Defines the posology for a specific indication"""
    indication: str
    dose_mg_kg: Optional[float]  # For weight-based calculations
    fixed_dose_mg: Optional[float]  # For fixed doses
    interval_days: int  # Days between applications
    induction_weeks: List[int]  # Induction weeks (0, 2, 6, etc)
    number_induction_applications: Optional[int] = None
    number_maintenance_applications: Optional[int] = None


# ============================================================================
# INTERFACES (Abstract Base Classes)
# ============================================================================

class PriceRepository(ABC):
    """Interface for accessing medicine prices"""
    
    @abstractmethod
    def get_price(self, medicine: str, presentation: str) -> float:
        """Gets the price of a specific presentation"""
        pass
    
    @abstractmethod
    def update_price(self, medicine: str, presentation: str, new_price: float) -> None:
        """Updates the price of a presentation"""
        pass


class DoseCalculator(ABC):
    """Interface for calculating medicine doses"""
    
    @abstractmethod
    def calculate_total_dose(self, patient_weight: float, posology: Posology) -> float:
        """Calculates the total necessary dose"""
        pass
    
    @abstractmethod
    def calculate_presentations_needed(self, total_dose: float, presentation: Presentation) -> int:
        """Calculates quantity of presentations needed"""
        pass


class ReportGenerator(ABC):
    """Interface for generating calculation reports"""
    
    @abstractmethod
    def generate_summary(self) -> Dict:
        """Generates a summary of the calculations performed"""
        pass


# ============================================================================
# CONCRETE IMPLEMENTATIONS
# ============================================================================

class PriceRepositoryJSON(PriceRepository):
    """Implementation of price repository using JSON"""
    
    def __init__(self, price_data: Dict):
        """
        Initializes the repository with price data
        
        Args:
            price_data: Dictionary with structure {medicine: {presentation: price}}
        """
        self._prices = price_data
    
    def get_price(self, medicine: str, presentation: str) -> float:
        """Gets the price of a specific presentation"""
        medicine_lower = medicine.lower()
        if medicine_lower not in self._prices:
            raise ValueError(f"Medicine '{medicine}' not found")
        
        if presentation not in self._prices[medicine_lower]:
            raise ValueError(f"Presentation '{presentation}' not found for {medicine}")
        
        return float(self._prices[medicine_lower][presentation])
    
    def update_price(self, medicine: str, presentation: str, new_price: float) -> None:
        """Updates the price of a presentation"""
        medicine_lower = medicine.lower()
        if medicine_lower not in self._prices:
            self._prices[medicine_lower] = {}
        
        self._prices[medicine_lower][presentation] = float(new_price)
    
    def get_all_prices(self) -> Dict:
        """Returns all stored prices"""
        return self._prices.copy()


class BaseDoseCalculator(DoseCalculator):
    """Base implementation for dose calculation"""
    
    def calculate_total_dose(self, patient_weight: float, posology: Posology) -> float:
        """
        Calculates the total necessary dose based on weight or fixed dose
        
        Args:
            patient_weight: Patient weight in kg
            posology: Posology data
            
        Returns:
            Total dose in mg
        """
        # Priority: fixed dose > dose per kg
        if posology.fixed_dose_mg is not None:
            return posology.fixed_dose_mg
        
        if posology.dose_mg_kg is not None:
            return posology.dose_mg_kg * patient_weight
        
        raise ValueError("Posology without defined dose")
    
    def calculate_presentations_needed(self, total_dose: float, presentation: Presentation) -> int:
        """
        Calculates quantity of presentations needed
        
        Args:
            total_dose: Total necessary dose in mg
            presentation: Medicine presentation
            
        Returns:
            Quantity of presentations needed (rounded up)
        """
        if presentation.dose <= 0:
            raise ValueError("Presentation dose must be positive")
        
        quantity = total_dose / presentation.dose
        # Round up since you cannot use half a presentation
        return int(quantity) if quantity == int(quantity) else int(quantity) + 1


class TreatmentCostCalculator:
    """Calculates the total cost of treatment with immunobiological medicines"""
    
    def __init__(self, 
                 price_repository: PriceRepository,
                 dose_calculator: DoseCalculator):
        """
        Initializes the cost calculator
        
        Args:
            price_repository: Price repository implementation
            dose_calculator: Dose calculator implementation
        """
        self._price_repository = price_repository
        self._dose_calculator = dose_calculator
        self._calculation_history: List[Dict] = []
    
    def calculate_full_treatment_cost(self,
                                      medicine: str,
                                      presentation_name: str,
                                      presentation: Presentation,
                                      patient_weight: float,
                                      posology: Posology,
                                      duration_weeks: int) -> Dict:
        """
        Calculates the complete cost of a treatment cycle
        
        Args:
            medicine: Medicine name
            presentation_name: Presentation identifier
            presentation: Presentation object
            patient_weight: Patient weight in kg
            posology: Posology data
            duration_weeks: Total treatment duration in weeks
            
        Returns:
            Dictionary with calculation details
        """
        # Calculate necessary dose
        dose_per_application = self._dose_calculator.calculate_total_dose(
            patient_weight, posology
        )
        
        # Calculate number of applications in the period
        num_applications = self._calculate_number_of_applications(
            duration_weeks, posology
        )
        
        # Total period dose
        total_period_dose = dose_per_application * num_applications
        
        # Presentations needed
        presentations_needed = self._dose_calculator.calculate_presentations_needed(
            total_period_dose, presentation
        )
        
        # Unit price
        unit_price = self._price_repository.get_price(medicine, presentation_name)
        
        # Total cost
        total_cost = unit_price * presentations_needed
        
        # Build result
        result = {
            "medicine": medicine,
            "presentation": presentation_name,
            "patient_weight_kg": patient_weight,
            "dose_per_application_mg": dose_per_application,
            "number_of_applications": num_applications,
            "total_period_dose_mg": total_period_dose,
            "presentations_needed": presentations_needed,
            "presentation_dose_mg": presentation.dose,
            "unit_price": unit_price,
            "total_cost": total_cost,
            "cost_per_application": total_cost / num_applications if num_applications > 0 else 0,
            "duration_weeks": duration_weeks,
            "calculation_date": datetime.now().strftime("%m/%d/%Y %H:%M")
        }
        
        # Store in history
        self._calculation_history.append(result)
        
        return result
    
    def _calculate_number_of_applications(self, duration_weeks: int, posology: Posology) -> int:
        """
        Calculates the number of applications in a period
        
        Args:
            duration_weeks: Total duration in weeks
            posology: Posology data
            
        Returns:
            Total number of applications
        """
        # Induction weeks
        num_induction = len(posology.induction_weeks)
        
        # Remaining weeks after induction
        last_induction_week = max(posology.induction_weeks) if posology.induction_weeks else 0
        maintenance_weeks = max(0, duration_weeks - last_induction_week)
        
        # Applications in maintenance
        if maintenance_weeks > 0 and posology.interval_days > 0:
            num_maintenance = maintenance_weeks * 7 // posology.interval_days
        else:
            num_maintenance = 0
        
        return num_induction + num_maintenance
    
    def get_history(self) -> List[Dict]:
        """Returns the history of performed calculations"""
        return self._calculation_history.copy()
    
    def clear_history(self) -> None:
        """Clears the calculation history"""
        self._calculation_history.clear()


class CalculationReportGenerator(ReportGenerator):
    """Generates reports of performed calculations"""
    
    def __init__(self, performed_calculation: Dict):
        """
        Initializes the report generator
        
        Args:
            performed_calculation: Dictionary with calculation result
        """
        self._calculation = performed_calculation
    
    def generate_summary(self) -> Dict:
        """Generates a structured summary of the calculation"""
        return {
            "title": "Cost Calculation Summary",
            "medicine": self._calculation["medicine"],
            "indicators": {
                "patient_weight": f"{self._calculation['patient_weight_kg']:.2f} kg",
                "application_dose": f"{self._calculation['dose_per_application_mg']:.2f} mg",
                "number_of_applications": self._calculation["number_of_applications"],
                "presentations_needed": self._calculation["presentations_needed"]
            },
            "costs": {
                "unit_price": f"R$ {self._calculation['unit_price']:.2f}",
                "total_cost": f"R$ {self._calculation['total_cost']:.2f}",
                "cost_per_application": f"R$ {self._calculation['cost_per_application']:.2f}"
            },
            "date": self._calculation["calculation_date"]
        }
    
    def generate_comparative_table(self, other_calculations: List[Dict]) -> pd.DataFrame:
        """
        Generates a comparative table with multiple calculations
        
        Args:
            other_calculations: List of other calculations for comparison
            
        Returns:
            DataFrame with comparison
        """
        data = [self._calculation] + other_calculations
        
        df = pd.DataFrame([{
            "Medicine": d["medicine"],
            "Presentation": d["presentation"],
            "Weight (kg)": d["patient_weight_kg"],
            "Applications": d["number_of_applications"],
            "Presentations": d["presentations_needed"],
            "Unit Price": f"R$ {d['unit_price']:.2f}",
            "Total Cost": f"R$ {d['total_cost']:.2f}",
            "Cost/Application": f"R$ {d['cost_per_application']:.2f}"
        } for d in data])
        
        return df


class MedicineManager:
    """Manages the database of medicines and their presentations"""
    
    def __init__(self):
        """Initializes the manager with available medicines"""
        self._medicines = self._initialize_medicines()
    
    def _initialize_medicines(self) -> Dict[str, Dict]:
        """Initializes the medicine structure"""
        return {
            "Remicade": {
                "active_ingredient": "Infliximab",
                "presentations": {
                    "lyophilized_powder_100mg": Presentation(
                        name="Lyophilized Powder 100mg",
                        dose=100,
                        dose_unit="mg",
                        volume=10,
                        volume_unit="mL",
                        route_of_administration="IV",
                        unit_price=0.0  # Will be filled from repository
                    )
                },
                "indications": [
                    "Rheumatoid Arthritis",
                    "Ankylosing Spondylitis",
                    "Psoriatic Arthritis",
                    "Plaque Psoriasis",
                    "Crohn's Disease",
                    "Fistulizing Crohn's Disease",
                    "Ulcerative Colitis"
                ]
            },
            "Humira": {
                "active_ingredient": "Adalimumab",
                "presentations": {
                    "20mg_syringe": Presentation(
                        name="Syringe 20mg/0.2mL",
                        dose=20,
                        dose_unit="mg",
                        volume=0.2,
                        volume_unit="mL",
                        route_of_administration="SC",
                        unit_price=0.0
                    ),
                    "40mg_syringe": Presentation(
                        name="Syringe 40mg/0.4mL",
                        dose=40,
                        dose_unit="mg",
                        volume=0.4,
                        volume_unit="mL",
                        route_of_administration="SC",
                        unit_price=0.0
                    ),
                    "80mg_pen": Presentation(
                        name="Pen 80mg/0.8mL",
                        dose=80,
                        dose_unit="mg",
                        volume=0.8,
                        volume_unit="mL",
                        route_of_administration="SC",
                        unit_price=0.0
                    )
                },
                "indications": [
                    "Rheumatoid Arthritis",
                    "Psoriatic Arthritis",
                    "Ankylosing Spondylitis",
                    "Crohn's Disease",
                    "Ulcerative Colitis",
                    "Plaque Psoriasis",
                    "Hidradenitis Suppurativa",
                    "Uveitis"
                ]
            },
            "Skyrizi": {
                "active_ingredient": "Risankizumab",
                "presentations": {
                    "75mg_syringe": Presentation(
                        name="Syringe 75mg/0.83mL",
                        dose=75,
                        dose_unit="mg",
                        volume=0.83,
                        volume_unit="mL",
                        route_of_administration="SC",
                        unit_price=0.0
                    ),
                    "150mg_pen": Presentation(
                        name="Pen 150mg/1mL",
                        dose=150,
                        dose_unit="mg",
                        volume=1,
                        volume_unit="mL",
                        route_of_administration="SC",
                        unit_price=0.0
                    ),
                    "600mg_vial_iv": Presentation(
                        name="Vial 600mg/10mL (IV)",
                        dose=600,
                        dose_unit="mg",
                        volume=10,
                        volume_unit="mL",
                        route_of_administration="IV",
                        unit_price=0.0
                    )
                },
                "indications": [
                    "Plaque Psoriasis",
                    "Psoriatic Arthritis",
                    "Crohn's Disease",
                    "Ulcerative Colitis"
                ]
            },
            "Stelara": {
                "active_ingredient": "Ustekinumab",
                "presentations": {
                    "45mg_syringe": Presentation(
                        name="Syringe 45mg/0.5mL",
                        dose=45,
                        dose_unit="mg",
                        volume=0.5,
                        volume_unit="mL",
                        route_of_administration="SC",
                        unit_price=0.0
                    ),
                    "130mg_vial_iv": Presentation(
                        name="Vial 130mg/26mL (IV)",
                        dose=130,
                        dose_unit="mg",
                        volume=26,
                        volume_unit="mL",
                        route_of_administration="IV",
                        unit_price=0.0
                    )
                },
                "indications": [
                    "Plaque Psoriasis",
                    "Psoriatic Arthritis",
                    "Crohn's Disease",
                    "Ulcerative Colitis"
                ]
            }
        }
    
    def get_medicines(self) -> List[str]:
        """Returns list of available medicines"""
        return list(self._medicines.keys())
    
    def get_presentations(self, medicine: str) -> Dict:
        """Returns presentations of a medicine"""
        if medicine not in self._medicines:
            raise ValueError(f"Medicine '{medicine}' not found")
        return self._medicines[medicine]["presentations"]
    
    def get_indications(self, medicine: str) -> List[str]:
        """Returns indications of a medicine"""
        if medicine not in self._medicines:
            raise ValueError(f"Medicine '{medicine}' not found")
        return self._medicines[medicine]["indications"]
    
    def get_complete_medicine(self, medicine: str) -> Dict:
        """Returns all data of a medicine"""
        if medicine not in self._medicines:
            raise ValueError(f"Medicine '{medicine}' not found")
        return self._medicines[medicine]
