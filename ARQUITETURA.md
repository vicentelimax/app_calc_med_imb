# 📐 Documentação Técnica - Arquitetura

## Visão Geral da Arquitetura

Este documento descreve a arquitetura do sistema de cálculo de custos de medicamentos imunobiológicos, implementada com **Programação Orientada a Objetos (POO)** e **Princípios SOLID**.

---

## Diagrama de Classes

```
┌─────────────────────────────────────┐
│         MODELOS (Data Classes)      │
├─────────────────────────────────────┤
│                                     │
│  ┌──────────────────────────────┐   │
│  │      Apresentacao            │   │
│  ├──────────────────────────────┤   │
│  │ - nome: str                  │   │
│  │ - dose: float                │   │
│  │ - unidade_dose: str          │   │
│  │ - volume: float              │   │
│  │ - unidade_volume: str        │   │
│  │ - via_administracao: str     │   │
│  │ - preco_unitario: float      │   │
│  └──────────────────────────────┘   │
│                                     │
│  ┌──────────────────────────────┐   │
│  │  IndeterminandoPosologia     │   │
│  ├──────────────────────────────┤   │
│  │ - indicacao: str             │   │
│  │ - dose_mg_kg: Optional[float]│   │
│  │ - dose_fixa_mg: Optional[float] │
│  │ - intervalo_dias: int        │   │
│  │ - semanas_indução: List[int] │   │
│  │ - numero_aplicacoes_*: int   │   │
│  └──────────────────────────────┘   │
│                                     │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│     INTERFACES (Abstract Classes)   │
├─────────────────────────────────────┤
│                                     │
│  ┌──────────────────────────────┐   │
│  │   RepositorioPrecos (ABC)    │   │
│  ├──────────────────────────────┤   │
│  │ + obter_preco()              │   │
│  │ + atualizar_preco()          │   │
│  └──────────────────────────────┘   │
│           ▲                          │
│           │                          │
│           │ implements              │
│  ┌────────┴────────────────────────┐ │
│  │  RepositorioPrecosJSON          │ │
│  ├─────────────────────────────────┤ │
│  │ - _precos: Dict                 │ │
│  ├─────────────────────────────────┤ │
│  │ + obter_preco()                 │ │
│  │ + atualizar_preco()             │ │
│  │ + obter_todos_precos()          │ │
│  └─────────────────────────────────┘ │
│                                     │
│  ┌──────────────────────────────┐   │
│  │   CalculadoraDose (ABC)      │   │
│  ├──────────────────────────────┤   │
│  │ + calcular_dose_total()      │   │
│  │ + calcular_apresentacoes_*() │   │
│  └──────────────────────────────┘   │
│           ▲                          │
│           │                          │
│           │ implements              │
│  ┌────────┴────────────────────────┐ │
│  │   CalculadoraDoseBase           │ │
│  ├─────────────────────────────────┤ │
│  │ + calcular_dose_total()         │ │
│  │ + calcular_apresentacoes_*(...)│ │
│  └─────────────────────────────────┘ │
│                                     │
│  ┌──────────────────────────────┐   │
│  │   GeradorRelatorio (ABC)     │   │
│  ├──────────────────────────────┤   │
│  │ + gerar_resumo()             │   │
│  └──────────────────────────────┘   │
│           ▲                          │
│           │                          │
│           │ implements              │
│  ┌────────┴────────────────────────┐ │
│  │  GeradorRelatorioCalculos       │ │
│  ├─────────────────────────────────┤ │
│  │ - _calculo: Dict                │ │
│  ├─────────────────────────────────┤ │
│  │ + gerar_resumo()                │ │
│  │ + gerar_tabela_comparativa()    │ │
│  └─────────────────────────────────┘ │
│                                     │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│      CLASSES CONCRETAS              │
├─────────────────────────────────────┤
│                                     │
│  ┌──────────────────────────────┐   │
│  │ CalculadoraCustoTratamento   │   │
│  ├──────────────────────────────┤   │
│  │ - _repositorio_precos        │   │
│  │ - _calculadora_dose          │   │
│  │ - _historico_calculos        │   │
│  ├──────────────────────────────┤   │
│  │ + calcular_custo_ciclo_*()   │   │
│  │ + _calcular_numero_*()       │   │
│  │ + obter_historico()          │   │
│  │ + limpar_historico()         │   │
│  └──────────────────────────────┘   │
│                                     │
│  ┌──────────────────────────────┐   │
│  │ GerenciadorMedicamentos      │   │
│  ├──────────────────────────────┤   │
│  │ - _medicamentos: Dict        │   │
│  ├──────────────────────────────┤   │
│  │ + _inicializar_medicamentos()│   │
│  │ + obter_medicamentos()       │   │
│  │ + obter_apresentacoes()      │   │
│  │ + obter_indicacoes()         │   │
│  │ + obter_medicamento_*()      │   │
│  └──────────────────────────────┘   │
│                                     │
└─────────────────────────────────────┘
```

