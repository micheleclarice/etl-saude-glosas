"""
generate_data.py
Geração de dados fictícios de prontuário eletrônico para demonstração do pipeline ETL.
Autor: Michele Santana | github.com/micheleclarice
"""

import pandas as pd
import random
from datetime import datetime, timedelta

random.seed(42)

DIAGNOSTICOS = [
    "Hipertensão Arterial", "Diabetes Mellitus Tipo 2", "Insuficiência Cardíaca",
    "DPOC", "AVC Isquêmico", "Pneumonia", "Infecção do Trato Urinário",
    "Insuficiência Renal Crônica", "Fratura de Quadril", "Sepse"
]

CONVENIOS = ["Bradesco Saúde", "Unimed", "SulAmérica", "Amil", "SUS", "Particular"]
PROCEDIMENTOS = ["Consulta Médica", "Internação", "Cirurgia", "Exame Laboratorial",
                  "Exame de Imagem", "Fisioterapia", "Home Care"]
STATUS_GLOSA = ["Aprovado", "Glosado", "Recurso Pendente", "Recurso Aprovado"]

def gerar_data_aleatoria(inicio="2023-01-01", fim="2024-12-31"):
    inicio_dt = datetime.strptime(inicio, "%Y-%m-%d")
    fim_dt = datetime.strptime(fim, "%Y-%m-%d")
    delta = fim_dt - inicio_dt
    return inicio_dt + timedelta(days=random.randint(0, delta.days))

def gerar_prontuarios(n=500):
    registros = []
    for i in range(1, n + 1):
        data_admissao = gerar_data_aleatoria()
        dias_internacao = random.randint(1, 30)
        data_alta = data_admissao + timedelta(days=dias_internacao)
        valor_cobrado = round(random.uniform(500, 50000), 2)
        glosado = random.random() < 0.25  # 25% de taxa de glosa inicial
        valor_glosado = round(valor_cobrado * random.uniform(0.05, 0.4), 2) if glosado else 0.0
        status = random.choice(["Glosado", "Recurso Pendente", "Recurso Aprovado"]) if glosado else "Aprovado"

        registros.append({
            "id_prontuario": f"PRONT-{i:05d}",
            "id_paciente": f"PAC-{random.randint(1000, 9999)}",
            "nome_paciente": f"Paciente {i}",  # anonimizado
            "idade": random.randint(18, 95),
            "sexo": random.choice(["M", "F"]),
            "diagnostico_principal": random.choice(DIAGNOSTICOS),
            "convenio": random.choice(CONVENIOS),
            "procedimento": random.choice(PROCEDIMENTOS),
            "data_admissao": data_admissao.strftime("%Y-%m-%d"),
            "data_alta": data_alta.strftime("%Y-%m-%d"),
            "dias_internacao": dias_internacao,
            "valor_cobrado": valor_cobrado,
            "valor_glosado": valor_glosado,
            "status_glosa": status,
            "auditado": random.choice([True, False]),
            "cid10": f"{random.choice(['I10','E11','J44','I63','J18','N39','N18','S72','A41'])}"
        })
    return pd.DataFrame(registros)

if __name__ == "__main__":
    df = gerar_prontuarios(500)
    df.to_csv("data/raw/prontuarios_raw.csv", index=False)
    print(f"✅ {len(df)} registros gerados em data/raw/prontuarios_raw.csv")
    print(df.head())
