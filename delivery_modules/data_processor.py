#!/usr/bin/env python3
"""
Data Processing Module for Delivery Prediction App

This module handles:
1. Loading and standardizing raw Excel files (sales, delivery, store info)
2. Cleaning and filtering data
3. Merging datasets
4. Feature engineering
5. Generating daily tracker format
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, Tuple, Optional
import warnings
warnings.filterwarnings('ignore')


# Configuration
CONFIG = {
    # Stores to exclude (abnormal/special cases)
    'exclude_store_ids': [2322, 2323, 707, 6813, 3276, 130, 308],

    # Districts to exclude (outside service area)
    'exclude_districts': ['绵阳', '德阳', '什邡', '广汉', '股份'],
}


def process_sales_data(sales_file: str) -> pd.DataFrame:
    """
    Process sales Excel file into standardized format.

    Args:
        sales_file: Path to sales Excel file

    Returns:
        DataFrame with standardized sales data
    """
    print("  Loading sales data...")

    # Read sales file (try different Excel engines)
    try:
        sale = pd.read_excel(sales_file, engine='openpyxl')
    except:
        sale = pd.read_excel(sales_file)

    # Standardize column names
    sale.columns = ['storeid', 'storenm', 'date', 'product_num', 'product_name', 'unit_of_sale', 'sales', 'set']

    # Convert data types
    sale['date'] = pd.to_datetime(sale['date'])
    sale['date'] = sale['date'].dt.date  # strip time to keep only the date
    sale['unit_of_sale'] = pd.to_numeric(sale['unit_of_sale'], errors='coerce')
    sale['sales'] = pd.to_numeric(sale['sales'], errors='coerce')

    # Handle duplicates: aggregate by store, product, and date
    print(f"    - Before deduplication: {len(sale):,} records")
    sale = sale.groupby(['storeid', 'product_num', 'date'], as_index=False).agg({
        'unit_of_sale': 'sum',
        'sales': 'sum',
        **{col: 'first' for col in sale.columns if col not in ['storeid', 'product_num', 'date', 'unit_of_sale', 'sales']}
    })
    print(f"    - After deduplication: {len(sale):,} records")

    return sale


def process_delivery_data(delivery_file: str) -> pd.DataFrame:
    """
    Process delivery/return Excel file into standardized format.

    Args:
        delivery_file: Path to delivery Excel file

    Returns:
        DataFrame with standardized delivery/return data
    """
    print("  Loading delivery/return data...")

    # Read delivery file
    try:
        return_df = pd.read_excel(delivery_file, engine='openpyxl')
    except:
        return_df = pd.read_excel(delivery_file)

    # Standardize delivery/return data
    return_df.rename(columns={
        '红旗商品编码': 'product_num',
        '分店编码': 'storeid'
    }, inplace=True)

    # Parse delivery date
    return_df["date"] = pd.to_datetime(return_df["送货日期"].astype(str), format="%Y%m%d%H%M%S", errors="coerce")

    # Convert numeric columns
    if '收货数量' in return_df.columns:
        return_df['收货数量'] = pd.to_numeric(return_df['收货数量'], errors='coerce')

    print(f"    - Date range: {return_df['date'].min()} to {return_df['date'].max()}")
    print(f"    - Document types: {return_df['单据类型'].value_counts().to_dict() if '单据类型' in return_df.columns else 'N/A'}")

    return return_df


def process_store_info(store_file: str) -> pd.DataFrame:
    """
    Process store information Excel file into standardized format.

    Args:
        store_file: Path to store info Excel file

    Returns:
        DataFrame with standardized store information
    """
    print("  Loading store information...")

    # Load store information
    try:
        store_info = pd.read_excel(store_file, engine='openpyxl')
    except:
        store_info = pd.read_excel(store_file)

    # Drop unnecessary column (3rd column if it exists)
    if len(store_info.columns) > 8:
        store_info = store_info.drop(store_info.columns[2], axis=1)

    # Standardize column names based on number of columns
    base_columns = ['storeid', 'storenm', 'district', 'store_type', 'driver_assigned', 'merchandiser', 'sales_sep', 'address']

    if len(store_info.columns) >= len(base_columns):
        store_info.columns = base_columns[:len(store_info.columns)]

    # Check for optional product_num and max_delivery columns (for SKU-specific max values)
    # Expected format: columns beyond base_columns should be ['product_num', 'max_delivery']
    has_sku_max_data = False
    if len(store_info.columns) > len(base_columns):
        # Additional columns detected - assume they are product_num and max_delivery
        extra_cols = list(store_info.columns[len(base_columns):])
        if len(extra_cols) >= 2:
            store_info.rename(columns={extra_cols[0]: 'product_num', extra_cols[1]: 'max_delivery'}, inplace=True)
            has_sku_max_data = True
            print(f"    - Found SKU-specific max delivery data")

    # Clean merchandiser column
    if 'merchandiser' in store_info.columns:
        store_info['merchandiser'] = store_info['merchandiser'].replace('无', pd.NA)

    # Map store type to numeric
    if 'store_type' in store_info.columns:
        store_info['store_type'] = store_info['store_type'].astype(str).str.strip()
        store_type_map = {'A+': 1, 'A': 2, 'B': 3, 'C': 4, 'D': 5}
        store_info['store_type'] = store_info['store_type'].map(store_type_map).astype('Int64')

    # Drop sales_sep column if exists
    if 'sales_sep' in store_info.columns:
        store_info = store_info.drop(columns=['sales_sep'])

    # Convert max_delivery to numeric if present
    if 'max_delivery' in store_info.columns:
        store_info['max_delivery'] = pd.to_numeric(store_info['max_delivery'], errors='coerce')
        print(f"    - SKU-Store combinations with max delivery limits: {store_info['max_delivery'].notna().sum()}")

    print(f"    - Loaded {len(store_info):,} stores")
    if 'store_type' in store_info.columns:
        print(f"    - Store types: {store_info['store_type'].value_counts().sort_index().to_dict()}")
    if 'district' in store_info.columns:
        print(f"    - Districts: {store_info['district'].nunique()} unique")

    return store_info


def filter_and_clean_data(
    sale: pd.DataFrame,
    return_df: pd.DataFrame,
    store_info: pd.DataFrame
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Filter and clean datasets according to business rules.

    Args:
        sale: Sales DataFrame
        return_df: Delivery/return DataFrame
        store_info: Store information DataFrame

    Returns:
        Tuple of (filtered_sale, filtered_return, filtered_store_info)
    """
    print("\n  Filtering and cleaning data...")

    # Filter out stores from excluded districts
    print(f"    - Before filtering: {len(store_info):,} stores")
    exclude_pattern = '|'.join(CONFIG['exclude_districts'])
    mask = store_info['district'].astype(str).str.contains(exclude_pattern, na=False)
    store_info_clean = store_info[~mask].copy()
    print(f"    - After district filter: {len(store_info_clean):,} stores")

    # Find common stores across all datasets
    sale_ids = set(sale["storeid"].astype(str))
    return_ids = set(return_df["storeid"].astype(str))
    info_ids = set(store_info_clean["storeid"].astype(str))

    common_storeids = sale_ids & return_ids & info_ids
    print(f"    - Common stores across all datasets: {len(common_storeids)}")

    # Remove explicitly excluded stores
    exclude_ids_str = set(map(str, CONFIG['exclude_store_ids']))
    final_storeids = common_storeids - exclude_ids_str
    print(f"    - After removing excluded stores: {len(final_storeids)} stores")

    # Filter datasets to only include final stores
    sale_filtered = sale[sale["storeid"].astype(str).isin(final_storeids)].copy()
    return_filtered = return_df[return_df["storeid"].astype(str).isin(final_storeids)].copy()
    store_info_filtered = store_info_clean[store_info_clean["storeid"].astype(str).isin(final_storeids)].copy()

    print(f"    - Filtered datasets:")
    print(f"      Sales: {len(sale_filtered):,} records from {sale_filtered['storeid'].nunique()} stores")
    print(f"      Deliveries: {len(return_filtered):,} records from {return_filtered['storeid'].nunique()} stores")
    print(f"      Store info: {len(store_info_filtered):,} stores")

    return sale_filtered, return_filtered, store_info_filtered