---

## Descrição das Classes

### 1. Modelos (Data Classes)

#### **Apresentacao**
Representa uma apresentação física de um medicamento com dose e características.

```python
@dataclass
class Apresentacao:
    nome: str                  # Ex: "Seringa 40mg/0,4mL"
    dose: float                # Ex: 40.0
    unidade_dose: str          # Ex: "mg"
    volume: float              # Ex: 0.4
    unidade_volume: str        # Ex: "mL"
    via_administracao: str     # Ex: "SC" (subcutânea) ou "IV" (intravenosa)
    preco_unitario: float      # Ex: 1200.00
```

#### **IndeterminandoPosologia**
Define como um medicamento é posologizado para uma indicação específica.

```python
@dataclass
class IndeterminandoPosologia:
    indicacao: str                          # Ex: "Artrite Reumatoide"
    dose_mg_kg: Optional[float]             # Ex: 3.0 (mg por kg de peso)
    dose_fixa_mg: Optional[float]           # Ex: 40.0 (dose fixa)
    intervalo_dias: int                     # Ex: 14 (dias entre aplicações)
    semanas_indução: List[int]              # Ex: [0, 2, 6] (semanas de indução)
    numero_aplicacoes_indução: Optional[int]
    numero_aplicacoes_manutenção: Optional[int]
```

---

### 2. Interfaces (Abstract Base Classes)

#### **RepositorioPrecos**
Interface para acesso aos preços dos medicamentos.

```python
class RepositorioPrecos(ABC):
    @abstractmethod
    def obter_preco(self, medicamento: str, apresentacao: str) -> float:
        """Obtém o preço de uma apresentação específica"""
        pass
    
    @abstractmethod
    def atualizar_preco(self, medicamento: str, apresentacao: str, novo_preco: float) -> None:
        """Atualiza o preço de uma apresentação"""
        pass
```

**Responsabilidade:** Abstrair a fonte de dados de preços.

**Benefícios:**
- Fácil trocar de JSON para API
- Testável com mocks
- Segue Interface Segregation Principle

---

#### **CalculadoraDose**
Interface para calcular doses de medicamentos.

```python
class CalculadoraDose(ABC):
    @abstractmethod
    def calcular_dose_total(self, peso_paciente: float, posologia: IndeterminandoPosologia) -> float:
        """Calcula a dose total necessária"""
        pass
    
    @abstractmethod
    def calcular_apresentacoes_necessarias(self, dose_total: float, apresentacao: Apresentacao) -> int:
        """Calcula quantidade de apresentações necessárias"""
        pass
```

**Responsabilidade:** Abstrair algoritmos de cálculo de dose.

**Benefícios:**
- Permite múltiplas estratégias de cálculo
- Facilita testes unitários
- Segue Strategy Pattern

---

#### **GeradorRelatorio**
Interface para gerar relatórios.

```python
class GeradorRelatorio(ABC):
    @abstractmethod
    def gerar_resumo(self) -> Dict:
        """Gera um resumo dos cálculos realizados"""
        pass
```

---

### 3. Implementações Concretas

#### **RepositorioPrecosJSON**
Implementação que armazena preços em arquivo JSON.

```python
class RepositorioPrecosJSON(RepositorioPrecos):
    def __init__(self, dados_precos: Dict):
        self._precos = dados_precos
    
    def obter_preco(self, medicamento: str, apresentacao: str) -> float:
        # Lógica de busca com validação
        pass
    
    def atualizar_preco(self, medicamento: str, apresentacao: str, novo_preco: float) -> None:
        # Atualiza estrutura interna
        pass
```

**Características:**
- Validação de medicamentos e apresentações
- Case-insensitive para medicamentos
- Retorna cópia para evitar mutações

---

#### **CalculadoraDoseBase**
Implementação básica de cálculo de doses.

