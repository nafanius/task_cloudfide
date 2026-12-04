import pandas
import re


def add_virtual_column(df: pandas.DataFrame, role: str, new_column: str) -> pandas.DataFrame:
    if not re.match(r'^[A-Za-z_]+$', new_column):
        return pandas.DataFrame()
    
    role = role.strip()
    
    cols_in_role = re.findall(r'[A-Za-z_]+', role)
    for col in cols_in_role:
        if col not in df.columns:
            return pandas.DataFrame()
        if not re.match(r'^[A-Za-z_]+$', col):
            return pandas.DataFrame()
    
    allowed_chars = set('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_0123456789+-*() ')
    if not all(c in allowed_chars for c in role):
        return pandas.DataFrame()
    
    try:
        result_df = df.copy()
        result_df[new_column] = df.eval(role)
        return result_df
    except Exception:
        return pandas.DataFrame()