import pandas as pd
from functools import lru_cache
import os

# Verifica se o arquivo existe
def check_file_exists(path: str):
    if not os.path.exists(path):
        raise FileNotFoundError(f"O arquivo '{path}' não foi encontrado. Verifique se ele está na pasta correta.")
    return path

@lru_cache(maxsize=4)
def load_empresas(path: str = "data/empresas.csv") -> pd.DataFrame:
    path = check_file_exists(path)
    df = pd.read_csv(path, parse_dates=["dt_refe", "dt_abrt"])
    # Normalizações úteis
    df["ano_mes"] = df["dt_refe"].dt.to_period("M").astype(str)
    return df

@lru_cache(maxsize=4)
def load_transacoes(path: str = "data/transacoes.csv") -> pd.DataFrame:
    path = check_file_exists(path)
    df = pd.read_csv(path, parse_dates=["dt_refe"])
    df["ano_mes"] = df["dt_refe"].dt.to_period("M").astype(str)
    return df

def resumo_universo(empresas: pd.DataFrame, trans: pd.DataFrame) -> dict:
    # Universo de empresas (master + quem aparece nas transações)
    ids_trans = pd.Index(trans["id_pgto"])  # só existe id_pgto
    total_empresas = pd.Index(empresas["ID"]).union(ids_trans).nunique()
    return {"total_empresas": total_empresas}