```python
class CalculadoraDoseBase(CalculadoraDose):
    def calcular_dose_total(self, peso_paciente: float, posologia: IndeterminandoPosologia) -> float:
        # Prioridade: dose fixa > dose mg/kg
        if posologia.dose_fixa_mg is not None:
            return posologia.dose_fixa_mg
        
        if posologia.dose_mg_kg is not None:
            return posologia.dose_mg_kg * peso_paciente
        
        raise ValueError("Posologia sem dose definida")
```

**Lógica:**
1. Se houver dose fixa, usa ela
2. Senão, calcula por kg de peso
3. Valida se houver dose definida

---

#### **CalculadoraCustoTratamento**
Orquestra os cálculos de custo do tratamento completo.

```python
class CalculadoraCustoTratamento:
    def __init__(self, repositorio_precos: RepositorioPrecos, 
                 calculadora_dose: CalculadoraDose):
        self._repositorio_precos = repositorio_precos
        self._calculadora_dose = calculadora_dose
        self._historico_calculos: List[Dict] = []
```

**Responsabilidades:**
- Coordenar cálculos
- Manter histórico
- Retornar resultado estruturado

**Fluxo de Cálculo:**

```
1. calcular_custo_ciclo_completo()
    ↓
2. _calculadora_dose.calcular_dose_total()
    ↓
3. _calcular_numero_aplicacoes()
    ↓
4. Calcular dose_total_periodo
    ↓
5. _calculadora_dose.calcular_apresentacoes_necessarias()
    ↓
6. _repositorio_precos.obter_preco()
    ↓
7. Calcular custo_total
    ↓
8. Armazenar em histórico
    ↓
9. Retornar resultado
```

---

#### **GerenciadorMedicamentos**
Gerencia o catálogo de medicamentos.

```python
class GerenciadorMedicamentos:
    def _inicializar_medicamentos(self) -> Dict[str, Dict]:
        return {
            "Remicade": {...},
            "Humira": {...},
            "Skyrizi": {...},
            "Stelara": {...}
        }
```

**Métodos:**
- `obter_medicamentos()` - Lista de nomes
- `obter_apresentacoes()` - Apresentações de um medicamento
- `obter_indicacoes()` - Indicações clínicas
- `obter_medicamento_completo()` - Dados completos

---

## Princípios SOLID

### 1. **Single Responsibility Principle (SRP)**

Cada classe tem uma única responsabilidade:

```python
# ✅ SRP aplicado

# RepositorioPrecosJSON - responsável apenas por acesso a preços
class RepositorioPrecosJSON(RepositorioPrecos):
    def obter_preco(self, medicamento: str, apresentacao: str) -> float:
        pass

# CalculadoraDoseBase - responsável apenas por cálculos de dose
class CalculadoraDoseBase(CalculadoraDose):
    def calcular_dose_total(self, peso_paciente: float, posologia: IndeterminandoPosologia) -> float:
        pass

# CalculadoraCustoTratamento - responsável por orquestração
class CalculadoraCustoTratamento:
    def calcular_custo_ciclo_completo(self, ...) -> Dict:
        pass
```

### 2. **Open/Closed Principle (OCP)**

Classes abertas para extensão, fechadas para modificação:

```python
# ✅ OCP aplicado - fácil adicionar novo repositório

class RepositorioPrecosAPI(RepositorioPrecos):
    """Nova implementação sem modificar classes existentes"""
    def obter_preco(self, medicamento: str, apresentacao: str) -> float:
        # Implementação usando API
        response = requests.get(f"{self.url}/precos/{medicamento}")
        return response.json()[apresentacao]

# Uso mantém a mesma interface
def usar_precos(repo: RepositorioPrecos):
    preco = repo.obter_preco("Humira", "40mg_seringa")
    # Funciona tanto com JSON quanto com API
```

### 3. **Liskov Substitution Principle (LSP)**

Subclasses podem substituir a classe base sem quebrar o código:

```python
# ✅ LSP aplicado

def processar_repositorio(repo: RepositorioPrecos):
    """Funciona com qualquer implementação de RepositorioPrecos"""
    preco = repo.obter_preco("Humira", "40mg_seringa")
    repo.atualizar_preco("Humira", "40mg_seringa", 1300.00)

# Funciona com:
# - RepositorioPrecosJSON
# - RepositorioPrecosAPI (se implementado)
# - RepositorioPrecosDatabase (se implementado)
```

### 4. **Interface Segregation Principle (ISP)**

Interfaces específicas em vez de gerais:

