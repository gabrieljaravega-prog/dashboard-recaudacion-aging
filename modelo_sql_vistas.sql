/* ============================================================================
   MODELO ANALÍTICO DE RECAUDACIÓN, MOROSIDAD (AGING) Y RIESGO DE CANCELACIÓN
   Autor: Gabriel Ignacio Jara Vega
   Motor: SQL Server (T-SQL) / Adaptable a Oracle PL/SQL
   ============================================================================ */

-- 1. Vista consolidada de cartera y estados de pago
CREATE OR ALTER VIEW dbo.vw_recaudacion_consolidada AS
SELECT 
    f.fecha_vencimiento,
    YEAR(f.fecha_vencimiento) AS anio,
    MONTH(f.fecha_vencimiento) AS mes,
    c.id_poliza,
    c.segmento,
    c.canal_pago,
    c.ejecutivo_cartera,
    f.monto_emitido_clp,
    f.monto_recaudado_clp,
    f.saldo_pendiente_clp,
    f.dias_mora,
    f.estado_cuota,
    f.motivo_rechazo,
    CASE 
        WHEN f.estado_cuota = 'Recaudada' THEN 'Al día'
        WHEN f.dias_mora <= 30 THEN '1 - 30 días'
        WHEN f.dias_mora <= 60 THEN '31 - 60 días'
        WHEN f.dias_mora <= 90 THEN '61 - 90 días'
        ELSE '+90 días (Crítico)'
    END AS tramo_aging,
    CASE 
        WHEN f.dias_mora >= 60 THEN 'Alto Riesgo'
        WHEN f.dias_mora >= 30 THEN 'Riesgo Medio'
        ELSE 'Bajo / Controlado'
    END AS riesgo_cancelacion
FROM dbo.fact_facturacion_recaudacion f
INNER JOIN dbo.dim_clientes c 
    ON f.id_poliza = c.id_poliza;
GO

-- 2. KPI Mensual de Efectividad de Recaudación y Variación MoM (Window Functions)
WITH resumen_mensual AS (
    SELECT 
        anio,
        mes,
        SUM(monto_emitido_clp) AS total_emitido,
        SUM(monto_recaudado_clp) AS total_recaudado,
        SUM(saldo_pendiente_clp) AS saldo_moroso,
        CAST(SUM(monto_recaudado_clp) * 100.0 / NULLIF(SUM(monto_emitido_clp), 0) AS DECIMAL(5,2)) AS efectividad_pct
    FROM dbo.vw_recaudacion_consolidada
    GROUP BY anio, mes
)
SELECT 
    anio,
    mes,
    total_emitido,
    total_recaudado,
    saldo_moroso,
    efectividad_pct,
    LAG(efectividad_pct) OVER (ORDER BY anio, mes) AS efectividad_mes_anterior,
    efectividad_pct - LAG(efectividad_pct) OVER (ORDER BY anio, mes) AS variacion_mom_pp
FROM resumen_mensual
ORDER BY anio, mes;
GO

-- 3. Alerta operativa: Pólizas críticas (+60 días mora) para gestión preventiva
SELECT 
    id_poliza,
    segmento,
    canal_pago,
    ejecutivo_cartera,
    COUNT(*) AS cuotas_impagas,
    MAX(dias_mora) AS max_dias_mora,
    SUM(saldo_pendiente_clp) AS deuda_total_clp,
    MAX(motivo_rechazo) AS ultimo_rechazo
FROM dbo.vw_recaudacion_consolidada
WHERE riesgo_cancelacion = 'Alto Riesgo'
GROUP BY id_poliza, segmento, canal_pago, ejecutivo_cartera
HAVING SUM(saldo_pendiente_clp) > 0
ORDER BY max_dias_mora DESC, deuda_total_clp DESC;
GO