def build_daily_tracker(
    sale_filtered: pd.DataFrame,
    return_filtered: pd.DataFrame,
    store_info_filtered: pd.DataFrame
) -> pd.DataFrame:
    """
    Build comprehensive daily tracker with all features.

    Args:
        sale_filtered: Filtered sales data
        return_filtered: Filtered delivery/return data
        store_info_filtered: Filtered store information

    Returns:
        Complete daily tracker DataFrame
    """
    print("\n  Building daily tracker...")

    # Prep sales
    sales_df = sale_filtered.copy()
    sales_df['date'] = pd.to_datetime(sales_df['date'])
    sales_df['date_only'] = sales_df['date'].dt.date
    sales_df['storeid'] = sales_df['storeid'].astype(str)
    sales_df['product_num'] = sales_df['product_num'].astype(str)

    # Prep returns/deliveries
    returns_df = return_filtered.copy()
    if 'date' in returns_df.columns:
        returns_df['date'] = pd.to_datetime(returns_df['date'])
        returns_df['date_only'] = returns_df['date'].dt.date
    else:
        returns_df['date_only'] = pd.NaT

    returns_df['storeid'] = returns_df['storeid'].astype(str)
    returns_df['product_num'] = returns_df['product_num'].astype(str)

    # Create base daily tracker from sales data
    print("    - Creating base from sales data...")
    daily_tracker = sales_df.groupby(['storeid', 'product_num', 'date_only'], as_index=False).agg({
        'unit_of_sale': 'sum',
        'sales': 'sum',
        'product_name': 'first',
        'storenm': 'first',
        'set': 'first'
    }).rename(columns={
        'unit_of_sale': 'sale_qty',
        'sales': 'sale_amount'
    })

    # Initialize delivery_qty and return_qty columns with 0
    daily_tracker['delivery_qty'] = 0
    daily_tracker['return_qty'] = 0

    # Aggregate and merge deliveries (直送单)
    print("    - Processing deliveries...")
    if '单据类型' in returns_df.columns and '收货数量' in returns_df.columns:
        deliveries = returns_df[returns_df['单据类型'] == '直送单'].copy()
        if len(deliveries) > 0:
            deliveries['收货数量'] = pd.to_numeric(deliveries['收货数量'], errors='coerce').fillna(0)
            daily_deliveries = (
                deliveries.groupby(['storeid', 'product_num', 'date_only'], as_index=False)['收货数量'].sum()
                          .rename(columns={'收货数量': 'delivery_qty'})
            )

            # Use outer merge to include all records
            daily_tracker = daily_tracker.merge(
                daily_deliveries, on=['storeid', 'product_num', 'date_only'], how='outer', suffixes=('', '_del')
            )
            if 'delivery_qty_del' in daily_tracker.columns:
                daily_tracker['delivery_qty'] = daily_tracker['delivery_qty'].fillna(0) + daily_tracker['delivery_qty_del'].fillna(0)
                daily_tracker.drop(columns=['delivery_qty_del'], inplace=True)

    # Aggregate and merge returns (退厂单)
    print("    - Processing returns...")
    if '单据类型' in returns_df.columns and '收货数量' in returns_df.columns:
        returns_only = returns_df[returns_df['单据类型'] == '退厂单'].copy()
        if len(returns_only) > 0:
            returns_only['收货数量'] = pd.to_numeric(returns_only['收货数量'], errors='coerce').fillna(0).abs()
            daily_returns = (
                returns_only.groupby(['storeid', 'product_num', 'date_only'], as_index=False)['收货数量'].sum()
                            .rename(columns={'收货数量': 'return_qty'})
            )

            # Use outer merge to include all records
            daily_tracker = daily_tracker.merge(
                daily_returns, on=['storeid', 'product_num', 'date_only'], how='outer', suffixes=('', '_ret')
            )
            if 'return_qty_ret' in daily_tracker.columns:
                daily_tracker['return_qty'] = daily_tracker['return_qty'].fillna(0) + daily_tracker['return_qty_ret'].fillna(0)
                daily_tracker.drop(columns=['return_qty_ret'], inplace=True)

    # Fill missing values from outer merges
    daily_tracker['sale_qty'] = daily_tracker['sale_qty'].fillna(0)
    daily_tracker['sale_amount'] = daily_tracker['sale_amount'].fillna(0)
    daily_tracker['delivery_qty'] = daily_tracker['delivery_qty'].fillna(0)
    daily_tracker['return_qty'] = daily_tracker['return_qty'].fillna(0)

    # Merge store information
    print("    - Merging store information...")
    store_info_df = store_info_filtered.copy()
    store_info_df['storeid'] = store_info_df['storeid'].astype(str)

    # Check if max_delivery data exists (SKU-specific)
    merge_cols = ['storeid', 'district', 'store_type', 'driver_assigned', 'merchandiser', 'address']

    if 'product_num' in store_info_df.columns and 'max_delivery' in store_info_df.columns:
        # SKU-specific max delivery data exists
        store_info_df['product_num'] = store_info_df['product_num'].astype(str)
        daily_tracker = daily_tracker.merge(
            store_info_df[['storeid', 'product_num', 'district', 'store_type', 'driver_assigned', 'merchandiser', 'address', 'max_delivery']],
            on=['storeid', 'product_num'],
            how='left',
            suffixes=('', '_store')
        )
        print("    - Merged SKU-specific max delivery limits")
    else:
        # No SKU-specific max delivery data
        daily_tracker = daily_tracker.merge(
            store_info_df[merge_cols],
            on='storeid',
            how='left',
            suffixes=('', '_store')
        )

    if 'storenm_store' in daily_tracker.columns:
        daily_tracker.drop(columns=['storenm_store'], inplace=True)

    # Feature Engineering
    print("    - Engineering features...")
    daily_tracker['date_only'] = pd.to_datetime(daily_tracker['date_only'])

    # Temporal features
    daily_tracker['day_of_week'] = daily_tracker['date_only'].dt.day_name()
    daily_tracker['day_of_week_num'] = daily_tracker['date_only'].dt.dayofweek
    daily_tracker['is_weekend'] = daily_tracker['day_of_week_num'].isin([5, 6]).astype(int)
    daily_tracker['week_of_year'] = daily_tracker['date_only'].dt.isocalendar().week
    daily_tracker['month'] = daily_tracker['date_only'].dt.month
    daily_tracker['month_name'] = daily_tracker['date_only'].dt.month_name()
    daily_tracker['year'] = daily_tracker['date_only'].dt.year

    # Store features
    daily_tracker['has_merchandiser'] = (~daily_tracker['merchandiser'].isna()).astype(int)
    daily_tracker['has_driver'] = (~daily_tracker['driver_assigned'].isna()).astype(int)

    # Inventory features
    daily_tracker['net_inventory_change'] = daily_tracker['delivery_qty'] - daily_tracker['return_qty']

    # Cumulative features
    daily_tracker = daily_tracker.sort_values(['storeid', 'product_num', 'date_only'])
    daily_tracker['cumulative_sale_qty'] = daily_tracker.groupby(['storeid', 'product_num'])['sale_qty'].cumsum()
    daily_tracker['cumulative_sale_amount'] = daily_tracker.groupby(['storeid', 'product_num'])['sale_amount'].cumsum()

    # Store-level aggregates
    store_features = daily_tracker.groupby('storeid').agg({
        'product_num': 'nunique',
        'sale_qty': 'mean',
        'sale_amount': 'mean'
    }).rename(columns={
        'product_num': 'store_product_count',
        'sale_qty': 'store_avg_sale_qty',
        'sale_amount': 'store_avg_sale_amount'
    })

    daily_tracker = daily_tracker.merge(store_features, on='storeid', how='left')

    # Reorder columns
    column_order = [
        'storeid', 'storenm', 'product_num', 'product_name', 'set',
        'date_only', 'year', 'month', 'month_name', 'week_of_year', 'day_of_week', 'day_of_week_num', 'is_weekend',
        'sale_qty', 'sale_amount', 'cumulative_sale_qty', 'cumulative_sale_amount',
        'delivery_qty', 'return_qty', 'net_inventory_change',
        'district', 'store_type', 'driver_assigned', 'has_driver', 'merchandiser', 'has_merchandiser', 'address',
        'max_delivery',
        'store_product_count', 'store_avg_sale_qty', 'store_avg_sale_amount'
    ]

    column_order = [col for col in column_order if col in daily_tracker.columns]
    daily_tracker = daily_tracker[column_order]

    # Sort final data
    daily_tracker = daily_tracker.sort_values(['storeid', 'product_num', 'date_only']).reset_index(drop=True)

    print(f"    - Final shape: {daily_tracker.shape}")
    print(f"    - Date range: {daily_tracker['date_only'].min()} to {daily_tracker['date_only'].max()}")

    return daily_tracker


