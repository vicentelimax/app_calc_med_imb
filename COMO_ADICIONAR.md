# 🔧 GUIA RÁPIDO - COMO ADICIONAR NOVOS MEDICAMENTOS

## Cenário: Adicionar novo medicamento (ex: Risankizumabe alternativo)

### Passo 1: Atualizar `precos.json`

```json
{
  "remicade": {
    "pó_liofilizado_100mg": 3500.00
  },
  "humira": {
    "20mg_seringa": 800.00,
    "40mg_seringa": 1200.00,
    "80mg_caneta": 2000.00
  },
  "novadroga": {
    "apresentacao_1": 2000.00,
    "apresentacao_2": 3000.00
  }
}
```

### Passo 2: Adicionar ao `GerenciadorMedicamentos` em `calculadora_imunobiologicos.py`

Localize o método `_inicializar_medicamentos()` e adicione:

```python
"NovadrOga": {
    "principio_ativo": "Nome do Princípio Ativo",
    "apresentacoes": {
        "apresentacao_1": Apresentacao(
            nome="Seringa 100mg/0,5mL",
            dose=100,
            unidade_dose="mg",
            volume=0.5,
            unidade_volume="mL",
            via_administracao="SC",  # SC ou IV
            preco_unitario=0.0  # Preenchido automaticamente
        ),
        "apresentacao_2": Apresentacao(
            nome="Caneta 150mg/1mL",
            dose=150,
            unidade_dose="mg",
            volume=1,
            unidade_volume="mL",
            via_administracao="SC",
            preco_unitario=0.0
        )
    },
    "indicacoes": [
        "Psoríase em placas",
        "Artrite Psoriásica",
        "Doença de Crohn"
    ]
}
```

### Passo 3: Adicionar Posologias em `app.py`

Localize a função `obter_posologias_padrao()` e adicione:

```python
"NovadrOga": {
    "Psoríase em placas": IndeterminandoPosologia(
        indicacao="Psoríase em placas",
        dose_mg_kg=None,
        dose_fixa_mg=150.0,
        intervalo_dias=84,  # 12 semanas
        semanas_indução=[0, 4]
    ),
    "Doença de Crohn": IndeterminandoPosologia(
        indicacao="Doença de Crohn",
        dose_mg_kg=None,
        dose_fixa_mg=600.0,
        intervalo_dias=84,
        semanas_indução=[0]
    )
}
```

---

## Cenário: Alterar Preço de um Medicamento

### Opção 1: Via Interface Streamlit

1. Execute: `streamlit run app.py`
2. Vá para a aba "💰 Preços"
3. Selecione o medicamento
4. Selecione a apresentação
5. Digite o novo preço
6. Clique em "💾 Salvar Preço"

### Opção 2: Editar `precos.json` diretamente

```json
{
  "humira": {
    "40mg_seringa": 1300.00  // Alterado de 1200.00
  }
}
```

---

## Cenário: Implementar Nova Estratégia de Cálculo

Exemplo: Cálculo com ajuste por função renal

### 1. Criar nova classe que implementa `CalculadoraDose`

Em `calculadora_imunobiologicos.py`:

```python
class CalculadoraDoseComAjusteRenal(CalculadoraDose):
    """Calcula dose com ajuste por função renal (clearance de creatinina)"""
    
    def __init__(self, tabela_ajuste: Dict[str, float]):
        """
        Args:
            tabela_ajuste: Dicionário com faixa de clearance e fator de ajuste
            Exemplo: {"30-60": 0.75, "60-90": 1.0, ">90": 1.0}
        """
        self.tabela_ajuste = tabela_ajuste
    
    def calcular_dose_total(self, peso_paciente: float, posologia: IndeterminandoPosologia) -> float:
        # Calcula dose base
        if posologia.dose_fixa_mg is not None:
            dose_base = posologia.dose_fixa_mg
        elif posologia.dose_mg_kg is not None:
            dose_base = posologia.dose_mg_kg * peso_paciente
        else:
            raise ValueError("Posologia sem dose definida")
        
        # AQUI: Aplicar ajuste renal
        # fator_ajuste = self._obter_fator_ajuste(clearance_creatinina)
        # return dose_base * fator_ajuste
        
        return dose_base
    
    def calcular_apresentacoes_necessarias(self, dose_total: float, apresentacao: Apresentacao) -> int:
        # Mesma lógica da classe base
        if apresentacao.dose <= 0:
            raise ValueError("Dose da apresentação deve ser positiva")
        
        quantidade = dose_total / apresentacao.dose
        return int(quantidade) if quantidade == int(quantidade) else int(quantidade) + 1
    
    def _obter_fator_ajuste(self, clearance_creatinina: float) -> float:
        """Obtém fator de ajuste baseado no clearance"""
        # Implementar lógica aqui
        pass
```

### 2. Usar a nova calculadora

```python
# Em app.py ou em outro contexto
tabela = {
    "30-60": 0.75,
    "60-90": 1.0,
    ">90": 1.0
}

calculadora_renal = CalculadoraDoseComAjusteRenal(tabela)
repositorio = carregar_repositorio_precos()
calc_custo = CalculadoraCustoTratamento(repositorio, calculadora_renal)

# Usar normalmente
resultado = calc_custo.calcular_custo_ciclo_completo(...)
```

---

## Cenário: Implementar Novo Repositório de Preços

Exemplo: Buscar preços de um banco de dados

### 1. Criar nova implementação de `RepositorioPrecos`

