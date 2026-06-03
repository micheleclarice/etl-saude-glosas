-- ============================================================
-- analise_glosas.sql
-- Análise de glosas hospitalares — Camada Gold
-- Autor: Michele Santana | github.com/micheleclarice
-- Compatível com: Azure Synapse Analytics / Databricks SQL
-- ============================================================


-- ─────────────────────────────────────────────────────────────
-- 1. VISÃO GERAL: Taxa de glosa por convênio
-- ─────────────────────────────────────────────────────────────
SELECT
    convenio,
    COUNT(*)                                              AS total_prontuarios,
    SUM(valor_cobrado)                                    AS total_cobrado,
    SUM(valor_glosado)                                    AS total_glosado,
    ROUND(SUM(valor_glosado) / SUM(valor_cobrado) * 100, 2) AS taxa_glosa_perc,
    SUM(CASE WHEN flag_alto_risco THEN 1 ELSE 0 END)      AS casos_alto_risco
FROM silver_prontuarios
GROUP BY convenio
ORDER BY taxa_glosa_perc DESC;


-- ─────────────────────────────────────────────────────────────
-- 2. TENDÊNCIA MENSAL: Evolução da glosa ao longo do tempo
-- ─────────────────────────────────────────────────────────────
SELECT
    mes_admissao,
    SUM(valor_cobrado)                                        AS total_cobrado,
    SUM(valor_glosado)                                        AS total_glosado,
    ROUND(SUM(valor_glosado) / SUM(valor_cobrado) * 100, 2)  AS taxa_glosa_perc,
    COUNT(*)                                                  AS qtd_prontuarios
FROM silver_prontuarios
GROUP BY mes_admissao
ORDER BY mes_admissao;


-- ─────────────────────────────────────────────────────────────
-- 3. TOP 10: Diagnósticos com maior valor glosado
-- ─────────────────────────────────────────────────────────────
SELECT
    diagnostico_principal,
    cid10,
    COUNT(*)                AS total_casos,
    SUM(valor_cobrado)      AS total_cobrado,
    SUM(valor_glosado)      AS total_glosado,
    ROUND(AVG(perc_glosa), 2) AS media_perc_glosa
FROM silver_prontuarios
WHERE valor_glosado > 0
GROUP BY diagnostico_principal, cid10
ORDER BY total_glosado DESC
LIMIT 10;


-- ─────────────────────────────────────────────────────────────
-- 4. CASOS CRÍTICOS: Prontuários de alto risco para auditoria
-- ─────────────────────────────────────────────────────────────
SELECT
    id_prontuario,
    convenio,
    diagnostico_principal,
    procedimento,
    valor_cobrado,
    valor_glosado,
    perc_glosa,
    status_glosa,
    dias_internacao,
    categoria_internacao
FROM silver_prontuarios
WHERE flag_alto_risco = TRUE
  AND status_glosa IN ('Glosado', 'Recurso Pendente')
ORDER BY valor_glosado DESC
LIMIT 50;


-- ─────────────────────────────────────────────────────────────
-- 5. OPORTUNIDADE DE RECUPERAÇÃO: Recursos pendentes por convênio
-- ─────────────────────────────────────────────────────────────
SELECT
    convenio,
    COUNT(*)           AS prontuarios_pendentes,
    SUM(valor_glosado) AS valor_em_risco,
    ROUND(AVG(dias_internacao), 1) AS media_dias
FROM silver_prontuarios
WHERE status_glosa = 'Recurso Pendente'
GROUP BY convenio
ORDER BY valor_em_risco DESC;


-- ─────────────────────────────────────────────────────────────
-- 6. IMPACTO DA AUDITORIA: Comparação auditado vs não auditado
-- ─────────────────────────────────────────────────────────────
SELECT
    auditado,
    COUNT(*)                                              AS total,
    ROUND(AVG(perc_glosa), 2)                             AS media_perc_glosa,
    SUM(valor_glosado)                                    AS total_glosado,
    SUM(valor_cobrado)                                    AS total_cobrado
FROM silver_prontuarios
GROUP BY auditado;
