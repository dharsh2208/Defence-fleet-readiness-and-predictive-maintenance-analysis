# Defence Fleet Readiness and Predictive Maintenance

A machine learning project that predicts whether a fleet asset will need maintenance within the next 30 days and estimates its expected downtime. The aim is to support proactive maintenance planning, reduce downtime and improve fleet availability.

> **Dataset note:** This project uses a civilian municipal fleet maintenance dataset as a stand-in for defence fleet assets. It is an analytical prototype and does not use any real defence records.

## Dataset

- **Size:** 10,000 records from 4,402 unique fleet units
- **Source:** City of Cincinnati Fleet Inventory and Fleet Preventative Maintenance and Repair Work Orders (2013 to 2023), combined into one table. Source link: [paste the dataset link here]
- **Format:** CSV (`defence_fleet_maintenance.csv`)

### Columns

| Column | Description |
|---|---|
| asset_id | Fleet asset identifier |
| equipment_category | Category of equipment (9 categories) |
| age_years | Age of the equipment |
| operating_hours | Total operating hours |
| days_since_service | Days since the last service |
| temperature_index | Equipment temperature indicator |
| vibration_index | Equipment vibration indicator |
| oil_quality_score | Oil quality measurement |
| fault_count_90d | Faults recorded in the last 90 days |
| spare_part_delay_days | Spare part procurement delay |
| maintenance_cost | Maintenance cost (US$) |
| downtime_hours | Equipment downtime |
| maintenance_required_30d | Target: maintenance needed within 30 days (1 = yes) |

### Data characteristics

- **Real or derived from real work orders:** days_since_service, fault_count_90d, maintenance_cost, downtime_hours and the target maintenance_required_30d.
- **Estimated:** equipment_category (from the workshop that handled the unit) and age_years (years since the unit's first work order).
- **Synthetic:** operating_hours, temperature_index, vibration_index, oil_quality_score and spare_part_delay_days. These are simulated and are not real sensor readings.
- **Other:** asset_id is a random identifier.
- **Engineered features:** recent_fault, serviced_last_30d and hours_per_year.

## Methodology

1. **Data cleaning:** checked missing values, duplicates and data types.
2. **Outlier handling:** Local Outlier Factor flagged 500 unusual rows. They were kept and flagged rather than deleted, because extreme values were strongly linked to maintenance need. Skewed columns were reduced with square-root and log transforms stored in new columns.
3. **EDA:** charts of maintenance need by category, correlations and distributions.
4. **Statistics:** Mann-Whitney and Kruskal-Wallis tests (SciPy) and a logistic regression (Statsmodels).
5. **Feature engineering:** one-hot encoding for equipment category and the engineered features above.
6. **Data split:** group-based train/test split on asset_id (80/20), so the same asset never appears in both sets.
7. **Models:** classification and regression, compared with cross-validation.
8. **Tracking:** experiments logged with MLflow.

## Models and results

### 1. Maintenance prediction (classification)

Test-set results at the default 0.50 threshold:

| Model | ROC-AUC | Recall | Precision | F1 |
|---|---:|---:|---:|---:|
| Logistic Regression | 0.755 | 0.588 | 0.436 | 0.500 |
| Random Forest | 0.753 | 0.572 | 0.452 | 0.505 |
| XGBoost | 0.761 | 0.621 | 0.436 | 0.512 |

Cross-validated ROC-AUC (grouped by asset): Logistic Regression 0.773, Random Forest 0.790, XGBoost 0.788.

Metrics used: precision, recall, F1, ROC-AUC, PR-AUC and the confusion matrix.

**Selected threshold: 0.35.** At this threshold XGBoost catches about 81% of units that need maintenance (recall 0.813), with a precision of 0.322. A missed failure costs more than an extra inspection, so recall was favoured. The threshold also matches the start of the Medium risk band in the dashboard.

**Risk bands:** Low (below 0.35), Medium (0.35 to 0.60) and High (0.60 or above).

### 2. Downtime prediction (regression)

Linear Regression, Random Forest and XGBoost were compared. `maintenance_cost` was removed from the inputs because it leaks information about downtime.

| Metric | XGBoost (best) |
|---|---:|
| MAE | 510 hours |
| RMSE | 684 hours |
| R² | 0.393 |

## Dashboard, app and SQL

- **Power BI dashboard** (`fleet_dashboard.pbix`): fleet overview, maintenance analysis and a predictive maintenance page with risk bands. Screenshots are in the `screenshots` folder.
- **Streamlit app** (`app.py`): enter an asset's details to see its maintenance risk, risk band and estimated downtime.
- **SQL analysis** (`fleet_queries.sql`): MySQL queries for maintenance rate by category, availability by category, fault groups and the highest-priority records.

## Technologies

Python, Pandas, NumPy, Matplotlib, Seaborn, SciPy, Statsmodels, Scikit-learn, XGBoost, MLflow, Power BI, MySQL, Streamlit, Jupyter Notebook, Git and GitHub.

## How to run

```bash
git clone <your-repository-url>
cd <project-folder>
pip install -r requirements.txt
python -m streamlit run app.py
```

The app opens in your browser. The notebook `defence_fleet.ipynb` contains the full analysis and model training.

## Limitations

- The data is a civilian municipal fleet used as a stand-in for defence assets.
- Several sensor-style columns are synthetic and do not represent real equipment behaviour.
- Each asset appears in several rows, so group-aware validation was needed to avoid data leakage.
- The downtime model is weak (R² of about 0.39) and needs better data to improve.
- Predictions support decisions only. A human must approve all maintenance actions.
- Real use would need validated defence fleet data and operational testing.

## Future work

- Use real sensor data.
- Improve accuracy with more features and model tuning.
- Add explainability, such as feature importance for each prediction.
- Add automated maintenance alerts and risk-based prioritisation.
