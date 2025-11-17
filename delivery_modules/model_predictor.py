#!/usr/bin/env python3
"""
Model Predictor Module for Delivery Prediction App

This module handles:
1. Loading the trained model
2. Making predictions for next day deliveries
3. Formatting prediction outputs
"""

import pandas as pd
import pickle
from datetime import datetime, timedelta
from typing import Optional
import os


def load_model(model_path: str):
    """
    Load the trained Enhanced Newsvendor Model.

    Args:
        model_path: Path to the trained model .pkl file

    Returns:
        Loaded model object

    Raises:
        FileNotFoundError: If model file doesn't exist
        Exception: If model loading fails
    """
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model file not found: {model_path}")

    try:
        with open(model_path, 'rb') as f:
            model = pickle.load(f)
        return model
    except Exception as e:
        raise Exception(f"Failed to load model: {str(e)}")


def predict_next_day(
    model,
    daily_tracker: pd.DataFrame,
    prediction_date: Optional[datetime] = None
) -> pd.DataFrame:
    """
    Generate delivery recommendations for next day.

    Args:
        model: Trained Enhanced Newsvendor Model
        daily_tracker: Historical daily tracker DataFrame
        prediction_date: Date to predict for (default: day after last date in data)

    Returns:
        DataFrame with columns:
            - date: prediction date
            - storeid: store ID
            - storenm: store name
            - product_num: product number
            - recommended_delivery: recommended delivery quantity (rounded to int)
            - predicted_demand: predicted demand (87th percentile)
            - expected_waste: expected waste quantity
            - expected_waste_rate: expected waste rate
            - store_type: store type
            - district: store district
            - driver_assigned: assigned driver name/ID
            - address: store address
    """
    # Determine prediction date
    if prediction_date is None:
        last_date = daily_tracker['date_only'].max()
        if isinstance(last_date, str):
            last_date = pd.to_datetime(last_date)
        prediction_date = last_date + timedelta(days=1)

    # Ensure daily_tracker is sorted
    daily_tracker = daily_tracker.sort_values(['storeid', 'product_num', 'date_only']).reset_index(drop=True)

    # Extract store info for later merge
    store_info_cols = ['storeid', 'storenm', 'district', 'driver_assigned', 'address']
    available_store_cols = [col for col in store_info_cols if col in daily_tracker.columns]

    if available_store_cols:
        store_info = daily_tracker[available_store_cols].drop_duplicates(subset=['storeid']).reset_index(drop=True)
    else:
        store_info = None

    # Generate predictions using model
    recommendations = model.predict_next_day_delivery(daily_tracker, prediction_date=prediction_date)

    # Round delivery to whole units
    recommendations['recommended_delivery'] = recommendations['recommended_delivery'].round().astype(int)

    # Clip negative values to 0
    recommendations['recommended_delivery'] = recommendations['recommended_delivery'].clip(lower=0)
    recommendations['expected_waste'] = recommendations['expected_waste'].clip(lower=0)

    # Add date column
    recommendations['date'] = prediction_date

    # Merge with store info if available
    if store_info is not None:
        recommendations = recommendations.merge(
            store_info,
            on='storeid',
            how='left'
        )

    # Sort by store and product
    recommendations = recommendations.sort_values(['storeid', 'product_num']).reset_index(drop=True)

    # Select and reorder columns for output
    output_columns = [
        'date',
        'storeid',
        'storenm',
        'product_num',
        'recommended_delivery'
    ]

    # Add optional columns if they exist
    for col in ['store_type', 'predicted_demand', 'expected_waste', 'expected_waste_rate',
                'district', 'driver_assigned', 'address']:
        if col in recommendations.columns:
            output_columns.append(col)

    # Ensure all required columns exist
    final_columns = [col for col in output_columns if col in recommendations.columns]
    recommendations = recommendations[final_columns]

    return recommendations


def split_by_driver(recommendations: pd.DataFrame) -> dict:
    """
    Split recommendations into separate DataFrames for each driver.

    Args:
        recommendations: DataFrame with prediction results including driver_assigned column

    Returns:
        Dictionary where keys are driver names/IDs and values are DataFrames
        with recommendations for that driver. Includes a special key 'unassigned'
        for stores without assigned drivers.
    """
    if 'driver_assigned' not in recommendations.columns:
        raise ValueError("driver_assigned column not found in recommendations")

    driver_splits = {}

    # Get unique drivers (excluding NaN/None)
    drivers = recommendations['driver_assigned'].dropna().unique()

    # Split by each driver
    for driver in drivers:
        driver_data = recommendations[recommendations['driver_assigned'] == driver].copy()
        if len(driver_data) > 0:
            driver_splits[driver] = driver_data

    # Handle unassigned stores
    unassigned_data = recommendations[recommendations['driver_assigned'].isna()].copy()
    if len(unassigned_data) > 0:
        driver_splits['unassigned'] = unassigned_data

    return driver_splits


