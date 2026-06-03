# Análise Exploratória — Pipeline ETL de Saúde
# Autor: Michele Santana | github.com/micheleclarice
# Simula ambiente Databricks Notebook

# %%
# Célula 1 — Imports e configuração
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns
import warnings
warnings.filterwarnings("ignore")

sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams["figure.dpi"] = 120
plt.rcParams["font.family"] = "sans-serif"

# %%
# Célula 2 — Carrega camada Silver (pós-transformação)
df = pd.read_parquet("../data/processed/silver_prontuarios.parquet")
print(f"Shape: {df.shape}")
df.head()

# %%
# Célula 3 — KPIs principais
total_cobrado  = df["valor_cobrado"].sum()
total_glosado  = df["valor_glosado"].sum()
taxa_glosa     = total_glosado / total_cobrado * 100
alto_risco     = df["flag_alto_risco"].sum()

print("=" * 50)
print(f"  Total cobrado  : R$ {total_cobrado:>12,.2f}")
print(f"  Total glosado  : R$ {total_glosado:>12,.2f}")
print(f"  Taxa de glosa  :    {taxa_glosa:>9.2f}%")
print(f"  Casos alto risco:   {alto_risco:>9}")
print("=" * 50)

# %%
# Célula 4 — Taxa de glosa por convênio
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

glosa_convenio = (
    df.groupby("convenio")
    .agg(total_cobrado=("valor_cobrado","sum"), total_glosado=("valor_glosado","sum"))
    .assign(taxa_glosa=lambda x: x["total_glosado"] / x["total_cobrado"] * 100)
    .sort_values("taxa_glosa", ascending=True)
)

# Barras horizontais — taxa de glosa
glosa_convenio["taxa_glosa"].plot(
    kind="barh", ax=axes[0], color="#4C72B0", edgecolor="white"
)
axes[0].set_title("Taxa de Glosa por Convênio (%)", fontweight="bold")
axes[0].xaxis.set_major_formatter(mtick.PercentFormatter())
axes[0].set_xlabel("")

# Pizza — distribuição do valor glosado
glosa_convenio["total_glosado"].plot(
    kind="pie", ax=axes[1], autopct="%1.1f%%", startangle=140,
    colors=sns.color_palette("muted", len(glosa_convenio))
)
axes[1].set_title("Distribuição do Valor Glosado por Convênio", fontweight="bold")
axes[1].set_ylabel("")

plt.tight_layout()
plt.savefig("../docs/grafico_glosa_convenio.png", bbox_inches="tight")
plt.show()
print("✅ Gráfico salvo em docs/grafico_glosa_convenio.png")

# %%
# Célula 5 — Tendência mensal da glosa
tendencia = (
    df.groupby("mes_admissao")
    .agg(taxa_glosa=("perc_glosa","mean"), total_glosado=("valor_glosado","sum"))
    .reset_index()
)

fig, ax1 = plt.subplots(figsize=(12, 5))
ax2 = ax1.twinx()

ax1.bar(tendencia["mes_admissao"], tendencia["total_glosado"],
        color="#4C72B0", alpha=0.6, label="Valor Glosado (R$)")
ax2.plot(tendencia["mes_admissao"], tendencia["taxa_glosa"],
         color="#C44E52", marker="o", linewidth=2, label="Taxa Média de Glosa (%)")

ax1.set_title("Evolução Mensal — Valor Glosado e Taxa de Glosa", fontweight="bold")
ax1.set_xlabel("Mês")
ax1.set_ylabel("Valor Glosado (R$)")
ax2.set_ylabel("Taxa Média de Glosa (%)")
ax1.tick_params(axis="x", rotation=45)

lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")

plt.tight_layout()
plt.savefig("../docs/grafico_tendencia_mensal.png", bbox_inches="tight")
plt.show()
print("✅ Gráfico salvo em docs/grafico_tendencia_mensal.png")

# %%
# Célula 6 — Top diagnósticos glosados
top_diag = (
    df[df["valor_glosado"] > 0]
    .groupby("diagnostico_principal")["valor_glosado"].sum()
    .sort_values(ascending=True)
    .tail(8)
)

fig, ax = plt.subplots(figsize=(10, 5))
top_diag.plot(kind="barh", ax=ax, color="#55A868", edgecolor="white")
ax.set_title("Top 8 Diagnósticos com Maior Valor Glosado", fontweight="bold")
ax.set_xlabel("Valor Glosado (R$)")
ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"R$ {x:,.0f}"))
plt.tight_layout()
plt.savefig("../docs/grafico_top_diagnosticos.png", bbox_inches="tight")
plt.show()
print("✅ Gráfico salvo em docs/grafico_top_diagnosticos.png")

# %%
# Célula 7 — Impacto da auditoria
auditoria = df.groupby("auditado").agg(
    media_perc_glosa=("perc_glosa","mean"),
    total_casos=("id_prontuario","count")
).reset_index()
auditoria["auditado"] = auditoria["auditado"].map({True:"Auditado", False:"Não Auditado"})

fig, ax = plt.subplots(figsize=(7, 4))
sns.barplot(data=auditoria, x="auditado", y="media_perc_glosa",
            palette=["#4C72B0","#C44E52"], ax=ax)
ax.set_title("Impacto da Auditoria na Taxa Média de Glosa", fontweight="bold")
ax.set_ylabel("Taxa Média de Glosa (%)")
ax.set_xlabel("")
plt.tight_layout()
plt.savefig("../docs/grafico_impacto_auditoria.png", bbox_inches="tight")
plt.show()
print("✅ Gráfico salvo em docs/grafico_impacto_auditoria.png")
