# 🔧 QUICK GUIDE - HOW TO ADD NEW MEDICINES

## Scenario: Add a new medicine (ex: Alternative Risankizumab)

### Step 1: Update `prices.json`

```json
{
  "remicade": {
    "lyophilized_powder_100mg": 3500.00
  },
  "humira": {
    "20mg_syringe": 800.00,
    "40mg_syringe": 1200.00,
    "80mg_pen": 2000.00
  },
  "newmedicine": {
    "presentation_1": 2000.00,
    "presentation_2": 3000.00
  }
}
```

### Step 2: Add to `MedicineManager` in `imunobiologicals_calculator.py`

Locate the `_initialize_medicines()` method and add:

```python
"NewMedicine": {
    "active_ingredient": "Name of Active Ingredient",
    "presentations": {
        "presentation_1": Presentation(
            name="Syringe 100mg/0.5mL",
            dose=100,
            dose_unit="mg",
            volume=0.5,
            volume_unit="mL",
            route_of_administration="SC",  # SC or IV
            unit_price=0.0  # Filled automatically
        ),
        "presentation_2": Presentation(
            name="Pen 150mg/1mL",
            dose=150,
            dose_unit="mg",
            volume=1,
            volume_unit="mL",
            route_of_administration="SC",
            unit_price=0.0
        )
    },
    "indications": [
        "Plaque Psoriasis",
        "Psoriatic Arthritis",
        "Crohn's Disease"
    ]
}
```

### Step 3: Add Posologies in `app.py`

Locate the `get_standard_posologies()` function and add:

```python
"NewMedicine": {
    "Plaque Psoriasis": Posology(
        indication="Plaque Psoriasis",
        dose_mg_kg=None,
        fixed_dose_mg=150.0,
        interval_days=84,  # 12 weeks
        induction_weeks=[0, 4]
    ),
    "Crohn's Disease": Posology(
        indication="Crohn's Disease",
        dose_mg_kg=None,
        fixed_dose_mg=600.0,
        interval_days=84,
        induction_weeks=[0]
    )
}
```

---

## Scenario: Change a Medicine Price

### Option 1: Via Streamlit Interface

1. Execute: `streamlit run app.py`
2. Go to the "💰 Prices" tab
3. Select the medicine
4. Select the presentation
5. Type the new price
6. Click "💾 Save Price"

### Option 2: Edit `prices.json` directly

```json
{
  "humira": {
    "40mg_syringe": 1300.00  // Changed from 1200.00
  }
}
```

---

## Scenario: Implement New Calculation Strategy

Example: Calculation with renal function adjustment

### 1. Create new class that implements `DoseCalculator`

In `imunobiologicals_calculator.py`:

```python
class DoseCalculatorWithRenalAdjustment(DoseCalculator):
    """Calculates dose with renal function adjustment (creatinine clearance)"""
    
    def __init__(self, adjustment_table: Dict[str, float]):
        """
        Args:
            adjustment_table: Dictionary with clearance range and adjustment factor
            Example: {"30-60": 0.75, "60-90": 1.0, ">90": 1.0}
        """
        self.adjustment_table = adjustment_table
    
    def calculate_total_dose(self, patient_weight: float, posology: Posology) -> float:
        # Calculate base dose
        if posology.fixed_dose_mg is not None:
            base_dose = posology.fixed_dose_mg
        elif posology.dose_mg_kg is not None:
            base_dose = posology.dose_mg_kg * patient_weight
        else:
            raise ValueError("Posology without defined dose")
        
        # HERE: Apply renal adjustment
        # adjustment_factor = self._get_adjustment_factor(creatinine_clearance)
        # return base_dose * adjustment_factor
        
        return base_dose
    
    def calculate_presentations_needed(self, total_dose: float, presentation: Presentation) -> int:
        # Same logic as base class
        if presentation.dose <= 0:
            raise ValueError("Presentation dose must be positive")
        
        quantity = total_dose / presentation.dose
        return int(quantity) if quantity == int(quantity) else int(quantity) + 1
    
    def _get_adjustment_factor(self, creatinine_clearance: float) -> float:
        """Gets adjustment factor based on clearance"""
        # Implement logic here
        pass
```

### 2. Use the new calculator

```python
# In app.py or another context
table = {
    "30-60": 0.75,
    "60-90": 1.0,
    ">90": 1.0
}

renal_calculator = DoseCalculatorWithRenalAdjustment(table)
repository = load_price_repository()
cost_calc = TreatmentCostCalculator(repository, renal_calculator)

# Use normally
result = cost_calc.calculate_full_treatment_cost(...)
```

---

## Scenario: Implement New Price Repository

Example: Fetch prices from a database

### 1. Create new implementation of `PriceRepository`

