#!/usr/bin/env python3
"""
Delivery Prediction App - Streamlit Interface

This app processes raw sales, delivery, and store data to generate
next-day delivery recommendations using a trained ML model.
"""

import streamlit as st
import pandas as pd
import sys
import os
from datetime import datetime, timedelta
import traceback
import tempfile

# Add delivery_modules directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'delivery_modules'))

from delivery_modules import data_processor
from delivery_modules import model_predictor

# Page config
st.set_page_config(
    page_title="Delivery Prediction System",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .section-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2c3e50;
        margin-top: 2rem;
        margin-bottom: 1rem;
        border-bottom: 2px solid #3498db;
        padding-bottom: 0.5rem;
    }
    .success-box {
        padding: 1rem;
        background-color: #d4edda;
        border-left: 5px solid #28a745;
        border-radius: 5px;
        margin: 1rem 0;
    }
    .error-box {
        padding: 1rem;
        background-color: #f8d7da;
        border-left: 5px solid #dc3545;
        border-radius: 5px;
        margin: 1rem 0;
    }
    .info-box {
        padding: 1rem;
        background-color: #d1ecf1;
        border-left: 5px solid #17a2b8;
        border-radius: 5px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'processed_data' not in st.session_state:
    st.session_state.processed_data = None
if 'predictions' not in st.session_state:
    st.session_state.predictions = None
if 'model_loaded' not in st.session_state:
    st.session_state.model_loaded = False
if 'model' not in st.session_state:
    st.session_state.model = None

# Header
st.markdown('<div class="main-header">🚚 Delivery Prediction System</div>', unsafe_allow_html=True)
st.markdown("---")

# Sidebar
with st.sidebar:
    st.image("https://via.placeholder.com/300x100/3498db/ffffff?text=VMI+System", use_container_width=True)
    st.markdown("### About")
    st.info("""
    This application automates the delivery prediction workflow:
    1. Upload raw data files (sales, delivery, store info)
    2. Process and integrate data
    3. Generate next-day delivery recommendations

    **Version:** 1.0.0
    **Model:** Enhanced Newsvendor v2.0
    """)

    st.markdown("### Quick Guide")
    with st.expander("How to use this app"):
        st.markdown("""
        **Step 1:** Upload your 3 data files
        - Sales data (销售明细.xlsx)
        - Delivery/Return data (送退货明细.xlsx)
        - Store information (门店.xlsx)

        **Step 2:** Configure settings
        - Upload trained model (or use default)
        - Optionally upload historical data

        **Step 3:** Process & Predict
        - Click "Process Data & Generate Predictions"
        - Wait for processing to complete

        **Step 4:** Download Results
        - Review the delivery plan
        - Download CSV file
        """)

# Main content
tab1, tab2, tab3 = st.tabs(["📤 Upload Data", "⚙️ Settings", "📊 Results"])

# Tab 1: Upload Data
with tab1:
    st.markdown('<div class="section-header">📁 Upload Raw Data Files</div>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("##### 1️⃣ Sales Data")
        sales_file = st.file_uploader(
            "Upload sales Excel file",
            type=['xlsx', 'xls'],
            help="销售明细.xlsx - Contains daily sales data by store and product",
            key="sales_upload"
        )
        if sales_file:
            st.success(f"✓ {sales_file.name}")

    with col2:
        st.markdown("##### 2️⃣ Delivery/Return Data")
        delivery_file = st.file_uploader(
            "Upload delivery/return Excel file",
            type=['xlsx', 'xls'],
            help="送退货明细.xlsx - Contains delivery and return transactions",
            key="delivery_upload"
        )
        if delivery_file:
            st.success(f"✓ {delivery_file.name}")

    with col3:
        st.markdown("##### 3️⃣ Store Information")
        store_file = st.file_uploader(
            "Upload store info Excel file",
            type=['xlsx', 'xls'],
            help="门店.xlsx - Contains store details and classifications",
            key="store_upload"
        )
        if store_file:
            st.success(f"✓ {store_file.name}")

    # Check if all files uploaded
    all_files_uploaded = sales_file and delivery_file and store_file

    if all_files_uploaded:
        st.markdown('<div class="success-box">✅ All required files uploaded!</div>', unsafe_allow_html=True)
    else:
        missing = []
        if not sales_file: missing.append("Sales data")
        if not delivery_file: missing.append("Delivery/Return data")
        if not store_file: missing.append("Store information")
        st.markdown(f'<div class="info-box">ℹ️ Still need: {", ".join(missing)}</div>', unsafe_allow_html=True)

# Tab 2: Settings
with tab2:
    st.markdown('<div class="section-header">⚙️ Configuration</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("##### 🤖 Model Selection")

        # Default model path
        default_model_path = os.path.join(os.path.dirname(__file__), "data", "models", "trained_enhanced_model.pkl")

        model_source = st.radio(
            "Choose model source:",
            ["Use default model", "Upload custom model"],
            help="Default model is pre-trained on historical data"
        )

        if model_source == "Upload custom model":
            model_file = st.file_uploader(
                "Upload trained model (.pkl file)",
                type=['pkl'],
                help="Upload your custom trained Enhanced Newsvendor model",
                key="model_upload"
            )
            if model_file:
                st.success(f"✓ Custom model: {model_file.name}")
        else:
            model_file = None
            if os.path.exists(default_model_path):
                st.info(f"✓ Using default model at:\n`{default_model_path}`")
            else:
                st.warning("⚠️ Default model not found. Please upload a model or place trained_enhanced_model.pkl in data/models/")

    with col2:
        st.markdown("##### 📚 Historical Data")

        default_historical_path = os.path.join(os.path.dirname(__file__), "data", "daily_tracker_1115.csv")

        use_historical = st.checkbox(
            "Append to historical data",
            value=False,
            help="Combine new data with existing historical dataset"
        )

        if use_historical:
            historical_source = st.radio(
                "Choose historical data source:",
                ["Use default dataset", "Upload custom dataset"],
                help="Default dataset contains data up to 2024-11-15"
            )

            if historical_source == "Upload custom dataset":
                historical_file = st.file_uploader(
                    "Upload historical CSV file",
                    type=['csv'],
                    help="Upload your historical daily_tracker CSV file",
                    key="historical_upload"
                )
                if historical_file:
                    st.success(f"✓ Custom historical data: {historical_file.name}")
            else:
                historical_file = None
                if os.path.exists(default_historical_path):
                    st.info(f"✓ Using default historical data at:\n`{default_historical_path}`")
                else:
                    st.warning("⚠️ Default historical data not found")
        else:
            historical_file = None
            st.info("ℹ️ Processing only uploaded data (no historical append)")

# Tab 3: Results
with tab3:
    st.markdown('<div class="section-header">🎯 Process & Predict</div>', unsafe_allow_html=True)

    # Process button
    if st.button("🚀 Process Data & Generate Predictions", type="primary", use_container_width=True):

        if not all_files_uploaded:
            st.error("❌ Please upload all required data files in the 'Upload Data' tab")
        else:
            try:
                # Create temp directory for file processing
                with tempfile.TemporaryDirectory() as temp_dir:

                    # Save uploaded files to temp directory
                    sales_path = os.path.join(temp_dir, "sales.xlsx")
                    delivery_path = os.path.join(temp_dir, "delivery.xlsx")
                    store_path = os.path.join(temp_dir, "store.xlsx")

                    with open(sales_path, 'wb') as f:
                        f.write(sales_file.getbuffer())
                    with open(delivery_path, 'wb') as f:
                        f.write(delivery_file.getbuffer())
                    with open(store_path, 'wb') as f:
                        f.write(store_file.getbuffer())

                    # Handle historical data
                    historical_path = None
                    if use_historical:
                        if historical_file:
                            historical_path = os.path.join(temp_dir, "historical.csv")
                            with open(historical_path, 'wb') as f:
                                f.write(historical_file.getbuffer())
                        elif os.path.exists(default_historical_path):
                            historical_path = default_historical_path

                    # Process data
                    with st.spinner("⏳ Processing data... This may take a few moments"):
                        progress_bar = st.progress(0)
                        status_text = st.empty()

                        status_text.text("📊 Processing raw data files...")
                        progress_bar.progress(20)

                        # Redirect print statements to capture them
                        import io
                        from contextlib import redirect_stdout

                        output_buffer = io.StringIO()
                        with redirect_stdout(output_buffer):
                            daily_tracker = data_processor.process_raw_data(
                                sales_path,
                                delivery_path,
                                store_path,
                                historical_path
                            )

                        st.session_state.processed_data = daily_tracker
                        progress_bar.progress(50)

                        # Load model
                        status_text.text("🤖 Loading prediction model...")

                        if model_file:
                            model_path = os.path.join(temp_dir, "model.pkl")
                            with open(model_path, 'wb') as f:
                                f.write(model_file.getbuffer())
                        elif os.path.exists(default_model_path):
                            model_path = default_model_path
                        else:
                            raise FileNotFoundError("No model available. Please upload a model or place default model in data/models/")

                        model = model_predictor.load_model(model_path)
                        st.session_state.model = model
                        st.session_state.model_loaded = True
                        progress_bar.progress(70)

                        # Validate data
                        status_text.text("✅ Validating data...")
                        is_valid, errors = model_predictor.validate_data_for_prediction(daily_tracker)
                        if not is_valid:
                            st.error(f"❌ Data validation failed:\n" + "\n".join(f"- {e}" for e in errors))
                            st.stop()

                        progress_bar.progress(80)

                        # Generate predictions
                        status_text.text("🔮 Generating predictions...")
                        predictions = model_predictor.predict_next_day(model, daily_tracker)
                        st.session_state.predictions = predictions

                        progress_bar.progress(100)
                        status_text.text("✅ Processing complete!")

                st.success("🎉 Data processed and predictions generated successfully!")

                # Show processing log
                with st.expander("📋 View processing log"):
                    st.code(output_buffer.getvalue())

            except Exception as e:
                st.error(f"❌ Error during processing: {str(e)}")
                with st.expander("🔍 Error details"):
                    st.code(traceback.format_exc())
                st.stop()

    # Display results if available
    if st.session_state.predictions is not None:
        st.markdown("---")
        st.markdown('<div class="section-header">📊 Prediction Results</div>', unsafe_allow_html=True)

        predictions = st.session_state.predictions

        # Get summary
        summary = model_predictor.get_prediction_summary(predictions)

        # Display summary metrics
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Prediction Date", summary['prediction_date'].strftime('%Y-%m-%d') if summary['prediction_date'] else 'N/A')

        with col2:
            st.metric("Total Delivery", f"{summary['total_delivery']:,.0f} units")

        with col3:
            st.metric("Expected Waste", f"{summary['total_expected_waste']:,.0f} units ({summary['waste_rate_pct']:.1f}%)")

        with col4:
            st.metric("Total SKUs", f"{summary['total_skus']:,}")

        # Distribution by store type
        if 'by_store_type' in summary:
            st.markdown("##### 📈 Delivery by Store Type")

            store_type_data = []
            for store_type, stats in summary['by_store_type'].items():
                store_type_data.append({
                    'Store Type': f"Type {store_type}",
                    'Total Delivery': int(stats['sum']),
                    'SKU Count': int(stats['count']),
                    'Avg per SKU': round(stats['sum'] / stats['count'], 1)
                })

            st.dataframe(
                pd.DataFrame(store_type_data),
                use_container_width=True,
                hide_index=True
            )

        # Preview table
        st.markdown("##### 📋 Delivery Plan Preview (First 50 rows)")
        st.dataframe(
            predictions.head(50),
            use_container_width=True,
            hide_index=True
        )

        # Download button
        st.markdown("##### 💾 Download Results")

        csv = predictions.to_csv(index=False).encode('utf-8-sig')  # Use utf-8-sig for Excel compatibility

        filename = f"delivery_plan_{summary['prediction_date'].strftime('%Y_%m_%d')}.csv" if summary['prediction_date'] else "delivery_plan.csv"

        st.download_button(
            label="📥 Download Delivery Plan (CSV)",
            data=csv,
            file_name=filename,
            mime='text/csv',
            use_container_width=True
        )

        # Additional analysis
        with st.expander("📊 Additional Analysis"):
            col1, col2 = st.columns(2)

            with col1:
                st.markdown("**Top 10 SKUs by Delivery**")
                top10 = predictions.nlargest(10, 'recommended_delivery')[['storeid', 'product_num', 'recommended_delivery']]
                st.dataframe(top10, hide_index=True)

            with col2:
                st.markdown("**SKUs with Zero Delivery**")
                zero_delivery = predictions[predictions['recommended_delivery'] == 0]
                st.metric("Count", len(zero_delivery))
                if len(zero_delivery) > 0 and len(zero_delivery) <= 20:
                    st.dataframe(zero_delivery[['storeid', 'product_num']], hide_index=True)

        # High waste risk warning
        if 'expected_waste_rate' in predictions.columns:
            high_waste = predictions[predictions['expected_waste_rate'] > 0.10]
            if len(high_waste) > 0:
                st.warning(f"⚠️ {len(high_waste)} SKUs have expected waste rate > 10%. Consider reviewing these deliveries.")
                with st.expander("View high waste risk SKUs"):
                    high_waste_display = high_waste.nlargest(20, 'expected_waste_rate')[
                        ['storeid', 'product_num', 'recommended_delivery', 'expected_waste_rate']
                    ].copy()
                    high_waste_display['expected_waste_rate'] = (high_waste_display['expected_waste_rate'] * 100).round(1)
                    high_waste_display = high_waste_display.rename(columns={'expected_waste_rate': 'waste_rate_%'})
                    st.dataframe(high_waste_display, hide_index=True)

        # Max delivery exceedance warning
        if 'exceeds_max_delivery' in predictions.columns:
            exceeded = predictions[predictions['exceeds_max_delivery'] == True]
            if len(exceeded) > 0:
                st.error(f"🚨 {len(exceeded)} SKU-Store combinations exceed their maximum delivery limits!")
                with st.expander("View SKUs exceeding max delivery"):
                    exceeded_display = exceeded[
                        ['storeid', 'product_num', 'recommended_delivery', 'max_delivery']
                    ].copy()
                    exceeded_display['excess_amount'] = (exceeded_display['recommended_delivery'] - exceeded_display['max_delivery']).round()
                    exceeded_display['excess_percent'] = ((exceeded_display['recommended_delivery'] / exceeded_display['max_delivery'] - 1) * 100).round(1)
                    exceeded_display = exceeded_display.rename(columns={
                        'recommended_delivery': 'recommended',
                        'max_delivery': 'max_allowed',
                        'excess_amount': 'excess_qty',
                        'excess_percent': 'excess_%'
                    })
                    # Sort by excess percentage descending
                    exceeded_display = exceeded_display.sort_values('excess_%', ascending=False)
                    st.dataframe(exceeded_display, hide_index=True)
                    st.info("💡 Tip: Review these SKUs and consider adjusting the delivery plan or updating the maximum delivery limits.")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #7f8c8d; font-size: 0.9rem;">
    <p>Delivery Prediction System v1.0.0 | Enhanced Newsvendor Model v2.0</p>
    <p>For support, contact your IT administrator</p>
</div>
""", unsafe_allow_html=True)
