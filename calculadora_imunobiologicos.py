"""
Calculadora de Custo - Medicamentos Imunobiológicos
======================================================

Aplicação Streamlit para cálculo de custo total de tratamento com medicamentos
imunobiológicos, considerando doses, posologias e indicações descritas em bulas.

Arquitetura: POO com princípios SOLID
Linguagem: Python (código, classes, métodos e variáveis em Português)
"""

import streamlit as st
import json
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import pandas as pd


# ============================================================================
# MODELOS DE DADOS (Data Classes)
# ============================================================================

@dataclass
class Apresentacao:
    """Representa uma apresentação de medicamento com dose e forma farmacêutica"""
    nome: str
    dose: float
    unidade_dose: str
    volume: float
    unidade_volume: str
    via_administracao: str
    preco_unitario: float


@dataclass
class IndeterminandoPosologia:
    """Define a posologia para uma indicação específica"""
    indicacao: str
    dose_mg_kg: Optional[float]  # Para cálculos por peso
    dose_fixa_mg: Optional[float]  # Para doses fixas
    intervalo_dias: int  # Dias entre aplicações
    semanas_indução: List[int]  # Semanas de indução (0, 2, 6, etc)
    numero_aplicacoes_indução: Optional[int] = None
    numero_aplicacoes_manutenção: Optional[int] = None


# ============================================================================
# INTERFACES (Abstract Base Classes)
# ============================================================================

class RepositorioPrecos(ABC):
    """Interface para acesso aos preços dos medicamentos"""
    
    @abstractmethod
    def obter_preco(self, medicamento: str, apresentacao: str) -> float:
        """Obtém o preço de uma apresentação específica"""
        pass
    
    @abstractmethod
    def atualizar_preco(self, medicamento: str, apresentacao: str, novo_preco: float) -> None:
        """Atualiza o preço de uma apresentação"""
        pass


class CalculadoraDose(ABC):
    """Interface para calcular doses de medicamentos"""
    
    @abstractmethod
    def calcular_dose_total(self, peso_paciente: float, posologia: IndeterminandoPosologia) -> float:
        """Calcula a dose total necessária"""
        pass
    
    @abstractmethod
    def calcular_apresentacoes_necessarias(self, dose_total: float, apresentacao: Apresentacao) -> int:
        """Calcula quantidade de apresentações necessárias"""
        pass


class GeradorRelatorio(ABC):
    """Interface para gerar relatórios dos cálculos"""
    
    @abstractmethod
    def gerar_resumo(self) -> Dict:
        """Gera um resumo dos cálculos realizados"""
        pass


# ============================================================================
# IMPLEMENTAÇÕES CONCRETAS
# ============================================================================

class RepositorioPrecosJSON(RepositorioPrecos):
    """Implementação de repositório de preços usando JSON"""
    
    def __init__(self, dados_precos: Dict):
        """
        Inicializa o repositório com dados de preços
        
        Args:
            dados_precos: Dicionário com estrutura {medicamento: {apresentacao: preco}}
        """
        self._precos = dados_precos
    
    def obter_preco(self, medicamento: str, apresentacao: str) -> float:
        """Obtém o preço de uma apresentação específica"""
        medicamento_lower = medicamento.lower()
        if medicamento_lower not in self._precos:
            raise ValueError(f"Medicamento '{medicamento}' não encontrado")
        
        if apresentacao not in self._precos[medicamento_lower]:
            raise ValueError(f"Apresentação '{apresentacao}' não encontrada para {medicamento}")
        
        return float(self._precos[medicamento_lower][apresentacao])
    
    def atualizar_preco(self, medicamento: str, apresentacao: str, novo_preco: float) -> None:
        """Atualiza o preço de uma apresentação"""
        medicamento_lower = medicamento.lower()
        if medicamento_lower not in self._precos:
            self._precos[medicamento_lower] = {}
        
        self._precos[medicamento_lower][apresentacao] = float(novo_preco)
    
    def obter_todos_precos(self) -> Dict:
        """Retorna todos os preços armazenados"""
        return self._precos.copy()


