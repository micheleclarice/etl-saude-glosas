"""
etl_pipeline.py
Pipeline ETL de prontuários eletrônicos — simula o fluxo Azure Data Factory → Databricks → SQL.
Autor: Michele Santana | github.com/micheleclarice

Fluxo:
  EXTRACT  → Lê CSV raw (simula Azure Blob Storage / Data Lake Gen2)
  TRANSFORM → Limpeza, validação, cálculo de indicadores de glosa
  LOAD      → Salva camadas Bronze, Silver e Gold (arquitetura Medallion)
"""

import pandas as pd
import os
from datetime import datetime

# ─────────────────────────────────────────────
# CONFIGURAÇÃO
# ─────────────────────────────────────────────
RAW_PATH      = "data/raw/prontuarios_raw.csv"
BRONZE_PATH   = "data/processed/bronze_prontuarios.parquet"
SILVER_PATH   = "data/processed/silver_prontuarios.parquet"
GOLD_PATH     = "data/processed/gold_indicadores_glosa.parquet"
LOG_PATH      = "data/processed/etl_log.txt"

os.makedirs("data/processed", exist_ok=True)

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    linha = f"[{ts}] {msg}"
    print(linha)
    with open(LOG_PATH, "a") as f:
        f.write(linha + "\n")

# ─────────────────────────────────────────────
# EXTRACT — Camada Bronze (dado bruto validado)
# ─────────────────────────────────────────────
def extract(path: str) -> pd.DataFrame:
    log(f"EXTRACT | Lendo arquivo: {path}")
    df = pd.read_csv(path)
    log(f"EXTRACT | {len(df)} registros carregados | {df.shape[1]} colunas")
    # Salva bronze: dado bruto sem transformação
    df.to_parquet(BRONZE_PATH, index=False)
    log(f"EXTRACT | Bronze salvo em {BRONZE_PATH}")
    return df

# ─────────────────────────────────────────────
# TRANSFORM — Camada Silver (dado limpo e enriquecido)
# ─────────────────────────────────────────────
def transform(df: pd.DataFrame) -> pd.DataFrame:
    log("TRANSFORM | Iniciando limpeza e enriquecimento")

    # 1. Tipos de dados
    df["data_admissao"] = pd.to_datetime(df["data_admissao"])
    df["data_alta"]     = pd.to_datetime(df["data_alta"])

    # 2. Remover duplicatas
    antes = len(df)
    df = df.drop_duplicates(subset=["id_prontuario"])
    log(f"TRANSFORM | Duplicatas removidas: {antes - len(df)}")

    # 3. Tratar nulos
    df["valor_glosado"] = df["valor_glosado"].fillna(0.0)
    df["auditado"]      = df["auditado"].fillna(False)

    # 4. Validação de negócio: data_alta >= data_admissao
    invalidos = df[df["data_alta"] < df["data_admissao"]]
    if len(invalidos) > 0:
        log(f"TRANSFORM | ⚠️ {len(invalidos)} registros com data_alta inválida — descartados")
        df = df[df["data_alta"] >= df["data_admissao"]]

    # 5. Colunas derivadas (enriquecimento)
    df["perc_glosa"]         = (df["valor_glosado"] / df["valor_cobrado"] * 100).round(2)
    df["valor_liquido"]      = (df["valor_cobrado"] - df["valor_glosado"]).round(2)
    df["mes_admissao"]       = df["data_admissao"].dt.to_period("M").astype(str)
    df["flag_alto_risco"]    = df["perc_glosa"] > 30  # glosa > 30% = alto risco
    df["categoria_internacao"] = pd.cut(
        df["dias_internacao"],
        bins=[0, 3, 7, 15, 999],
        labels=["Curta (1-3d)", "Média (4-7d)", "Prolongada (8-15d)", "Crônica (15d+)"]
    )

    log(f"TRANSFORM | Silver pronto: {len(df)} registros válidos")
    df.to_parquet(SILVER_PATH, index=False)
    log(f"TRANSFORM | Silver salvo em {SILVER_PATH}")
    return df

# ─────────────────────────────────────────────
# LOAD — Camada Gold (agregados analíticos)
# ─────────────────────────────────────────────
def load(df: pd.DataFrame) -> pd.DataFrame:
    log("LOAD | Gerando indicadores Gold (agregações analíticas)")

    gold = df.groupby(["convenio", "mes_admissao"]).agg(
        total_prontuarios    = ("id_prontuario", "count"),
        total_cobrado        = ("valor_cobrado", "sum"),
        total_glosado        = ("valor_glosado", "sum"),
        total_liquido        = ("valor_liquido", "sum"),
        media_perc_glosa     = ("perc_glosa", "mean"),
        casos_alto_risco     = ("flag_alto_risco", "sum"),
        media_dias_internacao= ("dias_internacao", "mean"),
    ).reset_index()

    gold["media_perc_glosa"]      = gold["media_perc_glosa"].round(2)
    gold["media_dias_internacao"] = gold["media_dias_internacao"].round(1)
    gold["taxa_alto_risco_perc"]  = (gold["casos_alto_risco"] / gold["total_prontuarios"] * 100).round(2)

    gold.to_parquet(GOLD_PATH, index=False)
    log(f"LOAD | Gold salvo em {GOLD_PATH} | {len(gold)} linhas de indicadores")

    # Resumo executivo no console
    total_glosa_perc = (df["valor_glosado"].sum() / df["valor_cobrado"].sum() * 100)
    log("─" * 55)
    log(f"📊 RESUMO EXECUTIVO DO PIPELINE")
    log(f"   Prontuários processados : {len(df)}")
    log(f"   Total cobrado           : R$ {df['valor_cobrado'].sum():,.2f}")
    log(f"   Total glosado           : R$ {df['valor_glosado'].sum():,.2f}")
    log(f"   Taxa de glosa geral     : {total_glosa_perc:.2f}%")
    log(f"   Casos de alto risco     : {df['flag_alto_risco'].sum()}")
    log("─" * 55)

    return gold

# ─────────────────────────────────────────────
# ORQUESTRADOR
# ─────────────────────────────────────────────
if __name__ == "__main__":
    log("=" * 55)
    log("🚀 PIPELINE ETL DE SAÚDE — INICIANDO")
    log("=" * 55)

    df_raw    = extract(RAW_PATH)
    df_silver = transform(df_raw)
    df_gold   = load(df_silver)

    log("✅ PIPELINE CONCLUÍDO COM SUCESSO")