```python
# ✅ ISP aplicado

class RepositorioPrecos(ABC):
    @abstractmethod
    def obter_preco(self, medicamento: str, apresentacao: str) -> float:
        pass
    
    @abstractmethod
    def atualizar_preco(self, medicamento: str, apresentacao: str, novo_preco: float) -> None:
        pass

# Interface pequena e bem definida, não força implementar métodos desnecessários
```

### 5. **Dependency Inversion Principle (DIP)**

Depender de abstrações, não de implementações concretas:

```python
# ✅ DIP aplicado

class CalculadoraCustoTratamento:
    def __init__(self, 
                 repositorio_precos: RepositorioPrecos,  # Abstração
                 calculadora_dose: CalculadoraDose):      # Abstração
        self._repositorio_precos = repositorio_precos
        self._calculadora_dose = calculadora_dose

# Uso
calculadora = CalculadoraCustoTratamento(
    repositorio_precos=RepositorioPrecosJSON(dados),      # Implementação
    calculadora_dose=CalculadoraDoseBase()                # Implementação
)

# Fácil trocar implementações sem modificar CalculadoraCustoTratamento
```

---

## Fluxo de Dados

```
┌─────────────────┐
│  Interface UI   │ (Streamlit)
│   (app.py)      │
└────────┬────────┘
         │
         │ dados de entrada
         ▼
┌──────────────────────────┐
│ CalculadoraCustoTratamento│
└────────┬────────┬────────┘
         │        │
    Usa  │        │ Usa
         ▼        ▼
    ┌─────────┐ ┌──────────────┐
    │Repositório│ │CalculadoraDose│
    │  Preços   │ │              │
    └─────────┘ └──────────────┘
         │               │
    Lê  │               │ Calcula
         ▼               ▼
    ┌─────────┐      ┌────────┐
    │preços  │      │ Doses  │
    │.json   │      │(mg/kg) │
    └────────┘      └────────┘
         │               │
         └───────┬───────┘
                 │
                 │ resultado
                 ▼
        ┌──────────────────┐
        │  Dict com Custo  │
        └─────────┬────────┘
                  │
              Armazena em
              histórico
                  │
                  ▼
        ┌──────────────────┐
        │GeradorRelatorio  │
        │(renderizar UI)   │
        └──────────────────┘
```

---

## Extensibilidade

### Exemplo: Adicionar Novo Repositório de Preços

```python
from abc import ABC, abstractmethod
import requests

# 1. Criar nova implementação
class RepositorioPrecosAPI(RepositorioPrecos):
    """Busca preços de uma API remota"""
    
    def __init__(self, url_base: str, chave_api: str):
        self.url_base = url_base
        self.chave_api = chave_api
    
    def obter_preco(self, medicamento: str, apresentacao: str) -> float:
        """Obtém preço da API"""
        url = f"{self.url_base}/medicamentos/{medicamento}/preco"
        headers = {"Authorization": f"Bearer {self.chave_api}"}
        response = requests.get(url, headers=headers)
        
        if response.status_code != 200:
            raise ValueError(f"Erro ao buscar preço: {response.text}")
        
        dados = response.json()
        return float(dados[apresentacao])
    
    def atualizar_preco(self, medicamento: str, apresentacao: str, novo_preco: float) -> None:
        """Atualiza preço na API"""
        url = f"{self.url_base}/medicamentos/{medicamento}/preco"
        headers = {"Authorization": f"Bearer {self.chave_api}"}
        
        response = requests.put(
            url,
            headers=headers,
            json={apresentacao: novo_preco}
        )
        
        if response.status_code != 200:
            raise ValueError(f"Erro ao atualizar preço: {response.text}")

# 2. Usar a nova implementação
def criar_calculadora_com_api():
    repositorio = RepositorioPrecosAPI(
        url_base="https://api.exemplo.com",
        chave_api="sua_chave_aqui"
    )
    calculadora_dose = CalculadoraDoseBase()
    return CalculadoraCustoTratamento(repositorio, calculadora_dose)
```

### Exemplo: Adicionar Novo Calculador de Dose

