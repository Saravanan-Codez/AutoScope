# Dataset Provenance & Reproducibility

This directory intentionally does **not** store a raw copy of the CSV dataset in Git. Instead, the Python pipeline downloads the dataset automatically on demand and caches it in your operating system's temporary directory (`%TEMP%/autoscope_eda_cache/car_details_v3.csv`).

## Source Attribution

- **Dataset Name:** Vehicle Dataset from CarDekho (`Car details v3.csv`)
- **Original Compiler:** Nehal Birla (hosted on Kaggle: [Vehicle dataset from CarDekho](https://www.kaggle.com/datasets/nehalbirla/vehicle-dataset-from-cardekho))
- **License:** Database: Open Database License (ODbL)
- **Public Direct CSV Mirror:** `https://raw.githubusercontent.com/Rishabh-Gup12/Car-price-Prediction/main/Car%20details%20v3.csv`
- **Price Currency:** Indian Rupees (`INR` / `₹`), stored as raw integers (`1 Lakh = ₹1,00,000`; `1 Crore = ₹1,00,00,000`), confirmed via Kaggle dataset documentation.

## Schema Summary (13 Original Attributes)

| Column | Raw Type | Description |
| :--- | :--- | :--- |
| `name` | string | Brand, model, and variant label |
| `year` | integer | Manufacturing / purchase year (`1983–2020`) |
| `selling_price` | integer | Listed asking price in raw INR (`₹`) |
| `km_driven` | integer | Cumulative odometer reading in kilometres |
| `fuel` | string | `Diesel`, `Petrol`, `CNG`, or `LPG` |
| `seller_type` | string | `Individual`, `Dealer`, or `Trustmark Dealer` |
| `transmission` | string | `Manual` or `Automatic` |
| `owner` | string | Ownership tier (`First Owner` through `Fourth & Above Owner`, `Test Drive Car`) |
| `mileage` | string | Fuel efficiency with unit suffix (`kmpl` for Petrol/Diesel; `km/kg` for CNG/LPG) |
| `engine` | string | Engine displacement with `CC` suffix |
| `max_power` | string | Peak power output with `bhp` suffix |
| `torque` | string | Compound peak torque and RPM string (`Nm` / `kgm`) |
| `seats` | float | Passenger seating capacity |

## Regenerating Data & Dashboard JSON

Run from the repository root:

```bash
python analysis/Saravanan_Cars_EDA_Project.py --run-all --export-json
```

If offline, supply a local CSV fallback:

```bash
python analysis/Saravanan_Cars_EDA_Project.py --run-all --export-json --csv path/to/Car_details_v3.csv
```
