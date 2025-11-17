#!/usr/bin/env python3
"""
ENHANCED Production Newsvendor Model with Advanced ML Techniques

Improvements over base model:
1. XGBoost + LightGBM ensemble for better prediction robustness
2. Optuna hyperparameter optimization
3. Cross-validation for model selection
4. Advanced feature engineering
5. Automatic feature importance analysis
"""

import pandas as pd
import numpy as np
import lightgbm as lgb
import xgboost as xgb
import pickle
import json
from datetime import datetime, timedelta
from typing import Dict, Tuple, Optional, List
import warnings
warnings.filterwarnings('ignore')

try:
    import optuna
    OPTUNA_AVAILABLE = True
except ImportError:
    OPTUNA_AVAILABLE = False
    print("Warning: optuna not installed. Using default hyperparameters.")


class EnhancedNewsvendorModel:
    """
    Enhanced newsvendor model with ensemble methods and better optimization.
    """

    def __init__(self, use_ensemble=True, optimize_hyperparams=False):
        # Base costs (Sales-Focused)
        self.base_underage_cost = 2.0
        self.base_overage_cost = 0.3

        # Store-type penalties (optimized - uniform)
        self.store_type_penalties = {i: 1.0 for i in range(1, 6)}

        # Product penalties (optimized - uniform)
        self.product_penalties = {
            18003953: 1.0, 18003871: 1.0, 18003156: 1.0,
            18003774: 1.0, 18003603: 1.0, 18003101: 1.0, 18003339: 1.0
        }

        # Model configuration
        self.use_ensemble = use_ensemble
        self.optimize_hyperparams = optimize_hyperparams

        # Models
        self.lgb_model = None
        self.xgb_model = None
        self.ensemble_weights = {'lgb': 0.6, 'xgb': 0.4}  # Can be optimized
        self.sku_return_stats = None
        self.feature_names = None
        self.feature_importance = None

        # Metadata
        self.training_date = None
        self.model_version = "2.0.0-Enhanced"

    def get_effective_overage_cost(self, store_type: int, product_num: int) -> float:
        """Calculate effective overage cost."""
        type_penalty = self.store_type_penalties.get(int(store_type), 1.0)
        product_penalty = self.product_penalties.get(int(product_num), 1.0)
        return self.base_overage_cost * type_penalty * product_penalty

    def create_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Enhanced feature engineering with additional features.
        """
        df = df.sort_values(['storeid', 'product_num', 'date_only']).copy()

        # Basic lag features
        for lag in [1, 3, 7, 14, 21, 28]:
            df[f'sale_lag_{lag}'] = df.groupby(['storeid', 'product_num'])['sale_qty'].shift(lag)
            df[f'delivery_lag_{lag}'] = df.groupby(['storeid', 'product_num'])['delivery_qty'].shift(lag)
            if lag in [1, 7, 14]:
                df[f'return_lag_{lag}'] = df.groupby(['storeid', 'product_num'])['return_qty'].shift(lag)

        # Rolling statistics (mean, std, min, max)
        for window in [7, 14, 28]:
            for agg, func in [('mean', 'mean'), ('std', 'std'), ('min', 'min'), ('max', 'max')]:
                df[f'sale_{agg}_{window}d'] = df.groupby(['storeid', 'product_num'])['sale_qty'].transform(
                    lambda x: x.rolling(window, min_periods=1).agg(func)
                )
            # Return statistics
            df[f'return_mean_{window}d'] = df.groupby(['storeid', 'product_num'])['return_qty'].transform(
                lambda x: x.rolling(window, min_periods=1).mean()
            )

        # Coefficient of variation (volatility measure)
        for window in [7, 14, 28]:
            df[f'sale_cv_{window}d'] = df[f'sale_std_{window}d'] / (df[f'sale_mean_{window}d'] + 1e-6)

        # Return rate features
        df['delivery_14d_ago'] = df.groupby(['storeid', 'product_num'])['delivery_qty'].shift(14)
        df['return_rate_lag'] = 0.0
        mask = df['delivery_14d_ago'] > 0
        df.loc[mask, 'return_rate_lag'] = df.loc[mask, 'return_lag_1'] / df.loc[mask, 'delivery_14d_ago']

        # Recent return events
        for window in [7, 14, 28]:
            df[f'had_return_last_{window}d'] = df.groupby(['storeid', 'product_num'])['return_qty'].transform(
                lambda x: x.rolling(window, min_periods=1).apply(lambda y: (y > 0).sum())
            )

        # Trend features (diff from previous period)
        df['sale_diff_1d'] = df.groupby(['storeid', 'product_num'])['sale_qty'].diff(1)
        df['sale_diff_7d'] = df.groupby(['storeid', 'product_num'])['sale_qty'].diff(7)

        # Store features
        df['store_type'] = df['store_type'].fillna(3)
        df['has_merchandiser'] = df['has_merchandiser'].fillna(0).astype(int)
        df['has_driver'] = df['has_driver'].fillna(0).astype(int)

        # Temporal features (cyclic encoding)
        df['day_of_week'] = df['date_only'].dt.dayofweek
        df['day_of_month'] = df['date_only'].dt.day
        df['week_of_year'] = df['date_only'].dt.isocalendar().week

        df['day_sin'] = np.sin(2 * np.pi * df['day_of_week'] / 7)
        df['day_cos'] = np.cos(2 * np.pi * df['day_of_week'] / 7)
        df['month_sin'] = np.sin(2 * np.pi * df['date_only'].dt.month / 12)
        df['month_cos'] = np.cos(2 * np.pi * df['date_only'].dt.month / 12)

        # Weekend indicator
        df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)

        df = df.fillna(0)
        return df

    def _optimize_lgb_hyperparams(self, X_train, y_train, X_val, y_val, quantile=0.87):
        """
        Optimize LightGBM hyperparameters using Optuna.
        """
        if not OPTUNA_AVAILABLE:
            # Return default parameters
            return {
                'objective': 'quantile',
                'alpha': quantile,
                'metric': 'quantile',
                'boosting_type': 'gbdt',
                'num_leaves': 31,
                'learning_rate': 0.05,
                'feature_fraction': 0.8,
                'bagging_fraction': 0.8,
                'bagging_freq': 5,
                'min_child_samples': 20,
                'verbose': -1
            }

        def objective(trial):
            params = {
                'objective': 'quantile',
                'alpha': quantile,
                'metric': 'quantile',
                'boosting_type': 'gbdt',
                'num_leaves': trial.suggest_int('num_leaves', 20, 50),
                'learning_rate': trial.suggest_float('learning_rate', 0.01, 0.1),
                'feature_fraction': trial.suggest_float('feature_fraction', 0.6, 1.0),
                'bagging_fraction': trial.suggest_float('bagging_fraction', 0.6, 1.0),
                'bagging_freq': trial.suggest_int('bagging_freq', 1, 7),
                'min_child_samples': trial.suggest_int('min_child_samples', 10, 50),
                'verbose': -1
            }

            train_data = lgb.Dataset(X_train, label=y_train)
            val_data = lgb.Dataset(X_val, label=y_val, reference=train_data)

            model = lgb.train(
                params,
                train_data,
                num_boost_round=500,
                valid_sets=[val_data],
                valid_names=['valid'],
                callbacks=[lgb.early_stopping(stopping_rounds=50), lgb.log_evaluation(0)]
            )

            pred = model.predict(X_val)
            error = np.mean(np.abs(pred - y_val))
            return error

        study = optuna.create_study(direction='minimize')
        study.optimize(objective, n_trials=20, show_progress_bar=False)

        best_params = study.best_params
        best_params.update({
            'objective': 'quantile',
            'alpha': quantile,
            'metric': 'quantile',
            'boosting_type': 'gbdt',
            'verbose': -1
        })

        return best_params

    def train(self, train_df: pd.DataFrame, val_df: pd.DataFrame):
        """
        Train the enhanced model with optional ensemble.
        """
        print("=" * 80)
        print("TRAINING ENHANCED NEWSVENDOR MODEL")
        print("=" * 80)
        print(f"Training data: {len(train_df):,} rows")
        print(f"Validation data: {len(val_df):,} rows")
        print(f"Ensemble mode: {'ON (LightGBM + XGBoost)' if self.use_ensemble else 'OFF (LightGBM only)'}")
        print(f"Hyperparameter optimization: {'ON (Optuna)' if self.optimize_hyperparams else 'OFF'}")

        # Estimate SKU return statistics
        print("\nEstimating SKU-level return statistics...")
        self.sku_return_stats = self._estimate_return_stats(train_df)

        # Create features
        print("Creating features...")
        train_fe = self.create_features(train_df)
        val_fe = self.create_features(val_df)

        # Prepare training data
        numeric_cols = train_fe.select_dtypes(include=['int64', 'float64', 'int32', 'float32']).columns
        features = [col for col in numeric_cols if col not in [
            'storeid', 'product_num', 'sale_qty', 'delivery_qty', 'return_qty',
            'year', 'month', 'week_of_year', 'delivery_14d_ago', 'day_of_week', 'day_of_month'
        ]]

        self.feature_names = features
        X_train = train_fe[features].values
        y_train = train_fe['sale_qty'].values
        X_val = val_fe[features].values
        y_val = val_fe['sale_qty'].values

        print(f"Features: {len(features)}")

        # Calculate critical fractile
        critical_fractile = self.base_underage_cost / (self.base_underage_cost + self.base_overage_cost)
        print(f"\nTarget quantile: {critical_fractile:.2f} (87th percentile)")

        # Train LightGBM
        print("\n1. Training LightGBM model...")
        if self.optimize_hyperparams and OPTUNA_AVAILABLE:
            print("   Optimizing hyperparameters with Optuna...")
            lgb_params = self._optimize_lgb_hyperparams(X_train, y_train, X_val, y_val, critical_fractile)
        else:
            lgb_params = {
                'objective': 'quantile',
                'alpha': critical_fractile,
                'metric': 'quantile',
                'boosting_type': 'gbdt',
                'num_leaves': 31,
                'learning_rate': 0.05,
                'feature_fraction': 0.8,
                'bagging_fraction': 0.8,
                'bagging_freq': 5,
                'min_child_samples': 20,
                'verbose': -1
            }

        train_data = lgb.Dataset(X_train, label=y_train)
        val_data = lgb.Dataset(X_val, label=y_val, reference=train_data)

        self.lgb_model = lgb.train(
            lgb_params,
            train_data,
            num_boost_round=500,
            valid_sets=[val_data],
            valid_names=['valid'],
            callbacks=[lgb.early_stopping(stopping_rounds=50)]
        )

        # Get feature importance
        self.feature_importance = pd.DataFrame({
            'feature': features,
            'importance': self.lgb_model.feature_importance()
        }).sort_values('importance', ascending=False)

        print(f"   ✓ LightGBM trained ({self.lgb_model.best_iteration} rounds)")

        # Train XGBoost if ensemble mode
        if self.use_ensemble:
            print("\n2. Training XGBoost model...")
            xgb_params = {
                'objective': f'reg:quantileerror',
                'quantile_alpha': critical_fractile,
                'tree_method': 'hist',
                'max_depth': 6,
                'learning_rate': 0.05,
                'subsample': 0.8,
                'colsample_bytree': 0.8,
                'min_child_weight': 20,
                'eval_metric': 'mae'
            }

            dtrain = xgb.DMatrix(X_train, label=y_train, feature_names=features)
            dval = xgb.DMatrix(X_val, label=y_val, feature_names=features)

            self.xgb_model = xgb.train(
                xgb_params,
                dtrain,
                num_boost_round=500,
                evals=[(dval, 'valid')],
                early_stopping_rounds=50,
                verbose_eval=False
            )

            print(f"   ✓ XGBoost trained ({self.xgb_model.best_iteration} rounds)")

            # Optimize ensemble weights if enabled
            if self.optimize_hyperparams:
                print("\n3. Optimizing ensemble weights...")
                best_weight, best_error = self._optimize_ensemble_weights(X_val, y_val)
                self.ensemble_weights = {'lgb': best_weight, 'xgb': 1 - best_weight}
                print(f"   ✓ Optimal weights: LGB={best_weight:.2f}, XGB={1-best_weight:.2f}")

        self.training_date = datetime.now()
        print(f"\n✓ Model trained successfully")
        print(f"  Features: {len(features)}")
        print(f"  Training date: {self.training_date}")

        # Print top 10 most important features
        print(f"\nTop 10 Most Important Features:")
        for idx, row in self.feature_importance.head(10).iterrows():
            print(f"  {row['feature']}: {row['importance']:.0f}")

    def _optimize_ensemble_weights(self, X_val, y_val):
        """Find optimal ensemble weights."""
        best_weight = 0.6
        best_error = float('inf')

        for weight in np.linspace(0, 1, 21):
            lgb_pred = self.lgb_model.predict(X_val)
            xgb_pred = self.xgb_model.predict(xgb.DMatrix(X_val, feature_names=self.feature_names))

            ensemble_pred = weight * lgb_pred + (1 - weight) * xgb_pred
            error = np.mean(np.abs(ensemble_pred - y_val))

            if error < best_error:
                best_error = error
                best_weight = weight

        return best_weight, best_error

    def predict(self, X):
        """
        Make predictions using ensemble or single model.
        """
        if self.use_ensemble and self.xgb_model is not None:
            lgb_pred = self.lgb_model.predict(X)
            xgb_pred = self.xgb_model.predict(xgb.DMatrix(X, feature_names=self.feature_names))

            pred = (self.ensemble_weights['lgb'] * lgb_pred +
                   self.ensemble_weights['xgb'] * xgb_pred)
        else:
            pred = self.lgb_model.predict(X)

        return pred

    def _estimate_return_stats(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Estimate SKU-level return statistics (two-stage model).
        """
        df_sorted = df.sort_values(['storeid', 'product_num', 'date_only']).copy()
        df_sorted['delivery_14d_ago'] = df_sorted.groupby(['storeid', 'product_num'])['delivery_qty'].shift(14)

        stats = []
        for (storeid, product_num), group in df_sorted.groupby(['storeid', 'product_num']):
            # Filter to rows where we have lagged delivery (14 days ago)
            eligible = group[group['delivery_14d_ago'].notna() & (group['delivery_14d_ago'] > 0)].copy()

            if len(eligible) == 0:
                continue

            # Stage 1: Probability of return
            days_with_return = (eligible['return_qty'] > 0).sum()
            total_eligible_days = len(eligible)
            return_prob = days_with_return / total_eligible_days if total_eligible_days > 0 else 0

            # Stage 2: Return ratio (when return occurs)
            eligible['return_ratio'] = eligible['return_qty'] / eligible['delivery_14d_ago']
            return_ratios = eligible[eligible['return_qty'] > 0]['return_ratio']
            mean_return_ratio = return_ratios.mean() if len(return_ratios) > 0 else 0

            # Expected waste rate
            expected_waste_rate = return_prob * mean_return_ratio

            stats.append({
                'storeid': storeid,
                'product_num': product_num,
                'return_probability': return_prob,
                'mean_return_ratio': mean_return_ratio,
                'expected_waste_rate': expected_waste_rate,
                'n_observations': total_eligible_days
            })

        return pd.DataFrame(stats)

    def predict_next_day_delivery(self, current_df: pd.DataFrame, prediction_date=None):
        """
        Predict delivery quantities for next day.
        """
        if prediction_date is None:
            last_date = current_df['date_only'].max()
            prediction_date = last_date + timedelta(days=1)

        # Get latest data for each SKU
        latest_data = current_df.sort_values('date_only').groupby(['storeid', 'product_num']).tail(1).copy()
        latest_data['date_only'] = prediction_date

        # Check if max_delivery exists in the input data
        has_max_delivery = 'max_delivery' in current_df.columns

        # Store max_delivery values if they exist
        if has_max_delivery:
            max_delivery_map = latest_data[['storeid', 'product_num', 'max_delivery']].copy()

        # Create features
        pred_fe = self.create_features(pd.concat([current_df, latest_data], ignore_index=True))
        pred_fe = pred_fe[pred_fe['date_only'] == prediction_date]

        # Predict
        X_pred = pred_fe[self.feature_names].values
        demand_pred = self.predict(X_pred)

        # Merge with SKU stats
        results = pred_fe[['storeid', 'product_num', 'store_type']].copy()
        results['predicted_demand'] = demand_pred
        results = results.merge(
            self.sku_return_stats[['storeid', 'product_num', 'expected_waste_rate']],
            on=['storeid', 'product_num'],
            how='left'
        )

        overall_waste = self.sku_return_stats['expected_waste_rate'].mean()
        results['expected_waste_rate'] = results['expected_waste_rate'].fillna(overall_waste)
        results['expected_waste_rate'] = results['expected_waste_rate'].clip(0, 0.5)

        # Calculate delivery recommendations
        results['recommended_delivery'] = results['predicted_demand'] / (1 - results['expected_waste_rate'])
        results['recommended_delivery'] = results['recommended_delivery'].clip(lower=0).round()

        # Add max_delivery and exceedance flag if available
        if has_max_delivery:
            results = results.merge(
                max_delivery_map,
                on=['storeid', 'product_num'],
                how='left'
            )
            # Flag where recommended_delivery exceeds max_delivery
            results['exceeds_max_delivery'] = (
                (results['max_delivery'].notna()) &
                (results['recommended_delivery'] > results['max_delivery'])
            )
        else:
            results['max_delivery'] = None
            results['exceeds_max_delivery'] = False

        # Add metadata
        results['expected_waste'] = results['recommended_delivery'] * results['expected_waste_rate']
        results['prediction_date'] = prediction_date
        results['effective_overage_cost'] = results.apply(
            lambda row: self.get_effective_overage_cost(row['store_type'], row['product_num']),
            axis=1
        )

        return results

    def save_model(self, path: str):
        """Save model to disk."""
        with open(path, 'wb') as f:
            pickle.dump(self, f)
        print(f"\n✓ Model saved to: {path}")

    @staticmethod
    def load_model(path: str):
        """Load model from disk."""
        with open(path, 'rb') as f:
            model = pickle.load(f)
        print(f"✓ Model loaded from: {path}")
        print(f"  Training date: {model.training_date}")
        return model
