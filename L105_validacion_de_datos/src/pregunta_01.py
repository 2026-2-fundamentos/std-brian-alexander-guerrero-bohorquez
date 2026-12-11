def main():
    """
    Antes de limpiar o analizar un conjunto de datos, un analista debe
    documentar qué problemas tiene. En este laboratorio usted no va a limpiar
    `data/ventas.csv.gz`: va a construir un reporte de calidad que deje evidencia
    de sus problemas, tal como están en el archivo.

    Lea `data/ventas.csv.gz` sin modificar sus valores. Para trabajar con los
    encabezados, normalícelos: páselos a minúsculas, elimine los espacios al
    inicio y al final (y cualquier marca BOM) y reemplace los espacios
    internos por `_`. Las columnas requeridas son `supplier_id`, `supplier`,
    `country`, `city`, `purchase_date`, `amount`, `discount`, `weight`,
    `units`, `unit_price` y `contact_email`.

    Escriba el reporte en `submission/data_quality_report.json` con estas
    claves:

    - `row_count`: cantidad de filas de datos.
    - `column_count`: cantidad de columnas.
    - `missing_required_columns`: lista ordenada de columnas requeridas que no
      están en el archivo.
    - `unexpected_columns`: lista ordenada de columnas del archivo que no son
      requeridas.
    - `duplicate_row_count`: cantidad de filas idénticas a una fila anterior.
    - `duplicate_supplier_id_row_count`: cantidad de filas cuyo `supplier_id`
      aparece más de una vez (cuente todas esas filas, no solo las
      repetidas).
    - `missing_value_count_by_column`: diccionario con la cantidad de valores
      faltantes de cada columna. Considere faltantes las celdas vacías y las
      que contienen `N/A`.
    - `invalid_email_count`: cantidad de valores de `contact_email` que no
      tienen la forma `usuario@dominio.extension`.
    - `invalid_unit_count`: cantidad de valores numéricos de `units` que no son
      enteros positivos. Los valores faltantes no se cuentan aquí.
    - `country_values`: lista ordenada de los valores distintos de `country`,
      escritos exactamente como aparecen en el archivo.

    La función también debe retornar el reporte como un diccionario.

    Ejemplo del formato del reporte:

        {
          "row_count": 103,
          "column_count": 11,
          "missing_required_columns": [],
          ...
          "country_values": [" Colombia ", "CO", ...]
        }
    """

    raise NotImplementedError


import json
import re
from pathlib import Path
import pandas as pd

def main():
    columnas_requeridas = [
        "supplier_id", "supplier", "country", "city", "purchase_date",
        "amount", "discount", "weight", "units", "unit_price", "contact_email"
    ]
    
    df = pd.read_csv("data/ventas.csv.gz", dtype=str, na_filter=False, encoding="utf-8")
    
    df.columns = [c.replace('\ufeff', '').strip().lower().replace(' ', '_') for c in df.columns]
    
    missing_required = sorted(list(set(columnas_requeridas) - set(df.columns)))
    unexpected = sorted(list(set(df.columns) - set(columnas_requeridas)))
    
    missings = {}
    for col in df.columns:
        missings[col] = int(df[col].isin(['', 'N/A']).sum())
        
    invalid_emails = 0
    if 'contact_email' in df.columns:
        patron = re.compile(r"^[^@]+@[^@]+\.[^@]+$")
        for val in df['contact_email']:
            if val not in ['', 'N/A']:
                if not patron.match(val):
                    invalid_emails += 1
                    
    invalid_units = 0
    if 'units' in df.columns:
        for val in df['units']:
            if val not in ['', 'N/A']:
                try:
                    num = float(val)
                    if num <= 0 or not num.is_integer():
                        invalid_units += 1
                except ValueError:
                    invalid_units += 1
                    
    paises = sorted(df['country'].unique().tolist()) if 'country' in df.columns else []
    
    reporte = {
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "missing_required_columns": missing_required,
        "unexpected_columns": unexpected,
        "duplicate_row_count": int(df.duplicated().sum()),
        "duplicate_supplier_id_row_count": int(df.duplicated(subset=['supplier_id'], keep=False).sum()) if 'supplier_id' in df.columns else 0,
        "missing_value_count_by_column": missings,
        "invalid_email_count": invalid_emails,
        "invalid_unit_count": invalid_units,
        "country_values": paises
    }
    
    ruta_salida = Path("submission")
    ruta_salida.mkdir(parents=True, exist_ok=True)
    
    with open(ruta_salida / "data_quality_report.json", "w", encoding="utf-8") as f:
        json.dump(reporte, f, indent=4)
        
    return reporte

if __name__ == "__main__":
    main()