def process_raw_data(
    sales_file: str,
    delivery_file: str,
    store_file: str,
    historical_csv: Optional[str] = None
) -> pd.DataFrame:
    """
    Main function to process raw data files into daily tracker format.

    Args:
        sales_file: Path to sales Excel file
        delivery_file: Path to delivery/return Excel file
        store_file: Path to store information Excel file
        historical_csv: Optional path to historical daily tracker to append to

    Returns:
        Complete daily tracker DataFrame
    """
    print("=" * 80)
    print("PROCESSING RAW DATA")
    print("=" * 80)
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    # Process each data source
    sale = process_sales_data(sales_file)
    return_df = process_delivery_data(delivery_file)
    store_info = process_store_info(store_file)

    # Filter and clean
    sale_filtered, return_filtered, store_info_filtered = filter_and_clean_data(
        sale, return_df, store_info
    )

    # Build daily tracker
    daily_tracker = build_daily_tracker(sale_filtered, return_filtered, store_info_filtered)

    # Append to historical data if provided
    if historical_csv:
        print(f"\n  Loading historical data from: {historical_csv}")
        historical_df = pd.read_csv(historical_csv, parse_dates=['date_only'])
        print(f"    - Historical records: {len(historical_df):,}")

        # Check for date overlap
        new_dates = set(daily_tracker['date_only'].dt.date)
        hist_dates = set(historical_df['date_only'].dt.date)
        overlap = new_dates & hist_dates

        if overlap:
            print(f"    - WARNING: Found {len(overlap)} overlapping dates")
            print(f"    - Removing overlapping dates from historical data...")
            historical_df = historical_df[~historical_df['date_only'].dt.date.isin(overlap)]

        # Combine datasets
        print("    - Combining with historical data...")
        daily_tracker = pd.concat([historical_df, daily_tracker], ignore_index=True)
        daily_tracker = daily_tracker.sort_values(['storeid', 'product_num', 'date_only']).reset_index(drop=True)
        print(f"    - Combined total: {len(daily_tracker):,} records")

    print("\n" + "=" * 80)
    print("PROCESSING COMPLETE")
    print("=" * 80)

    # Summary statistics
    print(f"\nSummary:")
    print(f"  Total records: {len(daily_tracker):,}")
    print(f"  Unique stores: {daily_tracker['storeid'].nunique()}")
    print(f"  Unique products: {daily_tracker['product_num'].nunique()}")
    print(f"  Date range: {daily_tracker['date_only'].min()} to {daily_tracker['date_only'].max()}")
    print(f"  Total sales quantity: {daily_tracker['sale_qty'].sum():,.0f}")
    print(f"  Total deliveries: {daily_tracker['delivery_qty'].sum():,.0f}")
    print(f"  Total returns: {daily_tracker['return_qty'].sum():,.0f}")

    return daily_tracker
