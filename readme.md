# 📊 Dashboard de Control de Recaudación, Morosidad (Aging) y Riesgo de Cancelación

Proyecto de análisis operativo y financiero desarrollado de extremo a extremo (**Python + SQL + Power BI**) para monitorear la efectividad de recaudación mensual, identificar cuellos de botella por canal de pago, clasificar la cartera morosa por tramos de antigüedad (*Aging*) y priorizar pólizas con alto riesgo de cancelación.

> **Nota sobre privacidad:** Todos los datos utilizados en este repositorio son 100% sintéticos y generados mediante script para fines demostrativos de portafolio profesional.

---

## 🎯 Objetivo del Proyecto
Simular un flujo real de análisis de recaudación y control de cartera en instituciones financieras, aseguradoras o previsionales, reemplazando reportes manuales por un modelo analítico automatizado que permite:
1. Medir la brecha entre **Monto Emitido** y **Monto Recaudado** (`Efectividad %`) mes a mes y por canal (`PAT`, `PAC Bancario`, `Webpay`, `Descuento por Planilla`).
2. Clasificar la deuda vencida en tramos de **Aging** (`1-30`, `31-60`, `61-90` y `+90 días`).
3. Diagnosticar las principales **causales de rechazo bancario** (*fondos insuficientes, tarjeta vencida, mandato revocado, error de cuadratura*).
4. Entregar una **bandeja operativa priorizada** de casos críticos (`Alto Riesgo`) para los equipos de retención y cobranza preventiva.

---

## 🛠️ Arquitectura y Stack Tecnológico
* **Generación y Preparación de Datos (`Python` / `pandas` / `numpy`):** Script `generar_datos_demo.py` que construye un esquema estrella (`dim_clientes`, `dim_calendario`, `fact_facturacion_recaudacion`) con 2.500 pólizas y ~27.600 movimientos anuales.
* **Modelamiento y Consultas Analíticas (`SQL Server / T-SQL`):** Script `modelo_sql_vistas.sql` con vistas consolidadas, *Common Table Expressions (CTEs)*, funciones de ventana (`LAG() OVER`) para variación mensual (*MoM*) y reglas de clasificación de riesgo.
* **Visualización e Inteligencia de Negocios (`Power BI` / `DAX`):** Archivo `Dashboard_Recaudacion.pbix` con métricas de recaudación, *Time Intelligence* y segmentación dinámica por canal, segmento y equipo ejecutivo.

---

## 📈 Vistas del Tablero

### 1. Resumen Ejecutivo y Efectividad por Canal
![Resumen Ejecutivo](screenshots/01_resumen_ejecutivo.png)

### 2. Análisis de Morosidad (Aging) y Alertas de Retención
![Aging y Alertas](screenshots/02_aging_alertas.png)

---

## 📂 Estructura del Repositorio
```text
├── generar_datos_demo.py             # Script ETL / generación de datos sintéticos en Python
├── modelo_sql_vistas.sql             # Vistas y consultas analíticas (T-SQL / PL-SQL)
├── Dashboard_Recaudacion.pbix        # Archivo fuente de Power BI Desktop
├── dim_clientes.csv                  # Dimensión de pólizas, segmentos y canales
├── dim_calendario.csv                # Dimensión de fechas y trimestres
├── fact_facturacion_recaudacion.csv  # Tabla de hechos de facturación, pagos y mora
└── screenshots/                      # Capturas de las páginas del tablero


👤 Autor
Gabriel Ignacio Jara Vega

Ingeniero en Informática | SQL, Automatización y Análisis Operativo

Correo: gabriel.jv@live.cl