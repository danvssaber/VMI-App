# Troubleshooting Guide

## Common Issues and Solutions

### Installation Problems

#### Issue: "Python is not recognized as an internal or external command"

**Symptoms:**
- Setup script shows error about Python not found
- Running `python --version` in command prompt fails

**Solutions:**

1. **Verify Python is installed:**
   - Download from [python.org](https://www.python.org/downloads/)
   - Make sure to check "Add Python to PATH" during installation

2. **Add Python to PATH manually (Windows):**
   - Search for "Environment Variables" in Start menu
   - Click "Environment Variables" button
   - Under "System Variables", find "Path"
   - Click "Edit" → "New"
   - Add: `C:\Users\YourName\AppData\Local\Programs\Python\Python3X\`
   - Also add: `C:\Users\YourName\AppData\Local\Programs\Python\Python3X\Scripts\`
   - Click OK and restart Command Prompt

3. **Use full path:**
   ```cmd
   C:\Users\YourName\AppData\Local\Programs\Python\Python3X\python.exe --version
   ```

#### Issue: pip install fails with "Permission denied"

**Symptoms:**
- Setup script shows permission errors
- Package installation fails

**Solutions:**

1. **Run as administrator (Windows):**
   - Right-click `setup.bat`
   - Select "Run as administrator"

2. **Use --user flag:**
   ```bash
   pip install --user -r requirements.txt
   ```

3. **Check folder permissions:**
   - Ensure you have write access to the app folder
   - Move app to a folder where you have full permissions (e.g., Documents)

#### Issue: Setup completes but packages are missing

**Symptoms:**
- Setup finishes successfully
- App fails to start with "ModuleNotFoundError"

**Solutions:**

1. **Verify package installation:**
   ```bash
   pip list
   ```
   Look for: streamlit, pandas, lightgbm, xgboost

2. **Reinstall specific package:**
   ```bash
   pip install streamlit
   pip install lightgbm
   ```

3. **Clear pip cache and reinstall:**
   ```bash
   pip cache purge
   pip install -r requirements.txt --force-reinstall
   ```

---

### Application Startup Problems

#### Issue: App won't start / Browser doesn't open

**Symptoms:**
- Double-clicking run script does nothing
- Command window flashes and closes
- Browser doesn't open

**Solutions:**

1. **Run from command line to see errors:**
   ```cmd
   cd C:\path\to\delivery-prediction-app
   streamlit run app.py
   ```

2. **Check port availability:**
   ```bash
   # Windows
   netstat -ano | findstr :8501

   # Mac/Linux
   lsof -i :8501
   ```

3. **Use different port:**
   ```bash
   streamlit run app.py --server.port 8502
   ```

4. **Manually open browser:**
   - Start app from command line
   - Open browser
   - Go to: `http://localhost:8501`

5. **Check firewall:**
   - Ensure firewall allows local connections on port 8501
   - Add exception for Python if needed

#### Issue: "Address already in use" error

**Symptoms:**
- Error message: `OSError: [Errno 98] Address already in use`
- Port 8501 is occupied

**Solutions:**

1. **Kill existing process:**
   ```bash
   # Windows
   netstat -ano | findstr :8501
   taskkill /PID [process_id] /F

   # Mac/Linux
   lsof -t -i :8501 | xargs kill
   ```

2. **Use different port:**
   ```bash
   streamlit run app.py --server.port 8502
   ```

3. **Restart computer:**
   - Last resort if process can't be killed

#### Issue: Page shows "Please wait..." forever

**Symptoms:**
- Browser opens but shows loading spinner indefinitely
- App never loads

**Solutions:**

1. **Check command line for errors:**
   - Look at Terminal/Command Prompt window
   - Copy any error messages

2. **Clear browser cache:**
   - Ctrl+Shift+Delete (Windows/Linux)
   - Cmd+Shift+Delete (Mac)
   - Clear cached images and files

3. **Try different browser:**
   - Chrome, Firefox, Edge, Safari

4. **Check for syntax errors:**
   - Ensure `app.py` wasn't accidentally modified

---

### File Upload Problems

#### Issue: "File upload failed" or "Invalid file format"

**Symptoms:**
- Uploaded Excel file shows error
- Processing fails immediately after upload

**Solutions:**

1. **Verify file format:**
   - Must be `.xlsx` or `.xls`
   - Open in Excel to verify it's not corrupted
   - Save As → Excel Workbook (.xlsx)

2. **Close file in Excel:**
   - Excel locks files when open
   - Close all Excel windows
   - Try upload again

3. **Check file size:**
   - Very large files (>50MB) may timeout
   - Split data into smaller date ranges
   - Remove unnecessary columns

4. **Verify encoding:**
   - Excel files should use UTF-8 or GB2312 for Chinese characters
   - Re-save file with proper encoding

5. **Check for special characters:**
   - Remove emoji or special symbols in column names
   - Stick to standard characters

#### Issue: "Column not found" error

**Symptoms:**
- Error message lists missing columns
- Processing fails during data validation

**Solutions:**

1. **Verify column names match expected format:**

   **Sales file should have:**
   - 分场编码, 分场名称, 销售时间, 商品编码, 商品名称, 销售数量, 销售金额, 规格

   **Delivery file should have:**
   - 单据类型, 分店编码, 送货日期, 红旗商品编码, 收货数量

   **Store info should have:**
   - 分场编码, 门店号, 片区, 门店等级, 负责司机, 负责理货员, 9月门店销量, 门店地址

2. **Check for extra spaces:**
   - Column names should not have leading/trailing spaces
   - Example: `"分场编码 "` vs `"分场编码"`

3. **Use template files:**
   - Use previous successful uploads as templates
   - Copy data into template structure

4. **Check Excel version:**
   - Save as .xlsx (not .xls)
   - Use Excel 2010 or later format

---

### Data Processing Problems

#### Issue: "Data validation failed"

**Symptoms:**
- Error after clicking "Process & Predict"
- Message about insufficient data or invalid columns

**Solutions:**

1. **Check date range:**
   - Need at least 28 days of historical data
   - Ensure dates are continuous (no large gaps)

2. **Verify data types:**
   - Sales quantities should be numbers (not text)
   - Dates should be in proper format
   - Store IDs should be consistent

3. **Check for missing stores:**
   - Ensure same stores appear in all three files
   - Remove stores that only appear in one file

4. **Review error message details:**
   - Expand "Error details" section
   - Look for specific column names or data issues

#### Issue: Processing takes very long (>5 minutes)

**Symptoms:**
- Progress bar stuck at certain percentage
- App appears frozen

**Solutions:**

1. **Wait patiently:**
   - Large datasets (>1 year) can take 2-3 minutes
   - Don't close browser during processing

2. **Check system resources:**
   - Open Task Manager (Windows) or Activity Monitor (Mac)
   - Look for high CPU or memory usage
   - Close other applications

3. **Reduce data size:**
   - Process one month at a time
   - Remove very old historical data

4. **Restart app:**
   - Close and reopen `run_app.bat`
   - Try upload again

#### Issue: "Model file not found"

**Symptoms:**
- Error during prediction generation
- Message about missing model file

**Solutions:**

1. **Check model file exists:**
   - Navigate to `data/models/` folder
   - Verify `trained_enhanced_model.pkl` is present
   - File size should be 5-50MB

2. **Re-download application:**
   - Your distribution may be incomplete
   - Download fresh copy from source

3. **Upload custom model:**
   - Go to Settings tab
   - Select "Upload custom model"
   - Upload your trained model file

---

### Results & Output Problems

#### Issue: All predictions are zero

**Symptoms:**
- Recommended delivery is 0 for all SKUs
- Summary shows 0 total delivery

**Solutions:**

1. **Check input data quality:**
   - Verify sales data has non-zero quantities
   - Ensure delivery data is included
   - Check date range is recent

2. **Review model compatibility:**
   - Model may be trained on different data structure
   - Contact administrator for model retraining

3. **Check for data mismatch:**
   - Store IDs in data should match training data
   - Product IDs should match trained SKUs

#### Issue: Predictions seem unreasonable (too high or too low)

**Symptoms:**
- Delivery recommendations don't match experience
- Values are 10x or 0.1x expected

**Solutions:**

1. **Verify data units:**
   - Check if sales are in units (not cases/pallets)
   - Ensure delivery quantities match sales units

2. **Review recent data:**
   - Model uses recent 28 days for features
   - Unusual recent sales will affect predictions

3. **Check for outliers in data:**
   - Remove anomalous days (holidays, stockouts)
   - Verify no data entry errors

4. **Compare with historical average:**
   - Calculate manual average for a few SKUs
   - See if predictions are in reasonable range

5. **Contact administrator:**
   - Model may need retraining
   - Business conditions may have changed

#### Issue: Download button not working

**Symptoms:**
- Clicking download does nothing
- CSV file not saved

**Solutions:**

1. **Check browser settings:**
   - Ensure downloads are allowed
   - Check if download was blocked (look for icon in address bar)
   - Enable pop-ups for localhost

2. **Try different browser:**
   - Chrome, Firefox, Edge

3. **Check disk space:**
   - Ensure you have space for CSV file
   - Typical size: 1-10MB

4. **Manual download:**
   - Copy table data
   - Paste into Excel
   - Save as CSV

---

### Performance Issues

#### Issue: App is very slow / unresponsive

**Symptoms:**
- Interface lags
- Takes long time to switch tabs
- Processing times out

**Solutions:**

1. **Close other applications:**
   - Free up RAM
   - Close unnecessary browser tabs

2. **Restart app:**
   - Close browser
   - Stop app (Ctrl+C in terminal)
   - Restart

3. **Clear browser cache:**
   - May have accumulated too much data

4. **Upgrade system:**
   - Add more RAM (8GB recommended)
   - Use SSD instead of HDD

5. **Reduce data size:**
   - Archive very old historical data
   - Process smaller date ranges

#### Issue: High memory usage / App crashes

**Symptoms:**
- System slows down significantly
- App crashes with memory error
- Computer freezes

**Solutions:**

1. **Close memory-intensive applications:**
   - Close other programs before running app
   - Especially Excel, browsers with many tabs

2. **Process data in batches:**
   - Upload one month at a time
   - Build historical data incrementally

3. **Increase virtual memory (Windows):**
   - System Properties → Advanced → Performance Settings
   - Advanced → Virtual Memory → Change
   - Increase page file size

4. **Use 64-bit Python:**
   - Verify with: `python --version` (should show x64)
   - Reinstall 64-bit version if needed

---

### Data Quality Issues

#### Issue: Warning about overlapping dates

**Symptoms:**
- Message: "Found N overlapping dates"
- Unclear which data will be used

**Explanation:**
- App detects that new data contains dates already in historical data
- Old data for those dates will be replaced with new data
- This is normal if you're re-uploading corrected data

**No action needed** unless you want to keep old data.

#### Issue: Missing store names or product names

**Symptoms:**
- Table shows NaN or empty cells
- Some stores have no name

**Solutions:**

1. **Normal for delivery-only records:**
   - If a store received delivery but had no sales that day
   - Store name will be missing (filled from store info file)

2. **Verify store info file:**
   - Ensure all stores are listed
   - Check store IDs match exactly

3. **Accept and continue:**
   - Predictions will still work
   - Store ID is the key field (name is for reference only)

---

### Still Having Problems?

If none of these solutions work:

1. **Gather information:**
   - What were you trying to do?
   - What happened instead?
   - Any error messages? (take screenshot)
   - What data files were you using?

2. **Check logs:**
   - Look at Terminal/Command Prompt output
   - Expand "View processing log" in app
   - Copy any error messages

3. **Try minimal test:**
   - Use smallest possible data files
   - Try with just 1 week of data
   - If this works, issue is with data size or quality

4. **Reinstall:**
   - Delete app folder
   - Extract fresh copy
   - Run setup again
   - Test with known-good data files

5. **Contact support:**
   - Email IT administrator with:
     - Description of problem
     - Screenshots of errors
     - Steps to reproduce
     - Your system info (Windows/Mac, Python version)

---

## Error Reference

### Common Error Messages

| Error Message | Meaning | Solution |
|---------------|---------|----------|
| `ModuleNotFoundError: No module named 'streamlit'` | Streamlit not installed | Run `setup.bat` or `pip install streamlit` |
| `FileNotFoundError: Model file not found` | Model missing | Check `data/models/` folder |
| `KeyError: 'storeid'` | Missing required column | Verify Excel file structure |
| `ValueError: Date parsing failed` | Invalid date format | Check date column format |
| `MemoryError` | Out of RAM | Close other apps, reduce data size |
| `OSError: Address already in use` | Port 8501 occupied | Kill process or use different port |
| `PermissionError` | No write access | Run as admin or change folder permissions |

---

## Prevention Tips

1. **Always use template files:**
   - Keep a set of working files as templates
   - Copy data into templates rather than creating from scratch

2. **Validate data before upload:**
   - Open in Excel and spot-check values
   - Look for obvious errors (dates, quantities)

3. **Regular backups:**
   - Keep backup of historical data
   - Save working model file

4. **Monitor system resources:**
   - Don't run on computer with <4GB RAM
   - Ensure adequate disk space

5. **Keep app updated:**
   - Use latest version distributed by IT
   - Don't modify app files

6. **Document your workflow:**
   - Write down what works for you
   - Note any special steps needed for your data
