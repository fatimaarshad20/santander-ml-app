# Dataset

This project uses the **Santander Customer Transaction Prediction** dataset from Kaggle:
<https://www.kaggle.com/competitions/santander-customer-transaction-prediction/data>

| File | In git? | Rows × columns | Notes |
|---|---|---|---|
| `data/train.csv` | ❌ No (≈300 MB, over GitHub's 100 MB file limit) | 200,000 × 202 | `ID_code`, `target`, `var_0` … `var_199`. Positive rate 10.05 % |
| `data/sample/train_sample.csv` | ✅ Yes (≈3 MB) | 2,000 × 202 | Stratified random sample of `train.csv` (seed 42), same 10.05 % positive rate |

## Get the full dataset

1. Sign in to Kaggle and accept the competition rules.
2. Download `train.csv` from the link above. With the Kaggle CLI:
   ```bash
   kaggle competitions download -c santander-customer-transaction-prediction -f train.csv
   ```
3. Unzip it and place it at `data/train.csv`.
4. Check it matches the file used in the paper:
   ```powershell
   Get-FileHash data/train.csv -Algorithm SHA256
   ```
   Expected SHA-256: `704545baab73fe42e2b3bcc7eb0aac3d2dfd3ce7f0c9ea65ec45d08ebce6596e`

## Reproduce the results

Full dataset (results in `outputs/` and the paper):
```bash
python main.py
```

Quick smoke run on the committed sample. Metrics will differ from the paper because the sample is only 1 % of the data:
```powershell
$env:SANTANDER_DATA_PATH = "data/sample/train_sample.csv"
$env:SANTANDER_OUTPUT_DIR = "outputs/sample_run"
python main.py
```

The sample was created with `pandas`: 201 positive and 1,799 negative rows drawn with `random_state=42`, then shuffled.
