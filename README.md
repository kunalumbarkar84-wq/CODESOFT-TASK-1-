# CODSOFT — Task 1: Titanic Survival Prediction

Data Science internship task from **CodSoft**. Builds a machine learning
pipeline on the classic Titanic dataset that predicts whether a passenger
survived the disaster based on features such as age, sex, ticket class,
fare, and family size.

## Dataset

`data/titanic.csv` — 891 passengers with the following columns:

| Column      | Description                                           |
|-------------|-------------------------------------------------------|
| PassengerId | Unique passenger ID                                   |
| Survived    | Target (0 = did not survive, 1 = survived)            |
| Pclass      | Ticket class (1st / 2nd / 3rd)                        |
| Name, Sex   | Passenger name and gender                             |
| Age         | Age in years                                          |
| SibSp       | # of siblings / spouses aboard                        |
| Parch       | # of parents / children aboard                        |
| Ticket      | Ticket number                                         |
| Fare        | Fare paid                                             |
| Cabin       | Cabin number (mostly missing)                         |
| Embarked    | Port of embarkation (C / Q / S)                       |

Source: [datasciencedojo/datasets](https://github.com/datasciencedojo/datasets/blob/master/titanic.csv).

## Approach

1. **Feature engineering** — derive `FamilySize`, `IsAlone`, `Title` (extracted
   from `Name`), and `HasCabin`.
2. **Preprocessing pipeline** (`sklearn.compose.ColumnTransformer`):
   - Numeric: median imputation + standard scaling.
   - Categorical: most-frequent imputation + one-hot encoding.
3. **Models compared**:
   - Logistic Regression (`max_iter=1000`)
   - Random Forest (`n_estimators=300`, `max_depth=6`)
4. **Evaluation** on a stratified 80/20 train/test split: accuracy,
   precision, recall, F1, and ROC-AUC. Best model (by F1) is persisted to
   `outputs/best_model.joblib`.

## Results

Stratified hold-out test set (179 passengers):

| Model               | Accuracy | Precision | Recall | F1     | ROC-AUC |
|---------------------|----------|-----------|--------|--------|---------|
| Logistic Regression | 0.8324   | 0.8000    | 0.7536 | 0.7761 | 0.8715  |
| Random Forest       | 0.8212   | 0.8246    | 0.6812 | 0.7460 | 0.8511  |

Logistic Regression was selected as the best model by F1-score.

## Run it

```bash
pip install -r requirements.txt
python titanic_survival_prediction.py --data data/titanic.csv --output outputs/
```

Artifacts written to `outputs/`:

- `metrics.txt` — full classification report for each model
- `confusion_matrix_<model>.png` — confusion matrices
- `feature_importance_random_forest.png` — top Random Forest feature importances
- `best_model.joblib` — pickled best pipeline (preprocessor + classifier)

## Project layout

```
.
├── data/
│   └── titanic.csv
├── titanic_survival_prediction.py
├── requirements.txt
├── .gitignore
└── README.md
```
