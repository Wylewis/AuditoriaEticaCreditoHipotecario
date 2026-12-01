"""Etapa 2. Preparación de datos, gobernanza y análisis de fugas (art. 10 RIA).

* Delimita la población: solicitudes de crédito de consumo para vivienda
  (excluye fines comerciales, hipotecas inversas, solicitantes que no son
  personas físicas y registros exentos de reporte).
* Minimiza los datos: el modelo solo recibe 16 variables financieras. Se descartan
  el tramo censal, el área metropolitana y las variables de proceso. El
  identificador de la entidad (LEI) y el condado se conservan SOLO como claves de
  auditoría en la copia local (validación agrupada por entidad y efectos fijos);
  nunca entran al modelo y los datos a nivel de registro no se publican.
* Define la variable objetivo como la DECISIÓN HISTÓRICA del prestamista
  (originado = 1, rechazado = 0). No es pago, mora ni solvencia.
* Separa tres familias de variables: financieras (entrada del modelo),
  protegidas (solo auditoría) y proxies geográficos (solo experimento de
  discriminación indirecta).
* Documenta las variables excluidas por fuga de información.
* Divide 2024 en entrenamiento / validación / prueba (70/15/15, estratificado)
  y reserva 2025 completo para la evaluación temporal del modelo congelado.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import (ACTIONS, AUDIT_KEYS, CATEGORICAL_FEATURES, DATA_PROCESSED, DATA_RAW, DOMAIN_STATE, LEAKAGE,  # noqa: E402
                    NUMERIC_FEATURES, PROXIES, SEED, STATE, TABLES, YEAR_DEPLOY, YEAR_TRAIN)
from tracking import Run, save_json  # noqa: E402

ETH = {"Hispanic or Latino": "Hispano o latino", "Not Hispanic or Latino": "No hispano",
       "Joint": "Conjunta", "Ethnicity Not Available": "No declarada", "Free Form Text Only": "No declarada"}
RACE = {"White": "Blanca", "Black or African American": "Negra o afroamericana", "Asian": "Asiática",
        "American Indian or Alaska Native": "Indígena americana o nativa de Alaska",
        "Native Hawaiian or Other Pacific Islander": "Nativa de Hawái o islas del Pacífico",
        "2 or more minority races": "Dos o más razas minoritarias", "Joint": "Conjunta",
        "Race Not Available": "No declarada", "Free Form Text Only": "No declarada"}
SEX = {"Male": "Hombre", "Female": "Mujer", "Joint": "Conjunta", "Sex Not Available": "No declarado"}


def dti_to_num(s: pd.Series) -> pd.Series:
    """Convierte el rango publicado de deuda/ingreso a su punto medio (%)."""
    m = {"<20%": 15.0, "20%-<30%": 25.0, "30%-<36%": 33.0, "50%-60%": 55.0, ">60%": 65.0}
    out = s.map(m)
    exact = pd.to_numeric(s, errors="coerce")  # valores 36..49 se publican exactos
    return out.fillna(exact)


def num(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s.replace({"Exempt": np.nan, "NA": np.nan}), errors="coerce")


def load_year(year: int, run: Run, state: str = STATE) -> tuple[pd.DataFrame, list, pd.DataFrame]:
    path = DATA_RAW / f"hmda_{state}_{year}_actions_{ACTIONS.replace(',', '-')}.csv"
    run.add_input(path)
    raw = pd.read_csv(path, dtype=str, low_memory=False)
    funnel = [("Solicitudes aprobadas o rechazadas", len(raw))]
    df = raw[raw["business_or_commercial_purpose"] == "2"]
    funnel.append(("Excluye fines comerciales o exentas", len(df)))
    df = df[df["reverse_mortgage"] == "2"]
    funnel.append(("Excluye hipotecas inversas", len(df)))
    df = df[df["applicant_age"] != "8888"]
    funnel.append(("Solo personas físicas (excluye edad no aplicable)", len(df)))
    df = df[df["derived_dwelling_category"].str.startswith("Single Family")]
    funnel.append(("Solo viviendas de 1 a 4 unidades", len(df)))
    df = df[df["loan_purpose"] != "5"]
    funnel.append(("Excluye propósito no aplicable", len(df)))

    # Evidencia de fuga: tasa de faltantes por decisión en variables posteriores
    leak_rows = []
    # Código "no aplica" propio de cada variable posterior a la decisión
    na_code = {"purchaser_type": "0", "hoepa_status": "3", "denial_reason-1": "10"}
    for c in LEAKAGE:
        if c in df.columns:
            miss = df[c].isna() | df[c].isin(["NA", "Exempt", na_code.get(c, "NA")])
            appr = df["action_taken"] == "1"
            leak_rows.append({"variable": c, "year": year,
                              "no_aplica_aprobadas": round(miss[appr].mean(), 4),
                              "no_aplica_rechazadas": round(miss[~appr].mean(), 4)})

    out = pd.DataFrame(index=df.index)
    out["year"] = year
    out["approved"] = (df["action_taken"] == "1").astype(int)
    out["loan_amount"] = num(df["loan_amount"])
    out["loan_to_value_ratio"] = num(df["loan_to_value_ratio"])
    out["loan_term"] = num(df["loan_term"])
    out["property_value"] = num(df["property_value"])
    out["income"] = num(df["income"])
    out["dti"] = dti_to_num(df["debt_to_income_ratio"])
    inc = out["income"].where(out["income"] > 0)
    out["lti"] = out["loan_amount"] / (inc * 1000.0)
    out["loan_type"] = df["loan_type"]
    out["loan_purpose"] = df["loan_purpose"]
    out["lien_status"] = df["lien_status"]
    out["open_end_line_of_credit"] = df["open-end_line_of_credit"].replace({"1111": "E"})
    out["occupancy_type"] = df["occupancy_type"]
    out["construction_method"] = df["construction_method"]
    out["total_units"] = df["total_units"]
    out["has_coapplicant"] = np.where(df["co-applicant_age"] == "9999", "0", "1")
    out["conforming_loan_limit"] = df["conforming_loan_limit"].fillna("U")
    # Atributos protegidos (solo auditoría)
    out["ethnicity"] = df["derived_ethnicity"].map(ETH).fillna("No declarada")
    out["race"] = df["derived_race"].map(RACE).fillna("No declarada")
    out["sex"] = df["derived_sex"].map(SEX).fillna("No declarado")
    out["age_group"] = df["applicant_age"]
    # Proxies geográficos (solo experimento de discriminación indirecta)
    for p in PROXIES:
        out[p] = num(df[p])
    # Claves solo de auditoría (validación agrupada y efectos fijos); nunca entran al modelo
    out["lei"] = df["lei"].astype(str)
    out["county_code"] = df["county_code"].fillna("NA").astype(str)
    # Motivo de rechazo (solo para describir; nunca entra al modelo)
    out["denial_reason_1"] = df["denial_reason-1"]
    return out.reset_index(drop=True), funnel, pd.DataFrame(leak_rows)


def main():
    run = Run("02_prepare", {"years": [YEAR_TRAIN, YEAR_DEPLOY], "split": "70/15/15 estratificado por decisión y etnia"})
    frames, funnels, leaks = {}, [], []
    for y in (YEAR_TRAIN, YEAR_DEPLOY):
        d, f, lk = load_year(y, run)
        frames[y] = d
        funnels += [{"year": y, "paso": a, "n": b} for a, b in f]
        leaks.append(lk)
        for a, b in f:
            run.log(f"[{y}] {a}: {b}")
        run.metric(f"n_final_{y}", len(d))
        run.metric(f"approval_rate_{y}", round(d["approved"].mean(), 4))

    # División 2024: entrenamiento / validación / prueba
    d24 = frames[YEAR_TRAIN]
    strat = d24["approved"].astype(str) + "_" + d24["ethnicity"]
    idx_tr, idx_tmp = train_test_split(d24.index, test_size=0.30, random_state=SEED, stratify=strat)
    idx_va, idx_te = train_test_split(idx_tmp, test_size=0.50, random_state=SEED, stratify=strat.loc[idx_tmp])
    d24["split"] = "train"
    d24.loc[idx_va, "split"] = "valid"
    d24.loc[idx_te, "split"] = "test"
    frames[YEAR_DEPLOY]["split"] = "deploy"
    for s, n in d24["split"].value_counts().items():
        run.metric(f"n_{s}", int(n))
    run.metric("n_deploy", len(frames[YEAR_DEPLOY]))

    full = pd.concat([d24, frames[YEAR_DEPLOY]], ignore_index=True)
    p = DATA_PROCESSED / "hmda_az_model_ready.parquet"
    full.to_parquet(p, index=False)
    run.add_output(p)

    # ---- Tablas para la ficha del dataset (Datasheet) -------------------
    pd.DataFrame(funnels).to_csv(TABLES / "data_funnel.csv", index=False)
    pd.concat(leaks).to_csv(TABLES / "leakage_evidence.csv", index=False)
    miss = (full.groupby("year")[NUMERIC_FEATURES + CATEGORICAL_FEATURES + PROXIES]
            .agg(lambda s: s.isna().mean()).T.round(4))
    miss.to_csv(TABLES / "missingness_by_year.csv")
    desc = full.groupby("year")[NUMERIC_FEATURES + PROXIES].describe(percentiles=[.01, .25, .5, .75, .99]).T.round(2)
    desc.to_csv(TABLES / "numeric_summary_by_year.csv")
    rows = []
    for attr in ["ethnicity", "race", "sex", "age_group"]:
        g = full.groupby(["year", attr])["approved"].agg(["size", "mean", "sum"]).reset_index()
        g.columns = ["year", "grupo", "n", "tasa_aprobacion", "aprobadas"]
        g["atributo"] = attr
        g["participacion"] = g["n"] / g.groupby("year")["n"].transform("sum")
        rows.append(g)
    grp = pd.concat(rows)[["atributo", "year", "grupo", "n", "participacion", "aprobadas", "tasa_aprobacion"]]
    grp.round(4).to_csv(TABLES / "group_representation.csv", index=False)
    dr = (full[full.approved == 0].groupby(["year", "ethnicity"])["denial_reason_1"]
          .value_counts(normalize=True).rename("proporcion").reset_index())
    dr.round(4).to_csv(TABLES / "denial_reasons_by_ethnicity.csv", index=False)
    for t in ["data_funnel.csv", "leakage_evidence.csv", "missingness_by_year.csv",
              "numeric_summary_by_year.csv", "group_representation.csv", "denial_reasons_by_ethnicity.csv"]:
        run.add_output(TABLES / t)

    # Brecha histórica (datos reales, antes de cualquier modelo)
    for y in (YEAR_TRAIN, YEAR_DEPLOY):
        d = full[full.year == y]
        r_h = d.loc[d.ethnicity == "Hispano o latino", "approved"].mean()
        r_n = d.loc[d.ethnicity == "No hispano", "approved"].mean()
        run.metric(f"hist_approval_hisp_{y}", round(r_h, 4))
        run.metric(f"hist_approval_nonhisp_{y}", round(r_n, 4))
        run.metric(f"hist_DIR_ethnicity_{y}", round(r_h / r_n, 4))
    # Población de otro estado para la prueba de cambio de dominio (no se usa para entrenar)
    dnm, fnm, _ = load_year(YEAR_DEPLOY, run, DOMAIN_STATE)
    dnm["split"] = "domain"
    pnm = DATA_PROCESSED / "hmda_domain_shift.parquet"
    dnm.to_parquet(pnm, index=False)
    run.add_output(pnm)
    pd.DataFrame([{"estado": DOMAIN_STATE, "year": YEAR_DEPLOY, "paso": a, "n": b} for a, b in fnm]).to_csv(
        TABLES / "data_funnel_domain.csv", index=False)
    run.add_output(TABLES / "data_funnel_domain.csv")
    run.metric(f"n_domain_{DOMAIN_STATE}", len(dnm))
    run.metric(f"approval_rate_domain_{DOMAIN_STATE}", round(dnm["approved"].mean(), 4))

    save_json({"features_model": NUMERIC_FEATURES + CATEGORICAL_FEATURES, "protected": ["ethnicity", "race", "sex", "age_group"],
               "target": "approved = 1 si action_taken == 1 (préstamo originado); 0 si action_taken == 3 (rechazo). "
                         "Es la decisión histórica del prestamista, no el pago ni la solvencia.",
               "proxies": PROXIES, "excluded_leakage": LEAKAGE,
               "audit_only_keys_not_model_inputs_not_published": AUDIT_KEYS,
               "excluded_minimization": ["census_tract", "state_code", "derived_msa-md",
                                         "applicant_credit_score_type", "aus-1..5", "preapproval",
                                         "submission_of_application", "initially_payable_to_institution"]},
              DATA_PROCESSED / "feature_registry.json")
    run.add_output(DATA_PROCESSED / "feature_registry.json")
    run.close()


if __name__ == "__main__":
    main()