class CalculadoraDoseBase(CalculadoraDose):
    """Implementação base para cálculo de doses"""
    
    def calcular_dose_total(self, peso_paciente: float, posologia: IndeterminandoPosologia) -> float:
        """
        Calcula a dose total necessária baseada em peso ou dose fixa
        
        Args:
            peso_paciente: Peso do paciente em kg
            posologia: Dados da posologia
            
        Returns:
            Dose total em mg
        """
        # Prioridade: dose fixa > dose por kg
        if posologia.dose_fixa_mg is not None:
            return posologia.dose_fixa_mg
        
        if posologia.dose_mg_kg is not None:
            return posologia.dose_mg_kg * peso_paciente
        
        raise ValueError("Posologia sem dose definida")
    
    def calcular_apresentacoes_necessarias(self, dose_total: float, apresentacao: Apresentacao) -> int:
        """
        Calcula quantidade de apresentações necessárias
        
        Args:
            dose_total: Dose total necessária em mg
            apresentacao: Apresentação do medicamento
            
        Returns:
            Quantidade de apresentações necessárias (arredondado para cima)
        """
        if apresentacao.dose <= 0:
            raise ValueError("Dose da apresentação deve ser positiva")
        
        quantidade = dose_total / apresentacao.dose
        # Arredonda para cima pois não se pode usar meia apresentação
        return int(quantidade) if quantidade == int(quantidade) else int(quantidade) + 1


class CalculadoraCustoTratamento:
    """Calcula o custo total do tratamento com medicamentos imunobiológicos"""
    
    def __init__(self, 
                 repositorio_precos: RepositorioPrecos,
                 calculadora_dose: CalculadoraDose):
        """
        Inicializa a calculadora de custo
        
        Args:
            repositorio_precos: Implementação de repositório de preços
            calculadora_dose: Implementação de calculadora de doses
        """
        self._repositorio_precos = repositorio_precos
        self._calculadora_dose = calculadora_dose
        self._historico_calculos: List[Dict] = []
    
    def calcular_custo_ciclo_completo(self,
                                     medicamento: str,
                                     apresentacao_nome: str,
                                     apresentacao: Apresentacao,
                                     peso_paciente: float,
                                     posologia: IndeterminandoPosologia,
                                     duracao_semanas: int) -> Dict:
        """
        Calcula o custo completo de um ciclo de tratamento
        
        Args:
            medicamento: Nome do medicamento
            apresentacao_nome: Identificador da apresentação
            apresentacao: Objeto Apresentacao
            peso_paciente: Peso do paciente em kg
            posologia: Dados da posologia
            duracao_semanas: Duração total do tratamento em semanas
            
        Returns:
            Dicionário com detalhamento do cálculo
        """
        # Calcula dose necessária
        dose_por_aplicacao = self._calculadora_dose.calcular_dose_total(
            peso_paciente, posologia
        )
        
        # Calcula número de aplicações no período
        num_aplicacoes = self._calcular_numero_aplicacoes(
            duracao_semanas, posologia
        )
        
        # Dose total do período
        dose_total_periodo = dose_por_aplicacao * num_aplicacoes
        
        # Apresentações necessárias
        apresentacoes_necessarias = self._calculadora_dose.calcular_apresentacoes_necessarias(
            dose_total_periodo, apresentacao
        )
        
        # Preço unitário
        preco_unitario = self._repositorio_precos.obter_preco(medicamento, apresentacao_nome)
        
        # Custo total
        custo_total = preco_unitario * apresentacoes_necessarias
        
        # Monta resultado
        resultado = {
            "medicamento": medicamento,
            "apresentacao": apresentacao_nome,
            "peso_paciente_kg": peso_paciente,
            "dose_por_aplicacao_mg": dose_por_aplicacao,
            "numero_aplicacoes": num_aplicacoes,
            "dose_total_periodo_mg": dose_total_periodo,
            "apresentacoes_necessarias": apresentacoes_necessarias,
            "dose_apresentacao_mg": apresentacao.dose,
            "preco_unitario": preco_unitario,
            "custo_total": custo_total,
            "custo_por_aplicacao": custo_total / num_aplicacoes if num_aplicacoes > 0 else 0,
            "duracao_semanas": duracao_semanas,
            "data_calculo": datetime.now().strftime("%d/%m/%Y %H:%M")
        }
        
        # Armazena no histórico
        self._historico_calculos.append(resultado)
        
        return resultado
    
    def _calcular_numero_aplicacoes(self, duracao_semanas: int, posologia: IndeterminandoPosologia) -> int:
        """
        Calcula o número de aplicações em um período
        
        Args:
            duracao_semanas: Duração total em semanas
            posologia: Dados da posologia
            
        Returns:
            Número total de aplicações
        """
        # Semanas de indução
        num_indução = len(posologia.semanas_indução)
        
        # Semanas restantes após indução
        ultima_semana_indução = max(posologia.semanas_indução) if posologia.semanas_indução else 0
        semanas_manutenção = max(0, duracao_semanas - ultima_semana_indução)
        
        # Aplicações na manutenção
        if semanas_manutenção > 0 and posologia.intervalo_dias > 0:
            num_manutencao = semanas_manutenção * 7 // posologia.intervalo_dias
        else:
            num_manutencao = 0
        
        return num_indução + num_manutencao
    
    def obter_historico(self) -> List[Dict]:
        """Retorna o histórico de cálculos realizados"""
        return self._historico_calculos.copy()
    
    def limpar_historico(self) -> None:
        """Limpa o histórico de cálculos"""
        self._historico_calculos.clear()


