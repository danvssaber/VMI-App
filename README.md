# Delivery Prediction App

> **Automated next-day delivery forecasting system using Enhanced Newsvendor Model**

## Overview

The Delivery Prediction App is a local desktop application that processes sales, delivery, and store data to generate optimal next-day delivery recommendations. It uses an advanced machine learning model (Enhanced Newsvendor v2.0) to balance service levels against waste reduction.

## Features

- **Automated Data Processing:** Upload 3 Excel files, get predictions in seconds
- **Smart ML Model:** Ensemble of LightGBM + XGBoost with quantile regression
- **Local Execution:** Runs entirely on your computer - no internet required
- **User-Friendly Interface:** Web-based UI (Streamlit) accessible via browser
- **Flexible Configuration:** Support for custom models and historical data
- **Detailed Results:** Summary statistics, waste analysis, and downloadable CSV
- **Maximum Delivery Limits:** Flags SKU-Store combinations where predicted delivery exceeds configured maximums

## Quick Start

### 1. Installation

**Windows:**
```cmd
1. Extract the app folder to desired location
2. Double-click setup.bat
3. Wait for installation to complete
```

**Mac/Linux:**
```bash
1. Extract the app folder
2. Open Terminal, navigate to folder
3. Run: ./setup.sh
```

### 2. Launch Application

**Windows:**
- Double-click `run_app.bat`

**Mac/Linux:**
```bash
./run_app.sh
```

App opens in browser at `http://localhost:8501`

### 3. Use the App

1. **Upload Data** tab: Upload 3 Excel files (sales, delivery, store info)
2. **Settings** tab: Configure model and historical data (optional)
3. **Results** tab: Click "Process & Predict" button
4. **Download:** Save delivery plan CSV

## System Requirements

- **OS:** Windows 10+, macOS 10.14+, or Linux
- **Python:** 3.8 or higher
- **RAM:** 4GB minimum (8GB recommended)
- **Storage:** 500MB free space

## File Structure

```
delivery-prediction-app/
├── app.py                      # Main Streamlit application
├── requirements.txt            # Python dependencies
├── setup.bat                   # Windows setup script
├── setup.sh                    # Mac/Linux setup script
├── run_app.bat                 # Windows launcher
├── run_app.sh                  # Mac/Linux launcher
├── README.md                   # This file
│
├── src/                        # Source code modules
│   ├── data_processor.py       # Data processing functions
│   ├── model_predictor.py      # Prediction wrapper
│   └── enhanced_newsvendor_model.py  # ML model class
│
├── data/                       # Data directory
│   ├── models/
│   │   └── trained_enhanced_model.pkl  # Pre-trained model
│   └── daily_tracker_1115.csv  # Historical data (optional)
│
└── docs/                       # Documentation
    ├── USER_GUIDE.md           # Detailed user guide
    ├── INSTALLATION.md         # Installation instructions
    └── TROUBLESHOOTING.md      # Common issues & solutions
```

## Input Data Format

### Sales Data (销售明细.xlsx)

| Column | Description | Example |
|--------|-------------|---------|
| 分场编码 | Store ID | 1 |
| 分场名称 | Store name | 001 解放北路分场 |
| 销售时间 | Sales datetime | 2024-11-15 14:30:00 |
| 商品编码 | Product number | 18003156 |
| 商品名称 | Product name | 圣迪乐谷物鲜蛋 |
| 销售数量 | Quantity sold | 5 |
| 销售金额 | Sales amount | 99.5 |
| 规格 | Specification | 12枚 |

### Delivery/Return Data (送退货明细.xlsx)

Must include columns:
- 单据类型 (Document type): 直送单 or 退厂单
- 分店编码 (Store ID)
- 送货日期 (Delivery date)
- 红旗商品编码 (Product number)
- 收货数量 (Quantity received)

### Store Information (门店.xlsx)

**Required columns:**
- 分场编码 (Store ID)
- 门店名称 (Store name)
- 片区 (District)
- 门店等级 (Store type: A+, A, B, C, D)
- 负责司机 (Assigned driver)
- 负责理货员 (Merchandiser)
- 门店地址 (Address)

**Optional columns (for Maximum Delivery Limits feature):**
- 商品编码 (Product number) - SKU identifier
- 最大配送量 (Max delivery) - Maximum allowed delivery quantity for this SKU-Store combination

**Note:** To enable maximum delivery limit checking:
1. Add two additional columns to your store info file: product_num and max_delivery
2. Each row should represent a specific store-SKU combination with its maximum delivery limit
3. The app will automatically detect these columns and flag predictions that exceed the limits
4. If these columns are not present, the feature is disabled (backward compatible)

## Output Format

The app generates a CSV file with 4 columns:

| Column | Description | Example |
|--------|-------------|---------|
| date | Prediction date | 2024-11-16 |
| storeid | Store ID | 1 |
| product_num | Product number | 18003156 |
| recommended_delivery | Recommended quantity | 5 |

Additional columns (if available):
- store_type: Store classification (1-5)
- predicted_demand: 87th percentile demand forecast
- expected_waste: Expected waste quantity
- expected_waste_rate: Waste rate percentage
- max_delivery: Maximum allowed delivery quantity (if configured)
- exceeds_max_delivery: Boolean flag indicating if recommendation exceeds maximum (True/False)

## Model Information

**Enhanced Newsvendor Model v2.0**

