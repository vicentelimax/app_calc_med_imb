# 📐 Technical Documentation - Architecture

## Architecture Overview

This document describes the architecture of the immunobiological medicine cost calculation system, implemented with **Object-Oriented Programming (OOP)** and **SOLID Principles**.

---

## Class Diagram

```markdown
┌─────────────────────────────────────┐
│         MODELS (Data Classes)       │
├─────────────────────────────────────┤
│                                     │
│  ┌──────────────────────────────┐   │
│  │      Presentation            │   │
│  ├──────────────────────────────┤   │
│  │ - name: str                  │   │
│  │ - dose: float                │   │
│  │ - dose_unit: str             │   │
│  │ - volume: float              │   │
│  │ - volume_unit: str           │   │
│  │ - route_of_administration: str│  │
│  │ - unit_price: float          │   │
│  └──────────────────────────────┘   │
│                                     │
│  ┌──────────────────────────────┐   │
│  │  Posology                    │   │
│  ├──────────────────────────────┤   │
│  │ - indication: str            │   │
│  │ - dose_mg_kg: Optional[float]│   │
│  │ - fixed_dose_mg: Optional[float]  │
│  │ - interval_days: int         │   │
│  │ - induction_weeks: List[int] │   │
│  │ - number_applications_*: int │   │
│  └──────────────────────────────┘   │
│                                     │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│   INTERFACES (Abstract Classes)     │
├─────────────────────────────────────┤
│                                     │
│  ┌──────────────────────────────┐   │
│  │   PriceRepository (ABC)      │   │
│  ├──────────────────────────────┤   │
│  │ + get_price()                │   │
│  │ + update_price()             │   │
│  └──────────────────────────────┘   │
│           ▲                          │
│           │                          │
│           │ implements              │
│  ┌────────┴────────────────────────┐ │
│  │  PriceRepositoryJSON            │ │
│  ├─────────────────────────────────┤ │
│  │ - _prices: Dict                 │ │
│  ├─────────────────────────────────┤ │
│  │ + get_price()                   │ │
│  │ + update_price()                │ │
│  │ + get_all_prices()              │ │
│  └─────────────────────────────────┘ │
│                                     │
│  ┌──────────────────────────────┐   │
│  │   DoseCalculator (ABC)       │   │
│  ├──────────────────────────────┤   │
│  │ + calculate_total_dose()     │   │
│  │ + calculate_presentations_*()│   │
│  └──────────────────────────────┘   │
│           ▲                          │
│           │                          │
│           │ implements              │
│  ┌────────┴────────────────────────┐ │
│  │   BaseDoseCalculator            │ │
│  ├─────────────────────────────────┤ │
│  │ + calculate_total_dose()        │ │
│  │ + calculate_presentations_*(...)│ │
│  └─────────────────────────────────┘ │
│                                     │
│  ┌──────────────────────────────┐   │
│  │   ReportGenerator (ABC)      │   │
│  ├──────────────────────────────┤   │
│  │ + generate_summary()         │   │
│  └──────────────────────────────┘   │
│           ▲                          │
│           │                          │
│           │ implements              │
│  ┌────────┴────────────────────────┐ │
│  │  CalculationReportGenerator     │ │
│  ├─────────────────────────────────┤ │
│  │ - _calculation: Dict            │ │
│  ├─────────────────────────────────┤ │
│  │ + generate_summary()            │ │
│  │ + generate_comparative_table()  │ │
│  └─────────────────────────────────┘ │
│                                     │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│      CONCRETE CLASSES               │
├─────────────────────────────────────┤
│                                     │
│  ┌──────────────────────────────┐   │
│  │ TreatmentCostCalculator      │   │
│  ├──────────────────────────────┤   │
│  │ - _price_repository          │   │
│  │ - _dose_calculator           │   │
│  │ - _calculation_history       │   │
│  ├──────────────────────────────┤   │
│  │ + calculate_full_treatment_*()│  │
│  │ + _calculate_number_*()      │   │
│  │ + get_history()              │   │
│  │ + clear_history()            │   │
│  └──────────────────────────────┘   │
│                                     │
│  ┌──────────────────────────────┐   │
│  │ MedicineManager              │   │
│  ├──────────────────────────────┤   │
│  │ - _medicines: Dict           │   │
│  ├──────────────────────────────┤   │
│  │ + _initialize_medicines()    │   │
│  │ + get_medicines()            │   │
│  │ + get_presentations()        │   │
│  │ + get_indications()          │   │
│  │ + get_medicine_*()           │   │
│  └──────────────────────────────┘   │
│                                     │
└─────────────────────────────────────┘
```