class GeradorRelatorioCalculos(GeradorRelatorio):
    """Gera relatórios dos cálculos realizados"""
    
    def __init__(self, calculo_realizado: Dict):
        """
        Inicializa o gerador de relatório
        
        Args:
            calculo_realizado: Dicionário com resultado do cálculo
        """
        self._calculo = calculo_realizado
    
    def gerar_resumo(self) -> Dict:
        """Gera um resumo estruturado do cálculo"""
        return {
            "titulo": "Resumo do Cálculo de Custo",
            "medicamento": self._calculo["medicamento"],
            "indicadores": {
                "peso_paciente": f"{self._calculo['peso_paciente_kg']:.2f} kg",
                "dose_aplicacao": f"{self._calculo['dose_por_aplicacao_mg']:.2f} mg",
                "numero_aplicacoes": self._calculo["numero_aplicacoes"],
                "apresentacoes_necessarias": self._calculo["apresentacoes_necessarias"]
            },
            "custos": {
                "preco_unitario": f"R$ {self._calculo['preco_unitario']:.2f}",
                "custo_total": f"R$ {self._calculo['custo_total']:.2f}",
                "custo_por_aplicacao": f"R$ {self._calculo['custo_por_aplicacao']:.2f}"
            },
            "data": self._calculo["data_calculo"]
        }
    
    def gerar_tabela_comparativa(self, outros_calculos: List[Dict]) -> pd.DataFrame:
        """
        Gera uma tabela comparativa com múltiplos cálculos
        
        Args:
            outros_calculos: Lista de outros cálculos para comparação
            
        Returns:
            DataFrame com comparação
        """
        dados = [self._calculo] + outros_calculos
        
        df = pd.DataFrame([{
            "Medicamento": d["medicamento"],
            "Apresentação": d["apresentacao"],
            "Peso (kg)": d["peso_paciente_kg"],
            "Aplicações": d["numero_aplicacoes"],
            "Apresentações": d["apresentacoes_necessarias"],
            "Preço Unitário": f"R$ {d['preco_unitario']:.2f}",
            "Custo Total": f"R$ {d['custo_total']:.2f}",
            "Custo/Aplicação": f"R$ {d['custo_por_aplicacao']:.2f}"
        } for d in dados])
        
        return df


