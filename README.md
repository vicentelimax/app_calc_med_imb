# 💊 Calculadora de Custo - Mediciness Imunobiológicos

## About the Project

Interactive aplication built with **Python** and **Streamlit** for calculating treatment costs with immunobiological drugs.

The project uses: - **Object-oriented programming (OOP)** - **SOLID Principles** - **Dosages and treatment indications are from oficial labels, avaiable in website of the sanitary agency in Brazil, [Bulário - Anvisa](https://www.gov.br/anvisa/pt-br/sistemas/bulario-eletronico)**.

------------------------------------------------------------------------

## Medicines Supported

| Medicines  | Princípio Ativo | Via   | Apresentações                            |
|----------------|----------------------|----------------|-------------------|
| **Remicade** | Infliximabe     | IV    | Pó 100mg                                 |
| **Humira**   | Adalimumabe     | SC    | Seringa 20mg, 40mg / Caneta 80mg         |
| **Skyrizi**  | Risanquizumabe  | SC/IV | Seringa 75mg, Caneta 150mg, Frasco 600mg |
| **Stelara**  | Ustequinumabe   | SC/IV | Seringa 45mg, Frasco 130mg               |

------------------------------------------------------------------------

## Indicações Clínicas Cobertas

- ✅ Artrite Reumatoide
- ✅ Artrite Psoriásica
- ✅ Espondilite Anquilosante
- ✅ Psoríase em placa
- ✅ Doença de Crohn
- ✅ Colite/Retocolite Ulcerativa
- ✅ Hidradenite Supurativa
- ✅ Uveíte

------------------------------------------------------------------------

## Architecture Overview

```markdown
┌─────────────────────────────────────────────────────┐
│         APLICAÇÃO STREAMLIT (Interface)             │
│                    app.py                           │
└──────────────────────┬──────────────────────────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
        ▼              ▼              ▼
   ┌─────────┐   ┌──────────┐   ┌─────────┐
   │Repositório│ │Calculadora│ │Gerenciador│
   │  Preços   │ │  Doses    │ │ Mediciness│
   └─────────┘   └──────────┘   └─────────┘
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

## Estrutura de Arquivos

```markdown
project/
├── app.py                           # Aplicação Streamlit (interface)
├── imunobiologicals_calculator.py.py   # Arquitetura POO
├── prices.json                      # Banco de preços (configurável)
├── requirements.txt                 # Dependências do projeto
└── README.md                        # Este arquivo
```


------------------------------------------------------------------------

## Instalation Guide

### Pré-requisitos

- Python 3.8+
- pip ou conda

### Passos

``` bash
# 1. Clone ou baixe o projeto
cd calculadora-imunobiologicos

# 2. Crie um ambiente virtual (opcional mas recomendado)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows

# 3. Instale as dependências
pip install -r requirements.txt
```

### arquivo requirements.txt

```markdown
streamlit>=1.28.0
pandas>=1.5.0
```

------------------------------------------------------------------------

## Como Usar

### Executar a Aplicação

``` bash
streamlit run app.py
```

A aplicação abrirá em `http://localhost:8501`

### Interface Principal

#### 1️⃣ **Aba Calculadora**

- Selecione o Medicines
- Escolha a apresentação (forma farmacêutica)
- Informe a indicação clínica
- Digite o peso do paciente (kg)
- Defina a duração do tratamento (semanas)
- Escolha usar posologia padrão (das bulas) ou customizada
- Clique em **Calcular Custo**

**Resultado inclui:** - Dose por aplicação (mg) - Número de aplicações no período - Apresentações necessárias - Custo total e por aplicação - Análise detalhada

#### 2️⃣ **Aba Preços**

**Visualizar Preços:** - Tabela com todos os preços cadastrados - Mediciness e apresentações

**Editar Preços:** - Selecione Medicines e apresentação - Digite o novo preço - Clique em **Salvar Preço** - Dados são persistidos no `prices.json`

#### 3️⃣ **Aba Histórico**

- Visualiza todos os cálculos realizados
- Tabela com detalhes de cada cálculo
- Opção para limpar histórico

#### 4️⃣ **Aba Informações**

- Sobre a aplicação
- Lista de Mediciness e indicações
- Características principais

------------------------------------------------------------------------

## Arquitetura POO e Princípios SOLID

### Padrões Implementados

#### 1. **Separation of Concerns (SoC)**

``` python
# Cada classe tem responsabilidade única
- Apresentacao           # Modelo de dados
- Repositorioprices     # Acesso aos preços
- CalculadoraDose       # Cálculo de doses
- CalculadoraCustoTratamento  # Orquestração
- GerenciadorMediciness    # Catálogo de Mediciness
```

#### 2. **Dependency Injection**

``` python
# Injeção de dependências no construtor
calculadora = CalculadoraCustoTratamento(
    repositorio_prices=RepositoriopricesJSON(dados),
    calculadora_dose=CalculadoraDoseBase()
)
```

#### 3. **Interface Segregation**

``` python
# Interfaces bem definidas com ABC
class Repositorioprices(ABC):
    @abstractmethod
    def obter_preco(self, Medicines: str, apresentacao: str) -> float:
        pass
```

#### 4. **Open/Closed Principle**

``` python
# Fácil adicionar novas implementações sem modificar existentes
class RepositoriopricesAPI(Repositorioprices):  # Nova implementação
    def obter_preco(self, Medicines: str, apresentacao: str) -> float:
        # Implementação usando API
        pass
```

#### 5. **Liskov Substitution**

``` python
# Qualquer Repositorioprices funciona no lugar de outro
def usar_repositorio(repo: Repositorioprices):
    preco = repo.obter_preco("Humira", "40mg_seringa")
```

------------------------------------------------------------------------

## Example of programmatic Use

``` python
from imunobiologicals_calculator.py import (
    Apresentacao,
    IndeterminandoPosologia,
    RepositoriopricesJSON,
    CalculadoraDoseBase,
    CalculadoraCustoTratamento
)
import json

# Carrega preços
with open("prices.json") as f:
    prices = json.load(f)

# Inicializa componentes
repositorio = RepositoriopricesJSON(prices)
calculadora_dose = CalculadoraDoseBase()
calculadora = CalculadoraCustoTratamento(repositorio, calculadora_dose)

# Define Medicines
humira_40mg = Apresentacao(
    nome="Seringa 40mg/0,4mL",
    dose=40,
    unidade_dose="mg",
    volume=0.4,
    unidade_volume="mL",
    via_administracao="SC",
    preco_unitario=0.0
)

# Define posologia
posologia_ar = IndeterminandoPosologia(
    indicacao="Artrite Reumatoide",
    dose_mg_kg=None,
    dose_fixa_mg=40.0,
    intervalo_dias=14,
    semanas_indução=[0]
)

# Calcula
resultado = calculadora.calcular_custo_ciclo_completo(
    Medicines="Humira",
    apresentacao_nome="40mg_seringa",
    apresentacao=humira_40mg,
    peso_paciente=70.0,
    posologia=posologia_ar,
    duracao_semanas=12
)

# Acessa resultado
print(f"Custo Total: R$ {resultado['custo_total']:.2f}")
print(f"Número de Aplicações: {resultado['numero_aplicacoes']}")
print(f"Apresentações Necessárias: {resultado['apresentacoes_necessarias']}")
```

------------------------------------------------------------------------

## Extensibilidade

### Adicionar Novo Medicines

1.  **Atualize `GerenciadorMediciness`:**

``` python
def _inicializar_Mediciness(self) -> Dict[str, Dict]:
    return {
        # ... Mediciness existentes ...
        "NovoMedicines": {
            "principio_ativo": "Princípio Ativo",
            "apresentacoes": {
                "apresentacao_1": Apresentacao(
                    nome="...",
                    dose=...,
                    # ... outros atributos
                ),
                # ... mais apresentações
            },
            "indicacoes": ["Indicação 1", "Indicação 2"]
        }
    }
```

2.  **Atualize `prices.json`:**

``` json
{
  "novoMedicines": {
    "apresentacao_1": 1000.00,
    "apresentacao_2": 1500.00
  }
}
```

3.  **Adicione posologias em `obter_posologias_padrao()`:**

``` python
"NovoMedicines": {
    "Indicação 1": IndeterminandoPosologia(
        indicacao="Indicação 1",
        dose_mg_kg=2.0,
        dose_fixa_mg=None,
        intervalo_dias=14,
        semanas_indução=[0, 2]
    )
}
```

### Implementar Novo Repositório de Preços

``` python
class RepositoriopricesAPI(Repositorioprices):
    """Implementação que busca preços de uma API"""
    
    def __init__(self, url_api: str):
        self.url_api = url_api
    
    def obter_preco(self, Medicines: str, apresentacao: str) -> float:
        # Lógica para buscar da API
        pass
    
    def atualizar_preco(self, Medicines: str, apresentacao: str, novo_preco: float) -> None:
        # Lógica para atualizar na API
        pass
```

------------------------------------------------------------------------

## Boas Práticas Implementadas

✅ **Documentação clara** - Docstrings em todas as classes e métodos ✅ **Type hints** - Tipagem estática para melhor segurança ✅ **Composição sobre herança** - Preferência por composição ✅ **Imutabilidade** - Use de dataclasses para modelos ✅ **Erro handling** - Validações e exceções apropriadas ✅ **Cache** - Uso de @st.cache_resource para otimização ✅ **Código limpo** - Nomes significativos e funções pequenas ✅ **Testabilidade** - Arquitetura desacoplada facilita testes

------------------------------------------------------------------------

## Cálculos Realizados

A aplicação calcula:

1.  **Dose por Aplicação:**

    -   Se mg/kg: `Dose = peso_paciente × dose_mg_kg`
    -   Se fixa: `Dose = dose_fixa_mg`

2.  **Número de Aplicações:**

    ```         
    N = semanas_indução + (duracao_semanas - ultima_semana_indução) × 7 / intervalo_dias
    ```

3.  **Dose Total do Período:**

    ```         
    Dose_Total = Dose_por_Aplicacao × N_Aplicacoes
    ```

4.  **Apresentações Necessárias:**

    ```         
    Apresentacoes = ⌈ Dose_Total / Dose_Apresentacao ⌉
    ```

5.  **Custo Total:**

    ```         
    Custo_Total = Apresentacoes × Preco_Unitario
    ```

------------------------------------------------------------------------

## Posologias Padrão (Baseadas em Bulas)

### Remicade (Infliximabe)

| Indicação       | Dose       | Intervalo | Indução         |
|-----------------|------------|-----------|-----------------|
| AR              | 3-10 mg/kg | 8 semanas | Semanas 0, 2, 6 |
| Doença de Crohn | 5 mg/kg    | 8 semanas | Semanas 0, 2, 6 |
| RCU             | 5 mg/kg    | 8 semanas | Semanas 0, 2, 6 |

### Humira (Adalimumabe)

| Indicação | Dose  | Intervalo | Indução      |
|-----------|-------|-----------|--------------|
| AR        | 40 mg | 14 dias   | Semana 0     |
| Crohn     | 40 mg | 14 dias   | Semanas 0, 2 |
| RCU       | 40 mg | 14 dias   | Semanas 0, 2 |

### Skyrizi (Risanquizumabe)

| Indicação | Dose   | Intervalo  | Indução      |
|-----------|--------|------------|--------------|
| Psoríase  | 150 mg | 12 semanas | Semanas 0, 4 |
| Crohn     | 600 mg | 12 semanas | Semana 0     |

### Stelara (Ustequinumabe)

| Indicação | Dose    | Intervalo  | Indução      |
|-----------|---------|------------|--------------|
| Psoríase  | 45 mg   | 12 semanas | Semanas 0, 4 |
| Crohn     | 6 mg/kg | 12 semanas | Semana 0     |

------------------------------------------------------------------------

## Troubleshooting

### Erro: "Arquivo 'prices.json' não encontrado"

**Solução:** Certifique-se que `prices.json` está no mesmo diretório de `app.py`

### Medicines não aparece na lista

**Solução:** Verifique se está cadastrado em `GerenciadorMediciness` e se o nome está correto

### Preço não atualiza

**Solução:** 1. Salve a alteração no botão "Salvar Preço" 2. Reinicie a aplicação Streamlit (Ctrl+C e execute novamente)

### Cálculo com resultado diferente do esperado

**Solução:** 1. Verifique o peso do paciente 2. Confirme a posologia (padrão vs customizada) 3. Valide o intervalo de dias entre doses

------------------------------------------------------------------------

## Performance e Otimizações

-   ✅ Cache de repositório com `@st.cache_resource`
-   ✅ Cache do gerenciador de Mediciness
-   ✅ Cache da calculadora
-   ✅ Lazy loading de preços
-   ✅ Rerendering otimizado

------------------------------------------------------------------------

## Segurança

-   ✅ Validação de entrada em todos os campos numéricos
-   ✅ Tratamento de exceções apropriado
-   ✅ Type hints para evitar erros de tipo
-   ✅ Valores padrão sensatos

------------------------------------------------------------------------

## Contribuindo

Para adicionar novos Mediciness ou melhorar a arquitetura:

1.  Forque o projeto
2.  Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3.  Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4.  Push para a branch (`git push origin feature/AmazingFeature`)
5.  Abra um Pull Request

------------------------------------------------------------------------

## Licença

Este projeto é fornecido "como está" para uso educacional e profissional.

------------------------------------------------------------------------

## Suporte

Para dúvidas ou problemas: 1. Verifique o README 2. Consulte as docstrings do código 3. Verifique os comentários inteligentes no código

------------------------------------------------------------------------

**Desenvolvido com ❤️ usando Python, Streamlit, POO e princípios SOLID**

Data: 2025 Versão: 1.0