---

## Class Descriptions

### 1. Models (Data Classes)

#### **Presentation**
Represents a physical presentation of a medicine with dose and characteristics.

```python
@dataclass
class Presentation:
    name: str                  # Ex: "Syringe 40mg/0.4mL"
    dose: float                # Ex: 40.0
    dose_unit: str             # Ex: "mg"
    volume: float              # Ex: 0.4
    volume_unit: str           # Ex: "mL"
    route_of_administration: str  # Ex: "SC" (subcutaneous) or "IV" (intravenous)
    unit_price: float          # Ex: 1200.00
```

#### **Posology**
Defines how a medicine is dosed for a specific indication.

```python
@dataclass
class Posology:
    indication: str                    # Ex: "Rheumatoid Arthritis"
    dose_mg_kg: Optional[float]        # Ex: 3.0 (mg per kg of weight)
    fixed_dose_mg: Optional[float]     # Ex: 40.0 (fixed dose)
    interval_days: int                 # Ex: 14 (days between applications)
    induction_weeks: List[int]         # Ex: [0, 2, 6] (induction weeks)
    number_induction_applications: Optional[int]
    number_maintenance_applications: Optional[int]
```

---

### 2. Interfaces (Abstract Base Classes)

#### **PriceRepository**
Interface for accessing medicine prices.

```python
class PriceRepository(ABC):
    @abstractmethod
    def get_price(self, medicine: str, presentation: str) -> float:
        """Gets the price of a specific presentation"""
        pass
    
    @abstractmethod
    def update_price(self, medicine: str, presentation: str, new_price: float) -> None:
        """Updates the price of a presentation"""
        pass
```

**Responsibility:** Abstract the source of price data.

**Benefits:**
- Easy to switch from JSON to API
- Testable with mocks
- Follows Interface Segregation Principle

---

#### **DoseCalculator**
Interface for calculating medicine doses.

```python
class DoseCalculator(ABC):
    @abstractmethod
    def calculate_total_dose(self, patient_weight: float, posology: Posology) -> float:
        """Calculates the total necessary dose"""
        pass
    
    @abstractmethod
    def calculate_presentations_needed(self, total_dose: float, presentation: Presentation) -> int:
        """Calculates quantity of presentations needed"""
        pass
```

**Responsibility:** Abstract dose calculation algorithms.

**Benefits:**
- Allows multiple calculation strategies
- Facilitates unit testing
- Follows Strategy Pattern

---

#### **ReportGenerator**
Interface for generating reports.

```python
class ReportGenerator(ABC):
    @abstractmethod
    def generate_summary(self) -> Dict:
        """Generates a structured summary of the calculation"""
        pass
```

---

### 3. Concrete Implementations

#### **PriceRepositoryJSON**
Implementation that stores prices in a JSON file.

```python
class PriceRepositoryJSON(PriceRepository):
    def __init__(self, price_data: Dict):
        self._prices = price_data
    
    def get_price(self, medicine: str, presentation: str) -> float:
        # Search logic with validation
        pass
    
    def update_price(self, medicine: str, presentation: str, new_price: float) -> None:
        # Update internal structure
        pass
```