```python
class CalculadoraDoseAvancada(CalculadoraDose):
    """Implementação que suporta ajuste por clearance de creatinina"""
    
    def __init__(self, tabela_ajuste: Dict[str, float]):
        self.tabela_ajuste = tabela_ajuste
    
    def calcular_dose_total(self, peso_paciente: float, posologia: IndeterminandoPosologia) -> float:
        """Calcula dose com ajuste renal"""
        dose_base = super().calcular_dose_total(peso_paciente, posologia)
        
        # Aplicar ajuste renal se necessário
        # (lógica customizada aqui)
        
        return dose_ajustada
    
    def calcular_apresentacoes_necessarias(self, dose_total: float, apresentacao: Apresentacao) -> int:
        return super().calcular_apresentacoes_necessarias(dose_total, apresentacao)
```

---

## Testes Unitários (Exemplos)

```python
import pytest
from calculadora_imunobiologicos import *

def test_repositorio_precos_json_obter_preco():
    """Testa obtenção de preço"""
    dados = {
        "humira": {"40mg_seringa": 1200.00}
    }
    repo = RepositorioPrecosJSON(dados)
    
    preco = repo.obter_preco("humira", "40mg_seringa")
    assert preco == 1200.00

def test_calculadora_dose_por_peso():
    """Testa cálculo de dose por kg"""
    calc = CalculadoraDoseBase()
    posologia = IndeterminandoPosologia(
        indicacao="Test",
        dose_mg_kg=2.0,
        dose_fixa_mg=None,
        intervalo_dias=14,
        semanas_indução=[0]
    )
    
    dose = calc.calcular_dose_total(peso_paciente=70.0, posologia=posologia)
    assert dose == 140.0

def test_calculadora_apresentacoes_necessarias():
    """Testa cálculo de apresentações"""
    calc = CalculadoraDoseBase()
    apresentacao = Apresentacao(
        nome="Humira 40mg",
        dose=40,
        unidade_dose="mg",
        volume=0.4,
        unidade_volume="mL",
        via_administracao="SC",
        preco_unitario=1200.00
    )
    
    # Precisa de 150mg, com apresentação de 40mg
    apresentacoes = calc.calcular_apresentacoes_necessarias(150.0, apresentacao)
    assert apresentacoes == 4  # ceil(150/40) = 4

def test_calculadora_custo_tratamento_completo():
    """Testa cálculo completo de custo"""
    dados_precos = {"humira": {"40mg_seringa": 1200.00}}
    repo = RepositorioPrecosJSON(dados_precos)
    calc_dose = CalculadoraDoseBase()
    calc_custo = CalculadoraCustoTratamento(repo, calc_dose)
    
    apresentacao = Apresentacao(
        nome="Humira 40mg",
        dose=40,
        unidade_dose="mg",
        volume=0.4,
        unidade_volume="mL",
        via_administracao="SC",
        preco_unitario=1200.00
    )
    
    posologia = IndeterminandoPosologia(
        indicacao="AR",
        dose_mg_kg=None,
        dose_fixa_mg=40.0,
        intervalo_dias=14,
        semanas_indução=[0]
    )
    
    resultado = calc_custo.calcular_custo_ciclo_completo(
        medicamento="Humira",
        apresentacao_nome="40mg_seringa",
        apresentacao=apresentacao,
        peso_paciente=70.0,
        posologia=posologia,
        duracao_semanas=12
    )
    
    assert resultado["custo_total"] > 0
    assert resultado["numero_aplicacoes"] > 0
    assert resultado["apresentacoes_necessarias"] > 0
```

---

## Performance

### Otimizações Implementadas

1. **Cache em Streamlit**
   ```python
   @st.cache_resource
   def carregar_repositorio_precos():
       # Carregado apenas uma vez durante sessão
   ```

2. **Lazy Loading**
   - Medicamentos carregados sob demanda
   - Preços carregados via repositório

3. **Memória**
   - Uso de dataclasses para eficiência
   - Cópia de datos apenas quando necessário

---

## Escalabilidade

### Padrões para Crescimento

1. **Múltiplos Repositórios de Preços**
   - JSON local
   - API remota
   - Database

2. **Múltiplos Cálculos**
   - Dose simples
   - Dose com ajustes renais
   - Dose pediátrica

3. **Múltiplos Geradores de Relatório**
   - Resumo executivo
   - Detalhado com tabelas
   - Gráficos comparativos

---

## Conclusão

A arquitetura foi projetada para ser:
- ✅ **Modular** - Componentes independentes
- ✅ **Escalável** - Fácil adicionar medicamentos e cálculos
- ✅ **Testável** - Componentes isolados
- ✅ **Mantível** - Código claro e bem organizado
- ✅ **Extensível** - Novos comportamentos sem quebrar código existente
