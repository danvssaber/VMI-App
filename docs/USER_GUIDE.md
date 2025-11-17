# Delivery Prediction App - User Guide

## Overview

The Delivery Prediction App is a local desktop application that helps you generate next-day delivery recommendations based on historical sales, delivery, and store data.

## System Requirements

- **Operating System:** Windows 10/11, macOS 10.14+, or Linux
- **Python:** Version 3.8 or higher
- **RAM:** At least 4GB (8GB recommended)
- **Storage:** 500MB free space

## Installation

### First-Time Setup

1. **Extract the application folder** to your desired location (e.g., Desktop, Documents)

2. **Run the setup script:**

   **Windows:**
   - Double-click `setup.bat`
   - Wait for all packages to install (may take 5-10 minutes)

   **Mac/Linux:**
   - Open Terminal
   - Navigate to the app folder: `cd /path/to/delivery-prediction-app`
   - Run: `./setup.sh`
   - Wait for installation to complete

3. **Verify installation:**
   - You should see "Setup Complete!" message
   - No error messages should appear

## Using the Application

### Starting the App

**Windows:**
- Double-click `run_app.bat`

**Mac/Linux:**
- Open Terminal
- Navigate to app folder
- Run: `./run_app.sh`

The app will automatically open in your default web browser at `http://localhost:8501`

### Step-by-Step Workflow

#### Step 1: Upload Data Files

1. Click on the **"Upload Data"** tab
2. Upload the three required Excel files:

   - **Sales Data** (销售明细.xlsx)
     - Contains: Store ID, Product ID, Date, Sales Quantity, Sales Amount
     - Example: `6-7月POS销量明细.xlsx`, `红旗8-9月动销明细.xlsx`

   - **Delivery/Return Data** (送退货明细.xlsx)
     - Contains: Store ID, Product ID, Date, Delivery Quantity, Return Quantity
     - Document types: 直送单 (delivery), 退厂单 (return)
     - Example: `红旗8-9送退货明细.xlsx`

   - **Store Information** (门店.xlsx)
     - Contains: Store ID, Store Name, District, Store Type, Driver, Address
     - Example: `红旗门店_1027.xlsx`

3. Wait for green checkmarks to appear confirming all files are uploaded

#### Step 2: Configure Settings

1. Click on the **"Settings"** tab

2. **Model Selection:**
   - **Use default model:** Uses the pre-trained model included with the app
   - **Upload custom model:** Upload a different trained model (advanced users)

3. **Historical Data (Optional):**
   - Check "Append to historical data" if you want to combine new data with existing historical records
   - Choose default dataset or upload custom historical CSV

#### Step 3: Generate Predictions

1. Click on the **"Results"** tab
2. Click the **"Process Data & Generate Predictions"** button
3. Wait for processing to complete (may take 30-60 seconds depending on data size)

   During processing, you'll see:
   - Progress bar
   - Status messages (Processing data, Loading model, etc.)

4. Once complete, you'll see "Processing complete!" message

#### Step 4: Review Results

The results page shows:

**Summary Metrics:**
- Prediction Date
- Total Delivery (units)
- Expected Waste (units and percentage)
- Total SKUs

**Delivery by Store Type:**
- Breakdown of delivery quantities by store classification (A+, A, B, C, D)

**Preview Table:**
- First 50 rows of delivery plan
- Columns: Date, Store ID, Product Number, Recommended Delivery

**Additional Analysis:**
- Top 10 SKUs by delivery quantity
- SKUs with zero delivery
- High waste risk warnings (>10% waste rate)

#### Step 5: Download Results

1. Scroll to the "Download Results" section
2. Click **"Download Delivery Plan (CSV)"**
3. Save the CSV file to your desired location
4. File name format: `delivery_plan_YYYY_MM_DD.csv`

### Using the Downloaded File

The downloaded CSV contains 4 columns as requested:

| Column | Description | Example |
|--------|-------------|---------|
| date | Prediction date (next day) | 2024-11-16 |
| storeid | Store ID number | 1 |
| product_num | Product number/SKU | 18003156 |
| recommended_delivery | Recommended delivery quantity | 5 |

You can:
- Open in Excel for review
- Import into logistics management system
- Share with drivers and warehouse staff

## Tips for Best Results

### Data Quality

1. **Consistent Format:**
   - Always use the same Excel file structure
   - Column names should match the standard format

2. **Complete Data:**
   - Include all stores and products
   - Ensure dates are continuous (no large gaps)