```python
class PriceDatabaseRepository(PriceRepository):
    """Gets prices from a SQL database"""
    
    def __init__(self, connection_string: str):
        self.connection_string = connection_string
        self.connection = self._connect()
    
    def _connect(self):
        """Establishes database connection"""
        # import sqlite3
        # return sqlite3.connect(self.connection_string)
        pass
    
    def get_price(self, medicine: str, presentation: str) -> float:
        """Gets price from database"""
        try:
            cursor = self.connection.cursor()
            query = """
                SELECT price FROM prices 
                WHERE medicine = ? AND presentation = ?
            """
            cursor.execute(query, (medicine.lower(), presentation))
            result = cursor.fetchone()
            
            if result is None:
                raise ValueError(f"Price not found for {medicine} - {presentation}")
            
            return float(result[0])
        except Exception as e:
            raise RuntimeError(f"Error fetching price: {str(e)}")
    
    def update_price(self, medicine: str, presentation: str, new_price: float) -> None:
        """Updates price in database"""
        try:
            cursor = self.connection.cursor()
            query = """
                UPDATE prices SET price = ? 
                WHERE medicine = ? AND presentation = ?
            """
            cursor.execute(query, (new_price, medicine.lower(), presentation))
            self.connection.commit()
        except Exception as e:
            self.connection.rollback()
            raise RuntimeError(f"Error updating price: {str(e)}")
```

### 2. Use the new repository

```python
# Instead of:
# repository = PriceRepositoryJSON(data)

# Use:
repository = PriceDatabaseRepository("database.db")

# The rest of the code works the same!
calculator = TreatmentCostCalculator(repository, dose_calculator)
```

---

## Scenario: Add New Field to Presentation

Example: Add support for pre-filled syringes

### 1. Update `Presentation` dataclass

```python
from dataclasses import dataclass
from typing import Optional

@dataclass
class Presentation:
    name: str
    dose: float
    dose_unit: str
    volume: float
    volume_unit: str
    route_of_administration: str
    unit_price: float
    # NEW FIELD:
    is_prefilled_syringe: bool = False  # Default is False
    duration_days: Optional[int] = None  # Duration after reconstitution
```

### 2. Use the new field

```python
presentation = Presentation(
    name="Pre-filled syringe 100mg",
    dose=100,
    dose_unit="mg",
    volume=10,
    volume_unit="mL",
    route_of_administration="IV",
    unit_price=3000.0,
    is_prefilled_syringe=True,  # NEW
    duration_days=24  # NEW
)
```

---

## Checklist for Adding New Medicine

- [ ] Add prices in `prices.json`
- [ ] Add medicine in `MedicineManager._initialize_medicines()`
- [ ] Create `Presentation` for each pharmaceutical form
- [ ] Add clinical indications
- [ ] Add posologies in `get_standard_posologies()`
- [ ] Test via Streamlit interface
- [ ] Verify calculations manually
- [ ] Update documentation if necessary

---

## Useful Snippets

### Copy Existing Medicine

```python
# Copy Humira structure and adapt

humira = {
    "active_ingredient": "Adalimumab",
    "presentations": {
        "20mg_syringe": Presentation(...),
        "40mg_syringe": Presentation(...),
        "80mg_pen": Presentation(...)
    },
    "indications": [...]
}

# Modify as needed
new_medicine = humira.copy()
new_medicine["active_ingredient"] = "New Active Ingredient"
# ... etc
```

### Test New Implementation

```python
# Quick test script
if __name__ == "__main__":
    # Test of new medicine
    manager = MedicineManager()
    medicines = manager.get_medicines()
    
    print("Available medicines:", medicines)
    
    if "NewMedicine" in medicines:
        print("✅ New medicine registered!")
        
        indications = manager.get_indications("NewMedicine")
        print("Indications:", indications)
        
        presentations = manager.get_presentations("NewMedicine")
        print("Presentations:", list(presentations.keys()))
    else:
        print("❌ Error registering new medicine")
```

---

## Frequently Asked Questions

**Q: Where do I add a new medicine?**
A: In 3 places: `prices.json`, `MedicineManager` and `get_standard_posologies()`.

**Q: Do I need to restart Streamlit?**
A: Yes, after editing `prices.json` or modifying classes, restart with Ctrl+C and `streamlit run app.py`.

**Q: How do I test my new medicine?**
A: Access the interface, select the new medicine, enter a test weight and click "Calculate Cost".

**Q: Can I add medicine via the interface?**
A: Not yet, there is no interface for that. Edit the files and restart.

**Q: What is the exact format of the JSON?**
A: Key (medicine in lowercase) → presentation (snake_case) → price (float).

---

## Contact / Support

If you encounter problems:
1. Check the Streamlit logs (console)
2. Validate JSON syntax in `prices.json`
3. Confirm that medicine names are correct
4. Check documentation in `README.md` and `ARCHITECTURE.md`

---

**Version: 1.0 | Last Update: 2025**