**Characteristics:**
- Validation of medicines and presentations
- Case-insensitive for medicines
- Returns copy to prevent mutations

---

#### **BaseDoseCalculator**
Basic implementation of dose calculation.

```python
class BaseDoseCalculator(DoseCalculator):
    def calculate_total_dose(self, patient_weight: float, posology: Posology) -> float:
        # Priority: fixed dose > dose mg/kg
        if posology.fixed_dose_mg is not None:
            return posology.fixed_dose_mg
        
        if posology.dose_mg_kg is not None:
            return posology.dose_mg_kg * patient_weight
        
        raise ValueError("Posology without defined dose")
```

**Logic:**
1. If there is a fixed dose, use it
2. Otherwise, calculate by kg of weight
3. Validate if there is a defined dose

---

#### **TreatmentCostCalculator**
Orchestrates the calculations of the complete treatment cost.

```python
class TreatmentCostCalculator:
    def __init__(self, price_repository: PriceRepository, 
                 dose_calculator: DoseCalculator):
        self._price_repository = price_repository
        self._dose_calculator = dose_calculator
        self._calculation_history: List[Dict] = []
```

**Responsibilities:**
- Coordinate calculations
- Maintain history
- Return structured result

**Calculation Flow:**

```
1. calculate_full_treatment_cost()
    ↓
2. _dose_calculator.calculate_total_dose()
    ↓
3. _calculate_number_of_applications()
    ↓
4. Calculate total_period_dose
    ↓
5. _dose_calculator.calculate_presentations_needed()
    ↓
6. _price_repository.get_price()
    ↓
7. Calculate total_cost
    ↓
8. Store in history
    ↓
9. Return result
```

---

#### **MedicineManager**
Manages the medicine catalog.

```python
class MedicineManager:
    def _initialize_medicines(self) -> Dict[str, Dict]:
        return {
            "Remicade": {...},
            "Humira": {...},
            "Skyrizi": {...},
            "Stelara": {...}
        }
```

**Methods:**
- `get_medicines()` - List of names
- `get_presentations()` - Presentations of a medicine
- `get_indications()` - Clinical indications
- `get_complete_medicine()` - Complete data

---

## SOLID Principles

### 1. **Single Responsibility Principle (SRP)**

Each class has a single responsibility:

```python
# ✅ SRP applied

# PriceRepositoryJSON - responsible only for price access
class PriceRepositoryJSON(PriceRepository):
    def get_price(self, medicine: str, presentation: str) -> float:
        pass

# BaseDoseCalculator - responsible only for dose calculations
class BaseDoseCalculator(DoseCalculator):
    def calculate_total_dose(self, patient_weight: float, posology: Posology) -> float:
        pass

# TreatmentCostCalculator - responsible for orchestration
class TreatmentCostCalculator:
    def calculate_full_treatment_cost(self, ...) -> Dict:
        pass
```

### 2. **Open/Closed Principle (OCP)**

Classes open for extension, closed for modification:

```python
# ✅ OCP applied - easy to add new repository

class PriceRepositoryAPI(PriceRepository):
    """New implementation without modifying existing classes"""
    def get_price(self, medicine: str, presentation: str) -> float:
        # Implementation using API
        response = requests.get(f"{self.url}/prices/{medicine}")
        return response.json()[presentation]

# Usage maintains the same interface
def use_prices(repo: PriceRepository):
    price = repo.get_price("Humira", "40mg_syringe")
    # Works with both JSON and API
```

### 3. **Liskov Substitution Principle (LSP)**

Subclasses can substitute the base class without breaking code:

```python
# ✅ LSP applied

def process_repository(repo: PriceRepository):
    """Works with any PriceRepository implementation"""
    price = repo.get_price("Humira", "40mg_syringe")
    repo.update_price("Humira", "40mg_syringe", 1300.00)

# Works with:
# - PriceRepositoryJSON
# - PriceRepositoryAPI (if implemented)
# - PriceRepositoryDatabase (if implemented)
```