class GerenciadorMedicamentos:
    """Gerencia o banco de dados de medicamentos e suas apresentações"""
    
    def __init__(self):
        """Inicializa o gerenciador com os medicamentos disponíveis"""
        self._medicamentos = self._inicializar_medicamentos()
    
    def _inicializar_medicamentos(self) -> Dict[str, Dict]:
        """Inicializa a estrutura de medicamentos"""
        return {
            "Remicade": {
                "principio_ativo": "Infliximabe",
                "apresentacoes": {
                    "pó_liofilizado_100mg": Apresentacao(
                        nome="Pó Liofilizado 100mg",
                        dose=100,
                        unidade_dose="mg",
                        volume=10,
                        unidade_volume="mL",
                        via_administracao="IV",
                        preco_unitario=0.0  # Será preenchido do repositório
                    )
                },
                "indicacoes": [
                    "Artrite Reumatoide",
                    "Espondilite Anquilosante",
                    "Artrite Psoriásica",
                    "Psoríase em placa",
                    "Doença de Crohn",
                    "Doença de Crohn Fistulizante",
                    "Colite ou Retocolite Ulcerativa"
                ]
            },
            "Humira": {
                "principio_ativo": "Adalimumabe",
                "apresentacoes": {
                    "20mg_seringa": Apresentacao(
                        nome="Seringa 20mg/0,2mL",
                        dose=20,
                        unidade_dose="mg",
                        volume=0.2,
                        unidade_volume="mL",
                        via_administracao="SC",
                        preco_unitario=0.0
                    ),
                    "40mg_seringa": Apresentacao(
                        nome="Seringa 40mg/0,4mL",
                        dose=40,
                        unidade_dose="mg",
                        volume=0.4,
                        unidade_volume="mL",
                        via_administracao="SC",
                        preco_unitario=0.0
                    ),
                    "80mg_caneta": Apresentacao(
                        nome="Caneta 80mg/0,8mL",
                        dose=80,
                        unidade_dose="mg",
                        volume=0.8,
                        unidade_volume="mL",
                        via_administracao="SC",
                        preco_unitario=0.0
                    )
                },
                "indicacoes": [
                    "Artrite Reumatoide",
                    "Artrite Psoriásica",
                    "Espondilite Anquilosante",
                    "Doença de Crohn",
                    "Colite Ulcerativa",
                    "Psoríase em placas",
                    "Hidradenite Supurativa",
                    "Uveíte"
                ]
            },
            "Skyrizi": {
                "principio_ativo": "Risanquizumabe",
                "apresentacoes": {
                    "75mg_seringa": Apresentacao(
                        nome="Seringa 75mg/0,83mL",
                        dose=75,
                        unidade_dose="mg",
                        volume=0.83,
                        unidade_volume="mL",
                        via_administracao="SC",
                        preco_unitario=0.0
                    ),
                    "150mg_caneta": Apresentacao(
                        nome="Caneta 150mg/1mL",
                        dose=150,
                        unidade_dose="mg",
                        volume=1,
                        unidade_volume="mL",
                        via_administracao="SC",
                        preco_unitario=0.0
                    ),
                    "600mg_frasco_iv": Apresentacao(
                        nome="Frasco 600mg/10mL (IV)",
                        dose=600,
                        unidade_dose="mg",
                        volume=10,
                        unidade_volume="mL",
                        via_administracao="IV",
                        preco_unitario=0.0
                    )
                },
                "indicacoes": [
                    "Psoríase em placas",
                    "Artrite Psoriásica",
                    "Doença de Crohn",
                    "Colite ou Retocolite Ulcerativa"
                ]
            },
            "Stelara": {
                "principio_ativo": "Ustequinumabe",
                "apresentacoes": {
                    "45mg_seringa": Apresentacao(
                        nome="Seringa 45mg/0,5mL",
                        dose=45,
                        unidade_dose="mg",
                        volume=0.5,
                        unidade_volume="mL",
                        via_administracao="SC",
                        preco_unitario=0.0
                    ),
                    "130mg_frasco_iv": Apresentacao(
                        nome="Frasco 130mg/26mL (IV)",
                        dose=130,
                        unidade_dose="mg",
                        volume=26,
                        unidade_volume="mL",
                        via_administracao="IV",
                        preco_unitario=0.0
                    )
                },
                "indicacoes": [
                    "Psoríase em placa",
                    "Artrite Psoriásica",
                    "Doença de Crohn",
                    "Colite Ulcerativa"
                ]
            }
        }
    
    def obter_medicamentos(self) -> List[str]:
        """Retorna lista de medicamentos disponíveis"""
        return list(self._medicamentos.keys())
    
    def obter_apresentacoes(self, medicamento: str) -> Dict:
        """Retorna apresentações de um medicamento"""
        if medicamento not in self._medicamentos:
            raise ValueError(f"Medicamento '{medicamento}' não encontrado")
        return self._medicamentos[medicamento]["apresentacoes"]
    
    def obter_indicacoes(self, medicamento: str) -> List[str]:
        """Retorna indicações de um medicamento"""
        if medicamento not in self._medicamentos:
            raise ValueError(f"Medicamento '{medicamento}' não encontrado")
        return self._medicamentos[medicamento]["indicacoes"]
    
    def obter_medicamento_completo(self, medicamento: str) -> Dict:
        """Retorna todos os dados de um medicamento"""
        if medicamento not in self._medicamentos:
            raise ValueError(f"Medicamento '{medicamento}' não encontrado")
        return self._medicamentos[medicamento]