3. **Accurate Information:**
   - Double-check store IDs match across files
   - Verify quantities are correct

### Regular Updates

1. **Daily Processing:**
   - Run the app daily to get next-day predictions
   - Upload the most recent sales and delivery data

2. **Weekly Model Review:**
   - Monitor prediction accuracy
   - Compare actual deliveries vs. predictions
   - Contact administrator if accuracy degrades

### Understanding Results

1. **Recommended Delivery:**
   - Based on 87th percentile demand forecast
   - Balances service level (stock availability) vs. waste
   - Accounts for historical return rates

2. **Expected Waste:**
   - Products that may be returned or expire
   - Based on historical return patterns
   - Higher for stores/products with unstable demand

3. **Zero Delivery:**
   - Indicates very low expected demand
   - Review these SKUs - may need manual adjustment
   - Could indicate seasonal products

## Troubleshooting

### App Won't Start

**Problem:** Double-clicking `run_app.bat` shows error message

**Solution:**
1. Verify Python is installed: Open Command Prompt, type `python --version`
2. Re-run `setup.bat` to reinstall packages
3. Check that you're in the correct folder
4. Contact IT support if problem persists

### File Upload Fails

**Problem:** Error message when uploading Excel file

**Solution:**
1. Check file format (must be .xlsx or .xls)
2. Ensure file is not open in Excel
3. Verify file is not corrupted (try opening in Excel first)
4. Check file size (very large files may need splitting)

### Processing Error

**Problem:** "Data validation failed" or processing error

**Solution:**
1. Check error message for specific column names
2. Verify Excel files have correct column structure
3. Ensure dates are in correct format (YYYY-MM-DD or YYYYMMDDHHMMSS)
4. Check for missing data (empty cells in critical columns)
5. Review processing log in expander for details

### Unexpected Results

**Problem:** Predictions seem too high or too low

**Solution:**
1. Review uploaded data for errors
2. Check if historical data is being used correctly
3. Verify the prediction date is correct
4. Compare with manual calculations for a few SKUs
5. Contact administrator to review model

### Model Loading Error

**Problem:** "Model file not found" error

**Solution:**
1. Verify `trained_enhanced_model.pkl` is in `data/models/` folder
2. If using custom model, check file was uploaded successfully
3. Ensure model file is not corrupted
4. Re-download app distribution if default model is missing

## Data Privacy & Security

### Local Processing
- All data processing happens on your local computer
- No data is sent to external servers or cloud services
- Files are temporarily stored in memory during processing

### Data Storage
- Uploaded files are processed in temporary directory
- Temporary files are automatically deleted after processing
- Downloaded CSV files are saved to your chosen location

### Best Practices
- Keep the app folder in a secure location
- Do not share your trained model files publicly
- Regularly backup your historical data CSV
- Clear browser cache periodically

## Getting Help

### In-App Help
- Hover over (?) icons for field-specific help
- Check "Quick Guide" in sidebar
- Review processing logs for error details

### Common Questions

**Q: How often should I retrain the model?**
A: Typically weekly or monthly, depending on business changes. Contact your administrator for model retraining.

**Q: Can I process multiple days at once?**
A: Yes, if your Excel files contain multiple days of data, they will all be processed together.

**Q: What if a new store or product appears?**
A: The model will generate predictions based on similar stores/products. For best results, add historical data for new entities.

**Q: Can I customize the waste cost parameters?**
A: No, these are configured during model training. Contact administrator if business requirements change.

### Contact Support

For technical issues or questions:
1. Note the error message (take screenshot if helpful)
2. Check this guide and troubleshooting section
3. Contact your IT administrator with:
   - Description of the problem
   - Error messages
   - Steps you took before the error
   - Screenshot (if applicable)

## Appendix

### File Size Guidelines

- Sales data: Typically 500KB - 5MB
- Delivery data: Typically 200KB - 2MB
- Store info: Typically 50KB - 200KB
- Historical tracker: 10MB - 200MB (grows over time)

### Expected Processing Times

- Small dataset (1 month, 1000 stores): 10-20 seconds
- Medium dataset (3 months, 2000 stores): 30-60 seconds
- Large dataset (1 year, 2000 stores): 1-2 minutes

### Version History

- **v1.0.0** (2024-11-16): Initial release
  - Core data processing pipeline
  - Enhanced Newsvendor Model v2.0
  - Streamlit web interface
  - Support for 3 data file types
  - Automatic feature engineering
  - CSV export functionality