### 4. **Interface Segregation Principle (ISP)**

Specific interfaces instead of generic ones:

```python
# ✅ ISP applied

class PriceRepository(ABC):
    @abstractmethod
    def get_price(self, medicine: str, presentation: str) -> float:
        pass
    
    @abstractmethod
    def update_price(self, medicine: str, presentation: str, new_price: float) -> None:
        pass

# Small and well-defined interface, doesn't force unnecessary methods
```

### 5. **Dependency Inversion Principle (DIP)**

Depend on abstractions, not concrete implementations:

```python
# ✅ DIP applied

class TreatmentCostCalculator:
    def __init__(self, 
                 price_repository: PriceRepository,  # Abstraction
                 dose_calculator: DoseCalculator):   # Abstraction
        self._price_repository = price_repository
        self._dose_calculator = dose_calculator

# Usage
calculator = TreatmentCostCalculator(
    price_repository=PriceRepositoryJSON(data),    # Implementation
    dose_calculator=BaseDoseCalculator()           # Implementation
)

# Easy to swap implementations without modifying TreatmentCostCalculator
```

---

## Data Flow

```
┌─────────────────┐
│  UI Interface   │ (Streamlit)
│   (app.py)      │
└────────┬────────┘
         │
         │ input data
         ▼
┌──────────────────────────┐
│TreatmentCostCalculator   │
└────────┬────────┬────────┘
         │        │
    Uses │        │ Uses
         ▼        ▼
    ┌─────────┐ ┌──────────────┐
    │Price    │ │DoseCalculator│
    │Repository│ │              │
    └─────────┘ └──────────────┘
         │               │
    Reads│               │ Calculates
         ▼               ▼
    ┌─────────┐      ┌────────┐
    │prices   │      │ Doses  │
    │.json    │      │(mg/kg) │
    └────────┘      └────────┘
         │               │
         └───────┬───────┘
                 │
                 │ result
                 ▼
        ┌──────────────────┐
        │  Dict with Cost  │
        └─────────┬────────┘
                  │
              Stores in
              history
                  │
                  ▼
        ┌──────────────────┐
        │ReportGenerator   │
        │(render UI)       │
        └──────────────────┘
```

---

## Extensibility

### Example: Add New Price Repository

```python
from abc import ABC, abstractmethod
import requests

# 1. Create new implementation
class PriceRepositoryAPI(PriceRepository):
    """Fetches prices from a remote API"""
    
    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url
        self.api_key = api_key
    
    def get_price(self, medicine: str, presentation: str) -> float:
        """Gets price from API"""
        url = f"{self.base_url}/medicines/{medicine}/price"
        headers = {"Authorization": f"Bearer {self.api_key}"}
        response = requests.get(url, headers=headers)
        
        if response.status_code != 200:
            raise ValueError(f"Error fetching price: {response.text}")
        
        data = response.json()
        return float(data[presentation])
    
    def update_price(self, medicine: str, presentation: str, new_price: float) -> None:
        """Updates price in API"""
        url = f"{self.base_url}/medicines/{medicine}/price"
        headers = {"Authorization": f"Bearer {self.api_key}"}
        
        response = requests.put(
            url,
            headers=headers,
            json={presentation: new_price}
        )
        
        if response.status_code != 200:
            raise ValueError(f"Error updating price: {response.text}")

# 2. Use the new implementation
def create_calculator_with_api():
    repository = PriceRepositoryAPI(
        base_url="https://api.example.com",
        api_key="your_key_here"
    )
    dose_calculator = BaseDoseCalculator()
    return TreatmentCostCalculator(repository, dose_calculator)
```

### Example: Add New Dose Calculator

