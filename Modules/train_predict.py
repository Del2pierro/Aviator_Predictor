import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures
import statsmodels.api as sm

class Predictor:
    def __init__(self, window=50):
        self.window = window

    def analyze_data(self, df):
        """Compute rolling mean, std, etc."""
        if df.empty:
            return {}
        multipliers = df['multiplier'].values
        rolling_mean = pd.Series(multipliers).rolling(self.window).mean().iloc[-1] if len(multipliers) >= self.window else np.mean(multipliers)
        rolling_std = pd.Series(multipliers).rolling(self.window).std().iloc[-1] if len(multipliers) >= self.window else np.std(multipliers)
        # Simple prediction: next is rolling_mean
        prediction = rolling_mean
        confidence_interval = (prediction - 1.96 * rolling_std, prediction + 1.96 * rolling_std)
        return {
            'rolling_mean': rolling_mean,
            'rolling_std': rolling_std,
            'prediction': prediction,
            'confidence_interval': confidence_interval
        }

    def predict_next(self, df):
        """More advanced prediction using linear regression on recent data."""
        if len(df) < 10:
            return self.analyze_data(df)
        recent = df.tail(100)
        X = np.arange(len(recent)).reshape(-1, 1)
        y = recent['multiplier'].values
        # Polynomial features for trend
        poly = PolynomialFeatures(degree=2)
        X_poly = poly.fit_transform(X)
        model = LinearRegression()
        model.fit(X_poly, y)
        next_X = np.array([[len(recent)]])
        next_X_poly = poly.transform(next_X)
        prediction = model.predict(next_X_poly)[0]
        # Confidence interval using residuals
        residuals = y - model.predict(X_poly)
        std_resid = np.std(residuals)
        ci_lower = prediction - 1.96 * std_resid
        ci_upper = prediction + 1.96 * std_resid
        return {
            'prediction': prediction,
            'confidence_interval': (ci_lower, ci_upper)
        }