```python
class RepositorioPrecosDatabase(RepositorioPrecos):
    """Obtém preços de um banco de dados SQL"""
    
    def __init__(self, connection_string: str):
        self.connection_string = connection_string
        self.conexao = self._conectar()
    
    def _conectar(self):
        """Estabelece conexão com database"""
        # import sqlite3
        # return sqlite3.connect(self.connection_string)
        pass
    
    def obter_preco(self, medicamento: str, apresentacao: str) -> float:
        """Obtém preço do database"""
        try:
            cursor = self.conexao.cursor()
            query = """
                SELECT preco FROM precos 
                WHERE medicamento = ? AND apresentacao = ?
            """
            cursor.execute(query, (medicamento.lower(), apresentacao))
            resultado = cursor.fetchone()
            
            if resultado is None:
                raise ValueError(f"Preço não encontrado para {medicamento} - {apresentacao}")
            
            return float(resultado[0])
        except Exception as e:
            raise RuntimeError(f"Erro ao buscar preço: {str(e)}")
    
    def atualizar_preco(self, medicamento: str, apresentacao: str, novo_preco: float) -> None:
        """Atualiza preço no database"""
        try:
            cursor = self.conexao.cursor()
            query = """
                UPDATE precos SET preco = ? 
                WHERE medicamento = ? AND apresentacao = ?
            """
            cursor.execute(query, (novo_preco, medicamento.lower(), apresentacao))
            self.conexao.commit()
        except Exception as e:
            self.conexao.rollback()
            raise RuntimeError(f"Erro ao atualizar preço: {str(e)}")
```

### 2. Usar o novo repositório

```python
# Em vez de:
# repositorio = RepositorioPrecosJSON(dados)

# Use:
repositorio = RepositorioPrecosDatabase("database.db")

# O resto do código funciona igual!
calculadora = CalculadoraCustoTratamento(repositorio, calculadora_dose)
```

---

## Cenário: Adicionar Novo Campo a Apresentacao

Exemplo: Adicionar compatibilidade com seringas pré-preenchidas

### 1. Atualizar dataclass `Apresentacao`

```python
from dataclasses import dataclass
from typing import Optional

@dataclass
class Apresentacao:
    nome: str
    dose: float
    unidade_dose: str
    volume: float
    unidade_volume: str
    via_administracao: str
    preco_unitario: float
    # NOVO CAMPO:
    e_seringa_prepreenchida: bool = False  # Padrão é False
    tempo_duracao_dias: Optional[int] = None  # Durabilidade após reconstitução
```

### 2. Usar o novo campo

```python
apresentacao = Apresentacao(
    nome="Seringa pré-preenchida 100mg",
    dose=100,
    unidade_dose="mg",
    volume=10,
    unidade_volume="mL",
    via_administracao="IV",
    preco_unitario=3000.0,
    e_seringa_prepreenchida=True,  # NOVO
    tempo_duracao_dias=24  # NOVO
)
```

---

## Checklist para Adicionar Novo Medicamento

- [ ] Adicionar preços em `precos.json`
- [ ] Adicionar medicamento em `GerenciadorMedicamentos._inicializar_medicamentos()`
- [ ] Criar `Apresentacao` para cada forma farmacêutica
- [ ] Adicionar indicações clínicas
- [ ] Adicionar posologias em `obter_posologias_padrao()`
- [ ] Testar via interface Streamlit
- [ ] Verificar cálculos manualmente
- [ ] Atualizar documentação se necessário

---

## Snippets Úteis

### Copiar Medicamento Existente

```python
# Copiar estrutura de Humira e adaptar

humira = {
    "principio_ativo": "Adalimumabe",
    "apresentacoes": {
        "20mg_seringa": Apresentacao(...),
        "40mg_seringa": Apresentacao(...),
        "80mg_caneta": Apresentacao(...)
    },
    "indicacoes": [...]
}

# Modificar conforme necessário
novo_medicamento = humira.copy()
novo_medicamento["principio_ativo"] = "Novo Princípio"
# ... etc
```

### Testar Nova Implementação

```python
# Script de teste rápido
if __name__ == "__main__":
    # Teste do novo medicamento
    gerenciador = GerenciadorMedicamentos()
    medicamentos = gerenciador.obter_medicamentos()
    
    print("Medicamentos disponíveis:", medicamentos)
    
    if "NovadrOga" in medicamentos:
        print("✅ Novo medicamento cadastrado!")
        
        indicacoes = gerenciador.obter_indicacoes("NovadrOga")
        print("Indicações:", indicacoes)
        
        apresentacoes = gerenciador.obter_apresentacoes("NovadrOga")
        print("Apresentações:", list(apresentacoes.keys()))
    else:
        print("❌ Erro ao cadastrar novo medicamento")
```

---

## Perguntas Frequentes

**P: Onde adiciono novo medicamento?**
R: Em 3 lugares: `precos.json`, `GerenciadorMedicamentos` e `obter_posologias_padrao()`.

**P: Preciso reiniciar o Streamlit?**
R: Sim, após editar `precos.json` ou modificar classes, reinicie com Ctrl+C e `streamlit run app.py`.

**P: Como testo meu novo medicamento?**
R: Acesse a interface, selecione o novo medicamento, informe um peso de teste e clique em "Calcular Custo".

**P: Posso adicionar medicamento via interface?**
R: Não, ainda não há interface para isso. Edite os arquivos e reinicie.

**P: Qual é o formato exato do JSON?**
R: Chave (medicamento em minúsculas) → apresentação (snake_case) → preço (float).

---

## Contato / Suporte

Se encontrar problemas:
1. Verifique os logs do Streamlit (console)
2. Valide a sintaxe JSON em `precos.json`
3. Confirme que os nomes dos medicamentos estão corretos
4. Consulte a documentação em `README.md` e `ARQUITETURA.md`

---

**Versão: 1.0 | Último Update: 2025**