```python
class AdvancedDoseCalculator(DoseCalculator):
    """Implementation that supports adjustment by creatinine clearance"""
    
    def __init__(self, adjustment_table: Dict[str, float]):
        self.adjustment_table = adjustment_table
    
    def calculate_total_dose(self, patient_weight: float, posology: Posology) -> float:
        """Calculates dose with renal adjustment"""
        base_dose = super().calculate_total_dose(patient_weight, posology)
        
        # Apply renal adjustment if necessary
        # (custom logic here)
        
        return adjusted_dose
    
    def calculate_presentations_needed(self, total_dose: float, presentation: Presentation) -> int:
        return super().calculate_presentations_needed(total_dose, presentation)
```

---

## Unit Tests (Examples)

```python
import pytest
from imunobiologicals_calculator import *

def test_price_repository_json_get_price():
    """Tests price retrieval"""
    data = {
        "humira": {"40mg_syringe": 1200.00}
    }
    repo = PriceRepositoryJSON(data)
    
    price = repo.get_price("humira", "40mg_syringe")
    assert price == 1200.00

def test_calculator_dose_by_weight():
    """Tests dose calculation by kg"""
    calc = BaseDoseCalculator()
    posology = Posology(
        indication="Test",
        dose_mg_kg=2.0,
        fixed_dose_mg=None,
        interval_days=14,
        induction_weeks=[0]
    )
    
    dose = calc.calculate_total_dose(patient_weight=70.0, posology=posology)
    assert dose == 140.0

def test_calculator_presentations_needed():
    """Tests presentations calculation"""
    calc = BaseDoseCalculator()
    presentation = Presentation(
        name="Humira 40mg",
        dose=40,
        dose_unit="mg",
        volume=0.4,
        volume_unit="mL",
        route_of_administration="SC",
        unit_price=1200.00
    )
    
    # Needs 150mg, with 40mg presentation
    presentations = calc.calculate_presentations_needed(150.0, presentation)
    assert presentations == 4  # ceil(150/40) = 4

def test_full_treatment_cost_calculation():
    """Tests complete cost calculation"""
    price_data = {"humira": {"40mg_syringe": 1200.00}}
    repo = PriceRepositoryJSON(price_data)
    calc_dose = BaseDoseCalculator()
    calc_cost = TreatmentCostCalculator(repo, calc_dose)
    
    presentation = Presentation(
        name="Humira 40mg",
        dose=40,
        dose_unit="mg",
        volume=0.4,
        volume_unit="mL",
        route_of_administration="SC",
        unit_price=1200.00
    )
    
    posology = Posology(
        indication="RA",
        dose_mg_kg=None,
        fixed_dose_mg=40.0,
        interval_days=14,
        induction_weeks=[0]
    )
    
    result = calc_cost.calculate_full_treatment_cost(
        medicine="Humira",
        presentation_name="40mg_syringe",
        presentation=presentation,
        patient_weight=70.0,
        posology=posology,
        duration_weeks=12
    )
    
    assert result["total_cost"] > 0
    assert result["number_of_applications"] > 0
    assert result["presentations_needed"] > 0
```

---

## Performance

### Implemented Optimizations

1. **Streamlit Caching**
   ```python
   @st.cache_resource
   def load_price_repository():
       # Loaded only once during session
   ```

2. **Lazy Loading**
   - Medicines loaded on demand
   - Prices loaded via repository

3. **Memory**
   - Use of dataclasses for efficiency
   - Data copy only when necessary

---

## Scalability

### Patterns for Growth

1. **Multiple Price Repositories**
   - Local JSON
   - Remote API
   - Database

2. **Multiple Calculations**
   - Simple dose
   - Dose with renal adjustments
   - Pediatric dose

3. **Multiple Report Generators**
   - Executive summary
   - Detailed with tables
   - Comparative graphs

---

## Conclusion

The architecture was designed to be:
- ✅ **Modular** - Independent components
- ✅ **Scalable** - Easy to add medicines and calculations
- ✅ **Testable** - Isolated components
- ✅ **Maintainable** - Clear and organized code
- ✅ **Extensible** - New behaviors without breaking existing code
