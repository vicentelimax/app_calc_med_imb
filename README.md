# 💊 Cost Calculator - Immunobiological Medicines

## About the Project

Interactive application built with **Python** and **Streamlit** for calculating treatment costs with immunobiological drugs.

The project uses: - **Object-oriented programming (OOP)** - **SOLID Principles** - **Dosages and treatment indications are from official labels, available on the Brazilian health agency website, [Bulário - Anvisa](https://www.gov.br/anvisa/pt-br/sistemas/bulario-eletronico)**.

------------------------------------------------------------------------

## Supported Medicines

| Medicine  | Active Ingredient | Route | Presentations                            |
|----------------|----------------------|----------------|-------------------|
| **Remicade** | Infliximab     | IV    | Powder 100mg                                 |
| **Humira**   | Adalimumab     | SC    | Syringe 20mg, 40mg / Pen 80mg         |
| **Skyrizi**  | Risankizumab  | SC/IV | Syringe 75mg, Pen 150mg, Vial 600mg |
| **Stelara**  | Ustekinumab   | SC/IV | Syringe 45mg, Vial 130mg               |

------------------------------------------------------------------------

## Clinical Indications Covered

- ✅ Rheumatoid Arthritis
- ✅ Psoriatic Arthritis
- ✅ Ankylosing Spondylitis
- ✅ Plaque Psoriasis
- ✅ Crohn's Disease
- ✅ Ulcerative Colitis/Inflammatory Bowel Disease
- ✅ Hidradenitis Suppurativa
- ✅ Uveitis

------------------------------------------------------------------------

## Architecture Overview

```markdown
┌─────────────────────────────────────────────────────┐
│         STREAMLIT APP (Interface)             │
│                    app.py                           │
└──────────────────────┬──────────────────────────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
        ▼              ▼              ▼
   ┌───────────┐ ┌──────────┐   ┌─────────┐
   │Repositório│ │Calculadora│ │Gerenciador│
   │  Preços   │ │  Doses    │ │ Mediciness│
   └───────────┘  └──────────┘   └─────────┘
        │              │              │
        └──────────────┼──────────────┘
                       │
        ┌──────────────▼──────────────┐
        │  ARQUITETURA POO + SOLID     │
        │  imunobiologicals_calculator.py │
        │          .py                 │
        └──────────────────────────────┘
```

------------------------------------------------------------------------

## File Structure

```markdown
project/
├── app.py                             # Streamlit application (interface)
├── imunobiologicals_calculator.py     # OOP architecture
├── prices.json                        # Price database (configurable)
├── requirements.txt                   # Project dependencies
└── README.md                          # This file
```


------------------------------------------------------------------------

## Installation Guide

### Prerequisites

- Python 3.8+
- pip or conda

### Steps

``` bash
# 1. Clone or download the project
cd imunobiological-calculator

# 2. Create a virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows

# 3. Install dependencies
pip install -r requirements.txt
```

### requirements.txt file

```markdown
streamlit>=1.28.0
pandas>=1.5.0
```

------------------------------------------------------------------------

## How to Use

### Running the Application

``` bash
streamlit run app.py
```

The application will open at `http://localhost:8501`

### Main Interface

#### 1️⃣ **Calculator Tab**

- Select the medicine
- Choose the presentation (pharmaceutical form)
- Enter the clinical indication
- Type the patient's weight (kg)
- Set the treatment duration (weeks)
- Choose to use standard posology (from package inserts) or custom
- Click **Calculate Cost**

**Result includes:** - Dose per application (mg) - Number of applications in the period - Presentations needed - Total and per-application cost - Detailed analysis

#### 2️⃣ **Prices Tab**

**View Prices:** - Table with all registered prices - Medicines and presentations

**Edit Prices:** - Select medicine and presentation - Enter the new price - Click **Save Price** - Data is persisted in `prices.json`

#### 3️⃣ **History Tab**

- View all calculations performed
- Table with details of each calculation
- Option to clear history

#### 4️⃣ **Information Tab**

- About the application
- List of medicines and indications
- Key features

------------------------------------------------------------------------

## OOP Architecture and SOLID Principles

### Implemented Patterns

#### 1. **Separation of Concerns (SoC)**

``` python
# Each class has a single responsibility
- Presentation           # Data model
- PriceRepository       # Price access
- DoseCalculator        # Dose calculation
- TreatmentCostCalculator  # Orchestration
- MedicineManager       # Medicine catalog
```

#### 2. **Dependency Injection**

``` python
# Dependency injection in constructor
calculator = TreatmentCostCalculator(
    price_repository=PriceRepositoryJSON(data),
    dose_calculator=BaseDoseCalculator()
)
```

#### 3. **Interface Segregation**

``` python
# Well-defined interfaces with ABC
class PriceRepository(ABC):
    @abstractmethod
    def get_price(self, medicine: str, presentation: str) -> float:
        pass
```

#### 4. **Open/Closed Principle**

``` python
# Easy to add new implementations without modifying existing ones
class PriceRepositoryAPI(PriceRepository):  # New implementation
    def get_price(self, medicine: str, presentation: str) -> float:
        # Implementation using API
        pass
```

#### 5. **Liskov Substitution**

``` python
# Any PriceRepository works in place of another
def use_repository(repo: PriceRepository):
    price = repo.get_price("Humira", "40mg_syringe")
```

------------------------------------------------------------------------

## Example of Programmatic Use

``` python
from imunobiologicals_calculator import (
    Presentation,
    Posology,
    PriceRepositoryJSON,
    BaseDoseCalculator,
    TreatmentCostCalculator
)
import json

# Load prices
with open("prices.json") as f:
    prices = json.load(f)

# Initialize components
repositorio = PriceRepositoryJSON(prices)
calculadora_dose = BaseDoseCalculator()
calculadora = TreatmentCostCalculator(repositorio, calculadora_dose)

# Define Medicines
humira_40mg = Presentation(
    name="Syringe 40mg/0.4mL",
    dose_mg=40,
    dose_unit="mg",
    volume_ml=0.4,
    volume_unit="mL",
    route="SC",
    unit_price=0.0
)

# Define posology
posologia_ar = Posology(
    indication="Rheumatoid Arthritis",
    dose_mg_kg=None,
    fixed_dose_mg=40.0,
    interval_days=14,
    induction_weeks=[0]
)

# Calculate
resultado = calculadora.calculate_full_treatment_cost(
    medicine="Humira",
    presentation_name="40mg_syringe",
    presentation=humira_40mg,
    patient_weight=70.0,
    posology=posologia_ar,
    duration_weeks=12
)

# Access result
print(f"Total Cost: R$ {resultado['custo_total']:.2f}")
print(f"Number of Applications: {resultado['numero_aplicacoes']}")
print(f"Presentations Needed: {resultado['apresentacoes_necessarias']}")
```

------------------------------------------------------------------------

## Extensibility

### Adding New Medicines

1.  **Update `MedicineManager`:**

``` python
def _initialize_medicines(self) -> Dict[str, Dict]:
    return {
        # ... Existing medicines ...
        "NewMedicine": {
            "active_ingredient": "Active Ingredient",
            "presentations": {
                "presentation_1": Presentation(
                    name="...",
                    dose_mg=...,
                    # ... other attributes
                ),
                # ... more presentations
            },
            "indications": ["Indication 1", "Indication 2"]
        }
    }
```

2.  **Update `prices.json`:**

``` json
{
  "newmedicine": {
    "presentation_1": 1000.00,
    "presentation_2": 1500.00
  }
}
```

3.  **Add standard posologies in `get_standard_posologies()`:**

``` python
"NewMedicine": {
    "Indication 1": Posology(
        indication="Indication 1",
        dose_mg_kg=2.0,
        fixed_dose_mg=None,
        interval_days=14,
        induction_weeks=[0, 2]
    )
}
```

### Implementing a New Price Repository

``` python
class PriceRepositoryAPI(PriceRepository):
    """Implementation that fetches prices from an API"""
    
    def __init__(self, api_url: str):
        self.api_url = api_url
    
    def get_price(self, medicine: str, presentation: str) -> float:
        # Logic to fetch from API
        pass
    
    def update_price(self, medicine: str, presentation: str, new_price: float) -> None:
        # Logic to update in API
        pass
```

------------------------------------------------------------------------

## Best Practices Implemented

✅ **Clear documentation** - Docstrings in all classes and methods 
✅ **Type hints** - Static typing for better safety 
✅ **Composition over inheritance** - Preference for composition 
✅ **Immutability** - Use of dataclasses for models 
✅ **Error handling** - Appropriate validations and exceptions 
✅ **Caching** - Use of @st.cache_resource for optimization 
✅ **Clean code** - Meaningful names and small functions 
✅ **Testability** - Decoupled architecture facilitates testing

------------------------------------------------------------------------

## Calculations Performed

The application calculates:

1.  **Dose per Application:**

    -   If mg/kg: `Dose = patient_weight × dose_mg_kg`
    -   If fixed: `Dose = fixed_dose_mg`

2.  **Number of Applications:**

    ```         
    N = induction_weeks + (duration_weeks - last_induction_week) × 7 / interval_days
    ```

3.  **Total Period Dose:**

    ```         
    Total_Dose = Dose_per_Application × N_Applications
    ```

4.  **Presentations Needed:**

    ```         
    Presentations = ⌈ Total_Dose / Dose_per_Presentation ⌉
    ```

5.  **Total Cost:**

    ```         
    Total_Cost = Presentations × Unit_Price
    ```

------------------------------------------------------------------------

## Standard Posologies (Based on Package Inserts)

### Remicade (Infliximab)

| Indication       | Dose       | Interval   | Induction       |
|------------------|------------|------------|-----------------|
| RA               | 3-10 mg/kg | 8 weeks    | Weeks 0, 2, 6   |
| Crohn's Disease  | 5 mg/kg    | 8 weeks    | Weeks 0, 2, 6   |
| UC               | 5 mg/kg    | 8 weeks    | Weeks 0, 2, 6   |

### Humira (Adalimumab)

| Indication | Dose  | Interval | Induction     |
|------------|-------|----------|---------------|
| RA         | 40 mg | 14 days  | Week 0        |
| Crohn's    | 40 mg | 14 days  | Weeks 0, 2    |
| UC         | 40 mg | 14 days  | Weeks 0, 2    |

### Skyrizi (Risankizumab)

| Indication | Dose   | Interval   | Induction    |
|------------|--------|------------|--------------|
| Psoriasis  | 150 mg | 12 weeks   | Weeks 0, 4   |
| Crohn's    | 600 mg | 12 weeks   | Week 0       |

### Stelara (Ustekinumab)

| Indication | Dose    | Interval   | Induction    |
|------------|---------|------------|--------------|
| Psoriasis  | 45 mg   | 12 weeks   | Weeks 0, 4   |
| Crohn's    | 6 mg/kg | 12 weeks   | Week 0       |

------------------------------------------------------------------------

## Troubleshooting

### Error: "File 'prices.json' not found"

**Solution:** Make sure `prices.json` is in the same directory as `app.py`

### Medicine doesn't appear in the list

**Solution:** Check if it's registered in `MedicineManager` and if the name is correct

### Price doesn't update

**Solution:** 
1. Save the change by clicking the "Save Price" button
2. Restart the Streamlit application (Ctrl+C and run again)

### Calculation shows unexpected result

**Solution:** 
1. Check the patient weight
2. Confirm the posology (standard vs custom)
3. Validate the interval between doses

------------------------------------------------------------------------

## Performance and Optimizations

-   ✅ Repository caching with `@st.cache_resource`
-   ✅ Medicine manager caching
-   ✅ Calculator caching
-   ✅ Lazy price loading
-   ✅ Optimized re-rendering

------------------------------------------------------------------------

## Security

-   ✅ Input validation on all numeric fields
-   ✅ Appropriate exception handling
-   ✅ Type hints to prevent type errors
-   ✅ Sensible default values

------------------------------------------------------------------------

## Contributing

To add new medicines or improve the architecture:

1.  Fork the project
2.  Create a branch for your feature (`git checkout -b feature/AmazingFeature`)
3.  Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4.  Push to the branch (`git push origin feature/AmazingFeature`)
5.  Open a Pull Request

------------------------------------------------------------------------

## License

This project is provided "as is" for educational and professional use.

------------------------------------------------------------------------

## Support

For questions or issues:
1. Check the README
2. Consult the code docstrings
3. Review the inline comments

------------------------------------------------------------------------

**Developed with ❤️ using Python, Streamlit, OOP and SOLID principles**

Date: 2025 
Version: 1.0