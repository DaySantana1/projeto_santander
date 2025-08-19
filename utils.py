import pandas as pd
import numpy as np

def features_cashflow(trans: pd.DataFrame) -> pd.DataFrame:
    # Como só existe id_pgto, vamos tratar tudo como despesa
    despesa_mensal = (trans.groupby(["id_pgto","ano_mes"])["vl"].sum()
                      .rename("despesa"))
    
    # Se não houver receita, criamos uma coluna zero
    rec = pd.DataFrame({"ID": despesa_mensal.index.get_level_values(0).unique(), "receita": 0})
    
    desp = despesa_mensal.reset_index().rename(columns={"id_pgto":"ID"})
    
    base = pd.merge(rec, desp, on="ID", how="outer").fillna(0)
    base["fluxo_liq"] = base["receita"] - base["despesa"]
    base["margem"] = np.where(base["receita"]>0, base["fluxo_liq"]/base["receita"], 0)
    return base


def classificar_momento(base: pd.DataFrame) -> pd.DataFrame:
    # Agrega por empresa (média dos últimos 6 meses do dataset)
    recent = base.sort_values("ano_mes")
    # pegue as últimas 6 competências para cada ID
    recent = (recent.groupby("ID").tail(6)
                    .groupby("ID").agg(
                        receita_med=("receita","mean"),
                        despesa_med=("despesa","mean"),
                        fluxo_med=("fluxo_liq","mean"),
                        margem_med=("margem","mean"),
                        volatil_fluxo=("fluxo_liq","std")
                    ).fillna(0))
    # Heurística simples de estágio (ajuste depois conforme seu domínio)
    cond_inicio     = (recent["receita_med"]<recent["despesa_med"]) & (recent["receita_med"]<recent["receita_med"].median())
    cond_expansao   = (recent["fluxo_med"]>0) & (recent["volatil_fluxo"]>recent["volatil_fluxo"].median()) & (recent["margem_med"]>0.05)
    cond_maturidade = (recent["fluxo_med"]>0) & (recent["volatil_fluxo"]<=recent["volatil_fluxo"].median()) & (recent["margem_med"].between(0.05,0.25))
    # default: declínio
    recent["momento"] = "Declínio"
    recent.loc[cond_inicio, "momento"]     = "Início"
    recent.loc[cond_expansao, "momento"]   = "Expansão"
    recent.loc[cond_maturidade, "momento"] = "Maturidade"
    return recent.reset_index()

def cluster_receita_despesa(recent: pd.DataFrame, k=4, random_state=42):
    from sklearn.cluster import KMeans
    X = recent[["receita_med","despesa_med"]].replace([np.inf,-np.inf],0).fillna(0)
    km = KMeans(n_clusters=k, n_init="auto", random_state=random_state)
    labels = km.fit_predict(X)
    out = recent.copy()
    out["cluster"] = labels
    out["cx_receita"] = X["receita_med"]
    out["cx_despesa"] = X["despesa_med"]
    return out, km
