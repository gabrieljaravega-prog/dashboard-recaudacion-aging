import pandas as pd
import numpy as np
from datetime import datetime, timedelta

np.random.seed(42)

# 1. Dimensión Clientes / Pólizas (2,500 registros)
n_clientes = 2500
canales = ['Débito Automático (PAT)', 'PAC Bancario', 'Transferencia / Webpay', 'Descuento por Planilla']
segmentos = ['Individual Vida', 'Salud Complementario', 'APV / Previsional', 'Pyme Colectivo']
estados_poliza = ['Vigente', 'En Mora', 'Riesgo Cancelación', 'Caducada']

df_clientes = pd.DataFrame({
    'id_poliza': [f'POL-{100000 + i}' for i in range(n_clientes)],
    'segmento': np.random.choice(segmentos, n_clientes, p=[0.40, 0.30, 0.20, 0.10]),
    'canal_pago': np.random.choice(canales, n_clientes, p=[0.45, 0.25, 0.20, 0.10]),
    'prima_mensual_clp': np.random.choice([35000, 52000, 78000, 115000, 185000, 290000], n_clientes, p=[0.25, 0.25, 0.20, 0.15, 0.10, 0.05]),
    'ejecutivo_cartera': np.random.choice(['Cartera Digital', 'Equipo Retención A', 'Equipo Retención B', 'Canal Corporativo'], n_clientes)
})

# 2. Facturación y Recaudación Mensual (12 meses: Ene - Dic 2026)
fechas_corte = pd.date_range('2026-01-01', '2026-12-01', freq='MS')
motivos_rechazo = ['Sin rechazo', 'Fondos insuficientes', 'Tarjeta vencida / bloqueada', 'Mandato PAC revocado', 'Error de cuadratura bancaria']

registros = []
for fecha in fechas_corte:
    # Muestra activa por mes
    activos = df_clientes.sample(frac=0.92, random_state=fecha.month)
    for _, row in activos.iterrows():
        # Probabilidad de pago según canal
        prob_pago = 0.91 if 'PAT' in row['canal_pago'] or 'PAC' in row['canal_pago'] else 0.78
        pagado = np.random.rand() < prob_pago
        
        if pagado:
            dias_mora = np.random.choice([0, 5, 15], p=[0.85, 0.10, 0.05])
            fecha_pago = fecha + timedelta(days=int(dias_mora) + np.random.randint(1, 10))
            monto_recaudado = row['prima_mensual_clp']
            estado_cuota = 'Recaudada'
            rechazo = 'Sin rechazo'
        else:
            dias_mora = np.random.choice([15, 35, 65, 95], p=[0.35, 0.30, 0.20, 0.15])
            fecha_pago = pd.NaT
            monto_recaudado = 0
            estado_cuota = 'Pendiente / Mora'
            rechazo = np.random.choice(motivos_rechazo[1:], p=[0.45, 0.25, 0.20, 0.10])
            
        registros.append({
            'fecha_vencimiento': fecha,
            'fecha_pago': fecha_pago,
            'id_poliza': row['id_poliza'],
            'monto_emitido_clp': row['prima_mensual_clp'],
            'monto_recaudado_clp': monto_recaudado,
            'saldo_pendiente_clp': row['prima_mensual_clp'] - monto_recaudado,
            'dias_mora': dias_mora,
            'estado_cuota': estado_cuota,
            'motivo_rechazo': rechazo
        })

df_fact = pd.DataFrame(registros)

# Asignar tramo de Aging y Riesgo de Cancelación
def clasificar_aging(dias, estado):
    if estado == 'Recaudada':
        return 'Al día'
    elif dias <= 30:
        return '1 - 30 días'
    elif dias <= 60:
        return '31 - 60 días'
    elif dias <= 90:
        return '61 - 90 días'
    else:
        return '+90 días (Crítico)'

df_fact['tramo_aging'] = df_fact.apply(lambda x: clasificar_aging(x['dias_mora'], x['estado_cuota']), axis=1)
df_fact['riesgo_cancelacion'] = np.where(df_fact['dias_mora'] >= 60, 'Alto Riesgo',
                                np.where(df_fact['dias_mora'] >= 30, 'Riesgo Medio', 'Bajo / Controlado'))

# 3. Dimensión Calendario
cal = pd.DataFrame({'fecha': pd.date_range('2026-01-01', '2026-12-31', freq='D')})
cal['anio'] = cal['fecha'].dt.year
cal['mes_num'] = cal['fecha'].dt.month
cal['mes_nombre'] = cal['fecha'].dt.strftime('%b')
cal['trimestre'] = 'Q' + cal['fecha'].dt.quarter.astype(str)

# Exportar CSVs
df_clientes.to_csv('dim_clientes.csv', index=False, encoding='utf-8-sig')
df_fact.to_csv('fact_facturacion_recaudacion.csv', index=False, encoding='utf-8-sig')
cal.to_csv('dim_calendario.csv', index=False, encoding='utf-8-sig')

print("Archivos generados correctamente:", len(df_clientes), "pólizas y", len(df_fact), "movimientos.")