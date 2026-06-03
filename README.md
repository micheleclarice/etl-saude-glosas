# 🏥 Pipeline ETL de Saúde — Análise de Glosas Hospitalares

> **Projeto de portfólio** | Engenharia de Dados aplicada à saúde  
> Autor: [Michele Santana](https://github.com/micheleclarice) · [LinkedIn](https://www.linkedin.com/in/micheleclarice)

---

## 📌 Contexto do Problema

Glosas hospitalares representam um dos maiores desafios financeiros das operadoras e prestadores de saúde no Brasil. Uma **glosa** ocorre quando a operadora de plano de saúde recusa total ou parcialmente o pagamento de um procedimento cobrado pelo prestador — por inconsistências na documentação, divergências contratuais ou ausência de autorização prévia.

Como **Enfermeira Auditora Sênior**, atuei por 15 anos na linha de frente desse problema, alcançando uma **redução de 60% nas glosas técnicas** por meio de governança de dados e prontuário eletrônico. Este projeto replica — com dados fictícios — o pipeline de dados que eu gerenciava manualmente, agora automatizado com Python e arquitetura Medallion.

---

## 🎯 Objetivo

Construir um pipeline ETL completo que:

- **Extrai** dados brutos de prontuários eletrônicos (simulando Azure Blob Storage / Data Lake Gen2)
- **Transforma** e valida os dados com regras de negócio da área de auditoria hospitalar
- **Carrega** indicadores analíticos em camadas Bronze → Silver → Gold
- **Visualiza** os resultados com queries SQL e gráficos prontos para dashboards

---

## 🏗️ Arquitetura do Pipeline

```
┌─────────────────────────────────────────────────────────────┐
│                    ARQUITETURA MEDALLION                     │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  [CSV / Azure Blob]                                         │
│         │                                                   │
│         ▼                                                   │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────────┐ │
│  │   BRONZE    │───▶│   SILVER    │───▶│      GOLD       │ │
│  │  Dado bruto │    │ Dado limpo  │    │  Indicadores    │ │
│  │  validado   │    │ enriquecido │    │  analíticos     │ │
│  └─────────────┘    └─────────────┘    └─────────────────┘ │
│         │                  │                    │           │
│    .parquet            .parquet              .parquet       │
│                                                             │
│  [Databricks / Azure Synapse Analytics / SQL]               │
└─────────────────────────────────────────────────────────────┘
```

**Stack tecnológico:**

| Camada | Ferramenta | Papel |
|--------|-----------|-------|
| Ingestão | Azure Data Factory | Orquestração e coleta dos dados |
| Armazenamento | Azure Data Lake Gen2 | Repositório das camadas Medallion |
| Processamento | Databricks (PySpark/Python) | Transformação e regras de negócio |
| Análise | Azure Synapse Analytics | Queries SQL sobre a camada Gold |
| Visualização | Power BI / Matplotlib | Dashboards e relatórios de glosa |

> **Nota:** Este repositório simula o pipeline localmente com Python puro e Pandas, mantendo a mesma lógica e arquitetura aplicável em ambiente Azure/Databricks.

---

## 📁 Estrutura do Projeto

```
etl-saude/
├── data/
│   ├── raw/                        # Dados brutos de entrada
│   │   └── prontuarios_raw.csv     # 500 prontuários fictícios gerados
│   └── processed/                  # Saídas do pipeline
│       ├── bronze_prontuarios.parquet
│       ├── silver_prontuarios.parquet
│       ├── gold_indicadores_glosa.parquet
│       └── etl_log.txt             # Log de execução
├── notebooks/
│   └── analise_exploratoria.py     # Análise com visualizações (estilo Databricks)
├── sql/
│   └── analise_glosas.sql          # 6 queries analíticas prontas
├── src/
│   ├── generate_data.py            # Gerador de dados fictícios
│   └── etl_pipeline.py             # Pipeline ETL principal (E → T → L)
├── docs/                           # Gráficos gerados automaticamente
├── requirements.txt
└── README.md
```

---

## 🔄 O Pipeline em Detalhes

### EXTRACT — Camada Bronze
- Lê o arquivo CSV bruto (simulando Azure Blob Storage)
- Persiste o dado **sem alterações** no formato Parquet (Bronze)
- Garante rastreabilidade: o dado original é sempre preservado

### TRANSFORM — Camada Silver
Aplica as seguintes regras de negócio da auditoria hospitalar:

| Transformação | Lógica |
|--------------|--------|
| Tipagem de datas | `data_admissao` e `data_alta` convertidas para datetime |
| Deduplicação | Remove prontuários duplicados por `id_prontuario` |
| Validação temporal | Descarta registros com `data_alta < data_admissao` |
| `perc_glosa` | `(valor_glosado / valor_cobrado) * 100` |
| `valor_liquido` | `valor_cobrado - valor_glosado` |
| `flag_alto_risco` | `True` se `perc_glosa > 30%` |
| `categoria_internacao` | Curta / Média / Prolongada / Crônica |

### LOAD — Camada Gold
Agrega indicadores por **convênio × mês**:
- Total cobrado, glosado e líquido
- Taxa média de glosa
- Casos de alto risco
- Média de dias de internação

---

## 📊 Análises disponíveis (SQL)

O arquivo `sql/analise_glosas.sql` contém 6 queries prontas para rodar no Azure Synapse Analytics ou Databricks SQL:

1. **Taxa de glosa por convênio** — ranking geral
2. **Tendência mensal** — evolução ao longo do tempo
3. **Top 10 diagnósticos** com maior valor glosado
4. **Casos críticos** para priorização de auditoria
5. **Oportunidade de recuperação** — recursos pendentes
6. **Impacto da auditoria** — auditado vs. não auditado

---

## 🚀 Como Executar

### Pré-requisitos
```bash
python >= 3.10
pip install -r requirements.txt
```

### Passo a passo

```bash
# 1. Clone o repositório
git clone https://github.com/micheleclarice/etl-saude-glosas.git
cd etl-saude-glosas

# 2. Instale as dependências
pip install -r requirements.txt

# 3. Gere os dados fictícios
python src/generate_data.py

# 4. Execute o pipeline ETL
python src/etl_pipeline.py

# 5. Rode a análise exploratória e gere os gráficos
python notebooks/analise_exploratoria.py
```

### Saída esperada do pipeline
```
[2024-01-15 10:30:00] 🚀 PIPELINE ETL DE SAÚDE — INICIANDO
[2024-01-15 10:30:00] EXTRACT | 500 registros carregados | 16 colunas
[2024-01-15 10:30:01] TRANSFORM | Silver pronto: 498 registros válidos
[2024-01-15 10:30:01] ─────────────────────────────────────────────────────
[2024-01-15 10:30:01] 📊 RESUMO EXECUTIVO DO PIPELINE
[2024-01-15 10:30:01]    Prontuários processados : 498
[2024-01-15 10:30:01]    Total cobrado           : R$ 6.234.890,45
[2024-01-15 10:30:01]    Total glosado           : R$ 1.421.203,18
[2024-01-15 10:30:01]    Taxa de glosa geral     : 22.80%
[2024-01-15 10:30:01]    Casos de alto risco     : 87
[2024-01-15 10:30:01] ✅ PIPELINE CONCLUÍDO COM SUCESSO
```

---

## 💡 Conexão com Experiência Real

Este projeto foi inspirado em um case real vivido durante minha atuação como **Enfermeira Auditora Sênior** no Grupo Vitalmed e no Hospital Evangélico da Bahia:

- ✅ Redução de **60% nas glosas técnicas** via implantação de Prontuário Eletrônico
- ✅ Análise de **contas de Home Care** para recuperação de valores glosados
- ✅ Negociação com operadoras e seguradoras com base em dados estruturados

A transição da auditoria manual em Excel para pipelines automatizados em Python e Azure é exatamente o que este projeto demonstra.

---

## 📈 Próximos Passos

- [ ] Migrar para PySpark no Databricks (processamento distribuído)
- [ ] Adicionar orquestração com Apache Airflow
- [ ] Conectar ao Power BI via Azure Synapse Analytics
- [ ] Implementar testes de qualidade de dados com Great Expectations
- [ ] Adicionar camada de ML: modelo preditivo de risco de glosa

---

## 🤝 Contato

**Michele Santana**  
Especialista em Produtos Digitais | Scrum Master | Data Engineer | 15 anos em Saúde

- 🔗 [LinkedIn](https://www.linkedin.com/in/micheleclarice)
- 💼 [Portfólio](https://onboarding-growth-analyzchmue0d.gamma.site/)
- 📧 micheleclarice@hotmail.com

---

*Dados utilizados neste projeto são 100% fictícios, gerados para fins educacionais e de demonstração.*
