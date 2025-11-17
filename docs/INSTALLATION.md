# Installation Guide - Delivery Prediction App

## For End Users

### Quick Start (Recommended)

1. **Extract the application**
   - Unzip `delivery-prediction-app.zip` to a permanent location
   - Recommended: `C:\Users\YourName\DeliveryApp` (Windows) or `~/DeliveryApp` (Mac/Linux)

2. **Run setup**
   - **Windows:** Double-click `setup.bat`
   - **Mac/Linux:** Open Terminal, run `./setup.sh`

3. **Launch app**
   - **Windows:** Double-click `run_app.bat`
   - **Mac/Linux:** Run `./run_app.sh`

4. **Access in browser**
   - App opens automatically at `http://localhost:8501`

### Detailed Installation Steps

#### Windows Installation

**Prerequisites:**
- Windows 10 or Windows 11
- Administrator access (for Python installation if needed)

**Step 1: Install Python (if not already installed)**

1. Download Python from [python.org](https://www.python.org/downloads/)
   - Choose version 3.8 or higher
   - **Important:** Check "Add Python to PATH" during installation

2. Verify installation:
   ```cmd
   python --version
   ```
   Should display: `Python 3.x.x`

**Step 2: Extract Application**

1. Right-click `delivery-prediction-app.zip`
2. Select "Extract All..."
3. Choose destination folder (e.g., `C:\DeliveryApp`)
4. Click "Extract"

**Step 3: Run Setup**

1. Navigate to extracted folder
2. Double-click `setup.bat`
3. Wait for package installation (5-10 minutes)
4. Look for "Setup Complete!" message

**Step 4: Launch Application**

1. Double-click `run_app.bat`
2. Wait for browser to open automatically
3. If browser doesn't open, go to: `http://localhost:8501`

#### macOS Installation

**Prerequisites:**
- macOS 10.14 (Mojave) or higher
- Administrator password (for Python installation if needed)

**Step 1: Install Python (if not already installed)**

1. Install Homebrew (if not installed):
   ```bash
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   ```

2. Install Python:
   ```bash
   brew install python3
   ```

3. Verify installation:
   ```bash
   python3 --version
   ```

**Step 2: Extract Application**

1. Double-click `delivery-prediction-app.zip`
2. Move extracted folder to desired location (e.g., `~/Applications/DeliveryApp`)

**Step 3: Run Setup**

1. Open Terminal
2. Navigate to app folder:
   ```bash
   cd ~/Applications/DeliveryApp
   ```

3. Make scripts executable:
   ```bash
   chmod +x setup.sh run_app.sh
   ```

4. Run setup:
   ```bash
   ./setup.sh
   ```

5. Wait for installation to complete

**Step 4: Launch Application**

```bash
./run_app.sh
```

Or double-click `run_app.sh` in Finder

#### Linux Installation

**Prerequisites:**
- Ubuntu 20.04+, Debian 10+, or equivalent
- Python 3.8+ (usually pre-installed)

**Step 1: Verify Python**

```bash
python3 --version
pip3 --version
```

If not installed:
```bash
sudo apt update
sudo apt install python3 python3-pip
```

**Step 2: Extract Application**

```bash
unzip delivery-prediction-app.zip
cd delivery-prediction-app
```

**Step 3: Run Setup**

```bash
chmod +x setup.sh run_app.sh
./setup.sh
```

**Step 4: Launch Application**

```bash
./run_app.sh
```

---

## For IT Administrators

### System Requirements

**Minimum:**
- CPU: Dual-core processor
- RAM: 4GB
- Storage: 500MB free space
- Network: Not required (fully offline operation)

**Recommended:**
- CPU: Quad-core processor or better
- RAM: 8GB or more
- Storage: 1GB free space (to accommodate growing historical data)

### Network Deployment

#### Option 1: Shared Network Folder

1. **Copy app to network share:**
   ```
   \\server\shared\DeliveryApp\
   ```

2. **Modify paths in scripts** (if needed):
   - Edit `app.py` to use network paths for data/models
   - Update default paths in configuration

3. **User access:**
   - Users copy folder to local machine for first use
   - Or run directly from network (slower)

#### Option 2: Pre-configured Installation

1. **Create installation package:**
   - Include pre-trained model in `data/models/`
   - Include historical data in `data/`
   - Pre-configure settings in `config.yaml` (if created)

2. **Distribute via:**
   - Network share
   - USB drive
   - Email (if size permits)
   - Internal software repository

### Package Creation (PyInstaller)

For users without Python installed, create standalone executable:

**Windows:**

```bash
pip install pyinstaller

pyinstaller --onefile --windowed ^
    --add-data "src;src" ^
    --add-data "data;data" ^
    --name "DeliveryPredictor" ^
    app.py
```

**Mac/Linux:**

```bash
pip3 install pyinstaller

pyinstaller --onefile --windowed \
    --add-data "src:src" \
    --add-data "data:data" \
    --name "DeliveryPredictor" \
    app.py
```

Executable will be in `dist/` folder.

**Note:** Executable size will be ~200-300MB due to bundled dependencies.

### Dependencies

All Python dependencies are listed in `requirements.txt`:

| Package | Version | Purpose |
|---------|---------|---------|
| streamlit | >=1.28.0 | Web interface framework |
| pandas | >=1.5.0 | Data processing |
| numpy | >=1.23.0 | Numerical operations |
| lightgbm | >=3.3.0 | ML model (ensemble component 1) |
| xgboost | >=1.7.0 | ML model (ensemble component 2) |
| scikit-learn | >=1.2.0 | ML utilities |
| openpyxl | >=3.0.0 | Excel file reading (.xlsx) |
| xlrd | >=2.0.0 | Excel file reading (.xls) |
| chardet | >=5.0.0 | File encoding detection |
| pyarrow | >=10.0.0 | Fast data serialization (optional) |

### Security Considerations

**Data Privacy:**
- All processing is local (no internet required)
- No data transmitted externally
- Temporary files cleaned up automatically

**File Permissions:**
- Set folder permissions to prevent unauthorized modification
- Protect `data/models/` from accidental deletion
- Restrict write access to `data/` folder if shared

**Model Security:**
- Trained model files (.pkl) contain business logic
- Protect from unauthorized distribution
- Version control model files

### Updating the Application

**Minor Updates (code only):**

1. Replace Python files:
   - `app.py`
   - `src/*.py`

2. Update `requirements.txt` if dependencies changed

3. Run: `pip install -r requirements.txt --upgrade`

4. Restart app

**Major Updates (with model retraining):**

1. Replace all application files
2. Copy new model to `data/models/`
3. Backup old model (rename with version/date)
4. Update documentation
5. Notify users of changes

### Model Retraining

To retrain the model with new data:

1. **Prepare training data:**
   - Use `data_processor.py` to generate updated `daily_tracker.csv`
   - Ensure at least 3 months of recent data

2. **Train new model:**
   ```python
   from src.enhanced_newsvendor_model import EnhancedNewsvendorModel

   # Load data
   df = pd.read_csv('daily_tracker.csv', parse_dates=['date_only'])

   # Initialize and train
   model = EnhancedNewsvendorModel(use_ensemble=True)
   model.train(df)

   # Save
   model.save('trained_enhanced_model_v2.pkl')
   ```

3. **Test predictions:**
   - Run on validation data
   - Compare with old model
   - Check for accuracy improvements

4. **Deploy:**
   - Replace model in `data/models/`
   - Update version documentation
   - Notify users

### Monitoring & Maintenance

**Regular Tasks:**

- **Daily:** Check for user-reported issues
- **Weekly:** Review prediction accuracy
- **Monthly:** Analyze model performance metrics
- **Quarterly:** Consider model retraining

**Log Files:**

Streamlit logs are stored in:
- Windows: `%USERPROFILE%\.streamlit\`
- Mac/Linux: `~/.streamlit/`

**Performance Monitoring:**

Track:
- Processing time for typical datasets
- Memory usage
- Prediction accuracy (MAE, RMSE)
- User adoption rate

### Troubleshooting (Admin)

**Installation Fails:**

1. Check Python version: `python --version` (must be 3.8+)
2. Check pip: `pip --version`
3. Try manual installation:
   ```bash
   pip install streamlit pandas numpy lightgbm xgboost openpyxl
   ```
4. Check for conflicting packages:
   ```bash
   pip list
   ```

**App Crashes on Startup:**

1. Check port 8501 is not in use:
   ```bash
   netstat -ano | find "8501"  # Windows
   lsof -i :8501               # Mac/Linux
   ```

2. Try different port:
   ```bash
   streamlit run app.py --server.port 8502
   ```

3. Check error logs in Terminal/Command Prompt

**Model Loading Error:**

1. Verify `trained_enhanced_model.pkl` exists in `data/models/`
2. Check file size (should be 5-50MB)
3. Test loading manually:
   ```python
   import pickle
   with open('data/models/trained_enhanced_model.pkl', 'rb') as f:
       model = pickle.load(f)
   print(model.model_version)
   ```

4. If corrupted, restore from backup or retrain

**Memory Issues:**

1. Close other applications
2. Reduce historical data size (archive old data)
3. Increase system RAM
4. Use 64-bit Python (not 32-bit)

### Support Resources

**Documentation:**
- `docs/USER_GUIDE.md` - For end users
- `docs/TROUBLESHOOTING.md` - Common issues
- Code comments in `src/*.py` - Technical details

**Community:**
- Internal IT helpdesk
- Email: [your-support-email]
- Knowledge base: [your-kb-url]

### Backup & Recovery

**What to Backup:**

1. **Critical:**
   - `data/models/trained_enhanced_model.pkl` (trained model)
   - `data/daily_tracker_*.csv` (historical data)

2. **Important:**
   - Configuration files (if customized)
   - User documentation (if modified)

3. **Optional:**
   - Raw Excel files (for re-processing if needed)

**Backup Schedule:**

- **Before model updates:** Always backup current model
- **Weekly:** Backup historical data
- **After retraining:** Backup new model with version tag

**Recovery Procedure:**

1. Reinstall application from distribution
2. Restore model file to `data/models/`
3. Restore historical data to `data/`
4. Test with sample data
5. Notify users when ready

### Contact Information

For installation support or technical questions:

- **IT Support:** [contact info]
- **Application Developer:** [contact info]
- **Documentation:** This guide and `docs/` folder
