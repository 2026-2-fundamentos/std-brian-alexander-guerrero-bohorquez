import pandas as pd


def build_cohort_analysis() -> pd.DataFrame:
    """
    Una tienda quiere saber si sus clientes vuelven a comprar después de su
    primera compra. Para responder, agrupe a los clientes en cohortes según
    el mes de su primera compra y mida, mes a mes, qué proporción de cada
    cohorte vuelve a comprar. Use `data/sales.csv.gz`, que tiene una fila por
    orden con su cliente (`CustomerID`) y su fecha (`OrderDate`).

    Use estas definiciones:

    - `cohort_month`: el mes de la primera compra del cliente, escrito como
      `AAAA-MM`.
    - `period_index`: los meses transcurridos desde `cohort_month`; es 0 en el
      mes de la primera compra, 1 en el mes siguiente, y así sucesivamente.
    - `active_customers`: la cantidad de clientes distintos de la cohorte que
      compraron en ese período.
    - `cohort_size`: la cantidad de clientes de la cohorte, es decir, sus
      clientes activos en el período 0.
    - `retention_rate`: `active_customers` sobre `cohort_size`.

    Genere dos archivos en `submission/`:

    1. `cohort_retention.csv`, sin el índice de Pandas, con las columnas
       `cohort_month`, `period_index`, `active_customers`, `cohort_size` y
       `retention_rate`, y una fila por cada combinación cohorte–período
       observada, ordenadas por cohorte y período.

    2. `cohort_retention_heatmap.png`, un mapa de calor de `retention_rate`
       con una fila por cohorte (eje vertical) y una columna por período
       (eje horizontal). Muestre los valores como porcentajes. Los períodos
       que todavía no se pueden observar para una cohorte no significan
       retención cero: déjelos vacíos en el mapa.

    La función también debe retornar la tabla de retención.

    Ejemplo del formato de `cohort_retention.csv`:

        cohort_month,period_index,active_customers,cohort_size,retention_rate
        2022-01,0,100,100,1.0
        2022-01,1,26,100,0.26
        ...
    """

    raise NotImplementedError

import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def build_cohort_analysis() -> pd.DataFrame:
    df = pd.read_csv("data/sales.csv.gz")
    
    df["OrderDate"] = pd.to_datetime(df["OrderDate"])
    df["order_month"] = df["OrderDate"].dt.to_period("M")
    df["cohort"] = df.groupby("CustomerID")["order_month"].transform("min")
    
    df["period_index"] = (
        (df["order_month"].dt.year - df["cohort"].dt.year) * 12
        + (df["order_month"].dt.month - df["cohort"].dt.month)
    )
    
    df["cohort_month"] = df["cohort"].astype(str)
    
    cohort_data = df.groupby(["cohort_month", "period_index"])["CustomerID"].nunique().reset_index()
    cohort_data.rename(columns={"CustomerID": "active_customers"}, inplace=True)
    
    cohort_sizes = cohort_data[cohort_data["period_index"] == 0][["cohort_month", "active_customers"]].copy()
    cohort_sizes.rename(columns={"active_customers": "cohort_size"}, inplace=True)
    
    cohort_data = cohort_data.merge(cohort_sizes, on="cohort_month")
    cohort_data["retention_rate"] = cohort_data["active_customers"] / cohort_data["cohort_size"]
    
    cohort_data = cohort_data[
        ["cohort_month", "period_index", "active_customers", "cohort_size", "retention_rate"]
    ].sort_values(["cohort_month", "period_index"])
    
    os.makedirs("submission", exist_ok=True)
    cohort_data.to_csv("submission/cohort_retention.csv", index=False)
    
    pivot = cohort_data.pivot(index="cohort_month", columns="period_index", values="retention_rate")
    
    plt.figure(figsize=(10, 8))
    sns.heatmap(pivot, annot=True, fmt=".1%", cmap="Blues")
    plt.tight_layout()
    plt.savefig("submission/cohort_retention_heatmap.png")
    plt.close()
    
    return cohort_data
