# Project Structure Refactoring

## Overview

The application has been refactored into a modular architecture for better maintainability, scalability, and code organization. Each module has a specific responsibility following the Single Responsibility Principle.

## Module Structure

### 📄 **app.py** (Main Application)
- **Purpose**: Application entry point and orchestration
- **Size**: ~150 lines (down from 685)
- **Responsibilities**:
  - Main application flow
  - Tab management
  - Integrating all modules
- **Imports**: All utility functions, UI components, and configurations

### ⚙️ **config.py** (Configuration)
- **Purpose**: Centralized configuration and constants
- **Content**:
  - `configure_page()` - Streamlit page setup
  - `apply_custom_styling()` - CSS styling
  - Application constants (min/max values, defaults, etc.)
- **Benefits**: Easy to modify settings without changing code

### 🛠️ **util.py** (Utility Functions)
- **Purpose**: Reusable helper functions
- **Functions**:
  - `load_price_repository()` - Load prices with caching
  - `get_medicine_manager()` - Get manager instance with caching
  - `get_calculator()` - Initialize calculator with caching
  - `initialize_session_state()` - Session management
  - `format_currency()` - Currency formatting
- **Benefits**: Cached operations, reusable across modules

### 💊 **posologies.py** (Medical Data)
- **Purpose**: Standard posology definitions
- **Content**:
  - `get_standard_posologies()` - Standard treatment protocols for all medicines
  - Data for: Remicade, Humira, Skyrizi, Stelara
- **Benefits**: Medical data separated from UI logic, easy to update

### 🎨 **ui_components.py** (UI Rendering)
- **Purpose**: All Streamlit UI components
- **Components**:
  - `render_header()` - Application header
  - `render_input_panel()` - Input form
  - `render_custom_posology()` - Custom dosage panel
  - `render_calculation_result()` - Results display
  - `render_price_manager()` - Price management
  - `render_history()` - History display
  - `render_information()` - Info tab
- **Benefits**: UI logic separated from business logic, reusable components

## Directory Structure

```
app_calc_med_/
├── app.py                              # Main application (orchestrator)
├── config.py                           # Configuration & constants
├── util.py                             # Utility functions
├── posologies.py                       # Medical posology data
├── ui_components.py                    # UI rendering components
├── imunobiologicals_calculator.py      # Business logic (OOP)
├── precos.json                         # Price database
├── requirements.txt                    # Dependencies
├── ARCHITECTURE.md                     # Technical documentation
├── HOW_TO_ADD.md                       # Extension guide
├── README.md                           # Project documentation
└── myenv/                              # Virtual environment
```

## Benefits of Refactoring

### 1. **Separation of Concerns**
- Each module has a single, well-defined responsibility
- UI logic separated from business logic
- Configuration separated from application code

### 2. **Maintainability**
- Easier to find and modify specific functionality
- Changes to one module don't affect others
- Clearer code organization and navigation

### 3. **Reusability**
- UI components can be reused across different parts
- Utility functions can be imported in other modules
- Posology data can be accessed independently

### 4. **Testability**
- Modules can be tested independently
- Mocking and stubbing become easier
- Functions are more atomic

### 5. **Scalability**
- Easy to add new UI components
- Simple to extend with new medicines/indications
- Support for future features (e.g., database integration)

### 6. **Performance**
- Caching is properly organized in util.py
- No redundant operations
- Cleaner dependency management

## Migration Guide

If you have custom code, here's how to integrate it:

### Adding New Utility Functions
```python
# In util.py
def my_function():
    """Your function description"""
    pass

# In app.py or other modules
from util import my_function
```

### Adding New UI Components
```python
# In ui_components.py
def render_my_component():
    """Your component"""
    st.markdown("...")

# In app.py
from ui_components import render_my_component
```

### Adding New Medicines/Indications
```python
# In posologies.py
posologies["NewMedicine"] = {
    "NewIndication": Posology(...)
}
```

### Modifying Configuration
```python
# In config.py
MY_NEW_CONSTANT = "value"

# In other modules
import config as cfg
value = cfg.MY_NEW_CONSTANT
```

## Running the Application

```bash
streamlit run app.py
```

The application will automatically load all modules and display at `http://localhost:8501`

## Future Improvements

Potential areas for further enhancement:

1. **Database Integration** - Replace JSON with proper database
2. **Authentication** - Add user login/management
3. **Logging** - Implement comprehensive logging
4. **Testing** - Add unit and integration tests
5. **API Layer** - Create REST API for external integration
6. **Admin Panel** - Add administrative interface for data management

---

**Modular architecture enables clean, maintainable, and scalable code.**