- **Algorithm:** Ensemble of LightGBM (60%) + XGBoost (40%)
- **Objective:** Quantile regression at 87th percentile
- **Features:** 50+ features including lags, rolling stats, trends
- **Optimization:** Newsvendor problem with underage cost = 2.0, overage cost = 0.3
- **Waste Prediction:** Two-stage model for return probability and quantity

**Key Assumptions:**
- Lost sale penalty is ~7x higher than waste cost (2.0 vs 0.3)
- Model trained on historical data from 2024-10 to 2025-10
- Suitable for perishable goods with uncertain demand

## Documentation

- [User Guide](docs/USER_GUIDE.md) - Detailed usage instructions
- [Installation Guide](docs/INSTALLATION.md) - Setup and deployment
- [Troubleshooting](docs/TROUBLESHOOTING.md) - Common issues and solutions

## Troubleshooting

**App won't start:**
- Verify Python 3.8+ is installed: `python --version`
- Re-run setup script
- Check [Troubleshooting Guide](docs/TROUBLESHOOTING.md)

**Upload fails:**
- Ensure Excel file is closed
- Check file format (.xlsx or .xls)
- Verify column names match expected format

**Predictions are zero:**
- Check input data quality
- Verify store IDs match training data
- Review processing log for warnings

For detailed solutions, see [Troubleshooting Guide](docs/TROUBLESHOOTING.md).

## Support

For help or issues:

1. Check [User Guide](docs/USER_GUIDE.md) for usage instructions
2. Review [Troubleshooting Guide](docs/TROUBLESHOOTING.md) for common issues
3. Contact IT administrator with:
   - Description of the problem
   - Screenshots of any errors
   - The data files you were using (if possible)

## Version History

### v1.0.0 (2024-11-16)

**Initial Release:**
- Streamlit web interface
- Automated data processing pipeline
- Enhanced Newsvendor Model v2.0 integration
- Support for 3 data file types (sales, delivery, store)
- Automatic feature engineering (30 features)
- CSV export functionality
- Comprehensive documentation
- Windows and Mac/Linux support

**Included Components:**
- Data processor module
- Model predictor wrapper
- Enhanced newsvendor model (LightGBM + XGBoost ensemble)
- Setup and launcher scripts
- User guide and troubleshooting documentation

## Technical Details

### Dependencies

**Core:**
- Python 3.8+
- pandas >=1.5.0
- numpy >=1.23.0

**Machine Learning:**
- lightgbm >=3.3.0
- xgboost >=1.7.0
- scikit-learn >=1.2.0

**Interface:**
- streamlit >=1.28.0

**Data I/O:**
- openpyxl >=3.0.0 (Excel .xlsx)
- xlrd >=2.0.0 (Excel .xls)
- chardet >=5.0.0 (encoding detection)
- pyarrow >=10.0.0 (Parquet support, optional)

### Data Processing Pipeline

1. **Load & Standardize:** Read Excel files, standardize column names
2. **Clean & Filter:** Remove excluded stores/districts, deduplicate
3. **Merge:** Outer join sales, delivery, return data
4. **Feature Engineering:** Create 30+ features (temporal, lags, rolling stats)
5. **Validate:** Check data quality and completeness
6. **Predict:** Generate next-day delivery recommendations
7. **Export:** Save results as CSV

### Feature Engineering

The model uses 50+ features including:
- **Lag features:** Sales/delivery lags (1, 3, 7, 14, 21, 28 days)
- **Rolling statistics:** Mean, std, min, max (7, 14, 28-day windows)
- **Temporal features:** Day of week, week of year, month (cyclic encoding)
- **Store features:** Store type, merchandiser, driver indicators
- **Trend features:** Sales differences, coefficients of variation
- **Return features:** Return rates, return probability, expected waste

## License & Usage

This application is for internal use only. Do not distribute outside your organization without authorization.

**Model Training Data:**
- Proprietary business data
- Contains sensitive information
- Handle according to company data policies

**Support:**
- Internal IT department
- Application administrator

---

## For Developers

### Setup Development Environment

```bash
# Clone or extract source
cd delivery-prediction-app

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Run app
streamlit run app.py
```

### Project Structure

- `app.py`: Main Streamlit application (UI and orchestration)
- `src/data_processor.py`: ETL pipeline (Excel → daily tracker format)
- `src/model_predictor.py`: Prediction wrapper (load model, validate, predict)
- `src/enhanced_newsvendor_model.py`: ML model class (training and inference)

### Adding Features

To modify the app:

1. **Update data processing:** Edit `src/data_processor.py`
2. **Change prediction logic:** Edit `src/model_predictor.py`
3. **Modify UI:** Edit `app.py`
4. **Retrain model:** Use `enhanced_newsvendor_model.py` with new data

### Model Retraining

```python
from src.enhanced_newsvendor_model import EnhancedNewsvendorModel
import pandas as pd

# Load historical data
df = pd.read_csv('data/daily_tracker.csv', parse_dates=['date_only'])

# Train model
model = EnhancedNewsvendorModel(use_ensemble=True, optimize_hyperparams=False)
model.train(df, validation_split=0.2)

# Save
import pickle
with open('data/models/trained_enhanced_model_v2.pkl', 'wb') as f:
    pickle.dump(model, f)
```

### Testing

```bash
# Test data processor
python -c "from src.data_processor import process_raw_data; print('OK')"

# Test model predictor
python -c "from src.model_predictor import load_model; print('OK')"

# Test with sample data (create test_data.py)
python test_data.py
```

---

**Version:** 1.0.0
**Last Updated:** 2024-11-16
**Author:** Internal Development Team
**Contact:** [IT Support Email]
