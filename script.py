
# Vou criar um resumo estruturado dos medicamentos a partir das bulas

medicamentos_info = {
    "Remicade": {
        "principio_ativo": "Infliximabe",
        "apresentacoes": {
            "pó_liofilizado_100mg": {
                "dose": 100,
                "unidade": "mg",
                "via": "IV",
                "volume_reconstituição": 10,
                "unidade_volume": "mL"
            }
        },
        "indicacoes": [
            "Artrite Reumatoide",
            "Espondilite Anquilosante",
            "Artrite Psoriásica",
            "Psoríase em placa",
            "Doença de Crohn",
            "Doença de Crohn Fistulizante",
            "Colite ou Retocolite Ulcerativa"
        ],
        "posologias": {
            "artrite_reumatoide": {
                "dose_inicial": "3 mg/kg ou 10 mg/kg",
                "intervalo": "a cada 4 ou 8 semanas",
                "semanas_indução": [0, 2, 6]
            },
            "doença_crohn": {
                "dose": "5 mg/kg",
                "intervalo_indução": [0, 2, 6],
                "intervalo_manutenção": "a cada 8 semanas"
            }
        }
    },
    "Humira": {
        "principio_ativo": "Adalimumabe",
        "apresentacoes": {
            "20mg_seringa": {
                "dose": 20,
                "unidade": "mg",
                "via": "SC",
                "volume": 0.2,
                "unidade_volume": "mL"
            },
            "40mg_seringa": {
                "dose": 40,
                "unidade": "mg",
                "via": "SC",
                "volume": 0.4,
                "unidade_volume": "mL"
            },
            "80mg_caneta": {
                "dose": 80,
                "unidade": "mg",
                "via": "SC",
                "volume": 0.8,
                "unidade_volume": "mL"
            }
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
            "75mg_seringa": {
                "dose": 75,
                "unidade": "mg",
                "via": "SC",
                "volume": 0.83,
                "unidade_volume": "mL"
            },
            "150mg_caneta": {
                "dose": 150,
                "unidade": "mg",
                "via": "SC",
                "volume": 1,
                "unidade_volume": "mL"
            },
            "600mg_frasco_iv": {
                "dose": 600,
                "unidade": "mg",
                "via": "IV",
                "volume": 10,
                "unidade_volume": "mL"
            }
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
            "45mg_seringa": {
                "dose": 45,
                "unidade": "mg",
                "via": "SC",
                "volume": 0.5,
                "unidade_volume": "mL"
            },
            "130mg_frasco_iv": {
                "dose": 130,
                "unidade": "mg",
                "via": "IV",
                "volume": 26,
                "unidade_volume": "mL"
            }
        },
        "indicacoes": [
            "Psoríase em placa",
            "Artrite Psoriásica",
            "Doença de Crohn",
            "Colite Ulcerativa"
        ]
    }
}

# Estrutura básica do JSON de preços que será configurável
preco_template = {
    "remicade": {
        "pó_liofilizado_100mg": 3500.00
    },
    "humira": {
        "20mg_seringa": 800.00,
        "40mg_seringa": 1200.00,
        "80mg_caneta": 2000.00
    },
    "skyrizi": {
        "75mg_seringa": 1500.00,
        "150mg_caneta": 2800.00,
        "600mg_frasco_iv": 5000.00
    },
    "stelara": {
        "45mg_seringa": 1000.00,
        "130mg_frasco_iv": 3000.00
    }
}

print("✓ Estrutura de medicamentos preparada")
print("\nMedicamentos mapeados:")
for med in medicamentos_info.keys():
    print(f"  - {med}")