def get_prediction_summary(recommendations: pd.DataFrame) -> dict:
    """
    Generate summary statistics for predictions.

    Args:
        recommendations: DataFrame with prediction results

    Returns:
        Dictionary with summary statistics
    """
    summary = {
        'prediction_date': recommendations['date'].iloc[0] if len(recommendations) > 0 else None,
        'total_skus': len(recommendations),
        'total_stores': recommendations['storeid'].nunique() if 'storeid' in recommendations.columns else 0,
        'total_products': recommendations['product_num'].nunique() if 'product_num' in recommendations.columns else 0,
        'total_delivery': recommendations['recommended_delivery'].sum(),
        'total_expected_waste': recommendations['expected_waste'].sum() if 'expected_waste' in recommendations.columns else 0,
        'avg_delivery_per_sku': recommendations['recommended_delivery'].mean(),
        'max_delivery': recommendations['recommended_delivery'].max(),
        'zero_delivery_count': (recommendations['recommended_delivery'] == 0).sum(),
    }

    # Calculate waste rate
    if summary['total_delivery'] > 0 and 'expected_waste' in recommendations.columns:
        summary['waste_rate_pct'] = (summary['total_expected_waste'] / summary['total_delivery'] * 100)
    else:
        summary['waste_rate_pct'] = 0

    # Expected effective supply
    summary['expected_effective_supply'] = summary['total_delivery'] - summary['total_expected_waste']

    # Distribution by store type
    if 'store_type' in recommendations.columns:
        store_type_summary = recommendations.groupby('store_type')['recommended_delivery'].agg(['sum', 'count']).to_dict('index')
        summary['by_store_type'] = store_type_summary

    return summary


def format_summary_text(summary: dict) -> str:
    """
    Format summary statistics as readable text.

    Args:
        summary: Dictionary from get_prediction_summary()

    Returns:
        Formatted text string
    """
    text = []
    text.append("=" * 60)
    text.append("PREDICTION SUMMARY")
    text.append("=" * 60)

    if summary['prediction_date']:
        text.append(f"Prediction Date: {summary['prediction_date']}")

    text.append(f"\nOverall Statistics:")
    text.append(f"  Total SKUs: {summary['total_skus']:,}")
    text.append(f"  Unique Stores: {summary['total_stores']:,}")
    text.append(f"  Unique Products: {summary['total_products']:,}")

    text.append(f"\nDelivery Plan:")
    text.append(f"  Total Recommended Delivery: {summary['total_delivery']:,.0f} units")
    text.append(f"  Expected Waste: {summary['total_expected_waste']:,.0f} units ({summary['waste_rate_pct']:.2f}%)")
    text.append(f"  Expected Effective Supply: {summary['expected_effective_supply']:,.0f} units")

    text.append(f"\nDelivery Distribution:")
    text.append(f"  Average per SKU: {summary['avg_delivery_per_sku']:.1f} units")
    text.append(f"  Maximum per SKU: {summary['max_delivery']:,.0f} units")
    text.append(f"  SKUs with zero delivery: {summary['zero_delivery_count']:,}")

    if 'by_store_type' in summary:
        text.append(f"\nBy Store Type:")
        for store_type, stats in summary['by_store_type'].items():
            text.append(f"  Type {store_type}: {stats['sum']:,.0f} units ({stats['count']} SKUs)")

    text.append("=" * 60)

    return "\n".join(text)


def validate_data_for_prediction(daily_tracker: pd.DataFrame) -> tuple[bool, list]:
    """
    Validate that daily tracker has required columns and data for prediction.

    Args:
        daily_tracker: Daily tracker DataFrame

    Returns:
        Tuple of (is_valid: bool, errors: list of error messages)
    """
    errors = []

    # Check required columns
    required_columns = [
        'storeid', 'product_num', 'date_only', 'sale_qty', 'delivery_qty',
        'return_qty', 'store_type'
    ]

    missing_cols = [col for col in required_columns if col not in daily_tracker.columns]
    if missing_cols:
        errors.append(f"Missing required columns: {', '.join(missing_cols)}")

    # Check data not empty
    if len(daily_tracker) == 0:
        errors.append("Daily tracker is empty")

    # Check date column is valid
    if 'date_only' in daily_tracker.columns:
        try:
            daily_tracker['date_only'] = pd.to_datetime(daily_tracker['date_only'])
        except:
            errors.append("date_only column contains invalid dates")

    # Check for minimum data requirements (at least 28 days for lag features)
    if 'date_only' in daily_tracker.columns and len(daily_tracker) > 0:
        date_range = (daily_tracker['date_only'].max() - daily_tracker['date_only'].min()).days
        if date_range < 28:
            errors.append(f"Insufficient historical data: {date_range} days (minimum 28 days required for features)")

    return len(errors) == 0, errors
