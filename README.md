# Credit Risk Pipeline (German Credit)

End-to-end pipeline na hodnotenie kreditného rizika nad datasetom **UCI German Credit** (`german.data`, 1000 záznamov, 21 stĺpcov). Projekt spája kontrolu kvality dát, analytický SQL reporting v SQLite, cost-sensitive klasifikačný model a automatizované CI/CD testy.

## Štruktúra projektu

```text
.
├── .github/workflows/ci.yml      # GitHub Actions CI workflow
├── src/risk_pipeline/
│   ├── __init__.py
│   ├── config.py                 # Schéma stĺpcov, povolené kategórie a váhy nákladov (FP=1, FN=5)
│   ├── data.py                   # Načítanie dát, dátová validácia, SQLite export a SQL agregácie
│   └── model.py                  # Sklearn pipeline (StandardScaler, OneHotEncoder, LogisticRegression)
├── tests/
│   └── test_pipeline.py          # Pytest jednotkové a integračné testy
├── risk_pipeline.py              # Hlavný vstupný skript (orchestrácia pipeline a uloženie metrík)
├── german.data                   # Vstupný UCI German Credit dataset
├── pyproject.toml                # Konfigurácia pytest a ruff
├── requirements.txt              # Závislosti projektu
└── .gitignore
```

## Kvalita dát a SQL reporting

Modul `src/risk_pipeline/data.py` zabezpečuje:
- **Validáciu vstupných dát (`validate_data`)**:
  - kontrola neprázdneho DataFrame a presnej schémy `COLUMNS` (21 stĺpcov),
  - detekcia chýbajúcich (`null`/`NaN`) hodnôt,
  - overenie cieľovej premennej `target` (`0` = dobrý úver, `1` = zlý/rizikový úver),
  - doménové obmedzenia numerických stĺpcov (`duration > 0`, `credit_amount > 0`, `age >= 18`),
  - kontrola všetkých kategorických kódov proti slovníku `VALID_CATEGORIES`.
- **SQLite vrstvu (`save_to_sqlite`, `query_risk_summary`)**:
  - uloženie validovaných dát do lokálnej SQLite databázy `data/risk.db` (tabuľka `german_credit`) s ochranou názvu tabuľky proti SQL injection,
  - SQL agregáciu rizikovosti podľa stavu bežného účtu (`checking_status`): počet úverov (`loan_count`), podiel zlých úverov v % (`bad_rate_pct`) a priemernú výšku úveru (`avg_credit_amount`).

## Cost-sensitive model kreditného rizika

Modul `src/risk_pipeline/model.py` trénuje `LogisticRegression` v scikit-learn `Pipeline` (`StandardScaler` pre numerické a `OneHotEncoder(handle_unknown="ignore")` pre kategorické premenné) na stratifikovanom rozdelení 80/20 (`test_size=0.2`, `random_state=42`):
- **Asymetrická nákladová matica**:
  - `FP = 1` (zamietnutie bonitného klienta — ušlý zisk),
  - `FN = 5` (schválenie nesplácaného úveru — 5× vyššia finančná strata).
- Váhy tried sú nastavené priamo v modeli (`class_weight={0: 1, 1: 5}`) a celková nákladová penalizácia sa vyhodnocuje ako `FP * 1 + FN * 5` spolu s `ROC-AUC` a maticou zámen. Výstupné metriky sa ukladajú do `artifacts/metrics.json` a očistený dataset do `german_credit.csv`.

## Lokálne spustenie

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux/macOS:        source .venv/bin/activate

pip install -r requirements.txt

# Spustenie celej pipeline (validácia, SQLite súhrn, tréning a metriky)
python risk_pipeline.py

# Spustenie testov
pytest -v

# Kontrola štýlu a kvality kódu
ruff check .
```

## CI/CD (GitHub Actions)

Workflow v `.github/workflows/ci.yml` sa spúšťa automaticky pri každom `push` a `pull_request` na vetvách `main` a `master` v prostredí `ubuntu-latest` s Pythonom `3.12`:
1. nainštaluje závislosti z `requirements.txt`,
2. overí kód nástrojom `ruff check .`,
3. spustí testovaciu sadu `pytest -v`,
4. overí end-to-end beh celej pipeline príkazom `python risk_pipeline.py`.
