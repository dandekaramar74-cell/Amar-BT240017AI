import math
import statistics
from datetime import datetime
from models import db
from models.database import BusinessRecord, PredictionHistory

class MLEngine:
    @staticmethod
    def linear_regression(x_vals, y_vals):
        """
        Computes Ordinary Least Squares (OLS) Linear Regression:
        y = beta_0 + beta_1 * x
        Returns: (beta_0, beta_1, r_squared, std_error)
        """
        n = len(x_vals)
        if n < 2:
            return y_vals[0] if y_vals else 0.0, 0.0, 1.0, 0.0

        mean_x = statistics.mean(x_vals)
        mean_y = statistics.mean(y_vals)

        denom = sum((x - mean_x) ** 2 for x in x_vals)
        if denom == 0:
            return mean_y, 0.0, 0.0, 0.0

        numer = sum((x - mean_x) * (y - mean_y) for x, y in zip(x_vals, y_vals))
        beta_1 = numer / denom
        beta_0 = mean_y - (beta_1 * mean_x)

        # Residuals and R-squared calculation
        residuals = [(y - (beta_0 + beta_1 * x)) for x, y in zip(x_vals, y_vals)]
        ss_res = sum(r ** 2 for r in residuals)
        ss_tot = sum((y - mean_y) ** 2 for y in y_vals)
        r_squared = 1.0 - (ss_res / ss_tot) if ss_tot > 0 else 1.0
        r_squared = max(0.0, min(1.0, r_squared))

        # Standard error of regression
        std_err = math.sqrt(ss_res / (n - 2)) if n > 2 else 0.0

        return beta_0, beta_1, r_squared, std_err

    @staticmethod
    def exponential_smoothing(y_vals, alpha=0.3):
        """Simple exponential smoothing for time-series smoothing."""
        if not y_vals:
            return []
        smoothed = [y_vals[0]]
        for i in range(1, len(y_vals)):
            smoothed.append(alpha * y_vals[i] + (1 - alpha) * smoothed[-1])
        return smoothed

    @staticmethod
    def predict_next_sales(user_id, horizon_months=1):
        """
        Generates ML forecast for upcoming periods using historical business records.
        Returns:
            predicted_value, trend_direction, growth_rate_pct, confidence_interval, metrics
        """
        records = BusinessRecord.query.filter_by(user_id=user_id).order_by(BusinessRecord.period_date.asc()).all()
        if not records:
            return {
                'predicted_sales': 0.0,
                'trend_direction': 'Stable',
                'growth_rate_pct': 0.0,
                'confidence_lower': 0.0,
                'confidence_upper': 0.0,
                'r_squared': 0.0,
                'forecast_horizon': f"Month +{horizon_months}",
                'historical_actuals': [],
                'historical_fitted': [],
                'forecast_points': []
            }

        y_revenues = [r.revenue for r in records]
        x_steps = list(range(1, len(y_revenues) + 1))
        n = len(y_revenues)

        beta_0, beta_1, r_squared, std_err = MLEngine.linear_regression(x_steps, y_revenues)

        # Predict next target month (x = n + horizon_months)
        next_x = n + horizon_months
        raw_prediction = beta_0 + (beta_1 * next_x)
        predicted_sales = max(0.0, round(raw_prediction, 2))

        # Calculate growth rate compared to latest month
        latest_rev = y_revenues[-1]
        growth_rate_pct = ((predicted_sales - latest_rev) / latest_rev * 100) if latest_rev > 0 else 0.0

        # Trend direction determination
        if growth_rate_pct > 1.0:
            trend_direction = "Increasing"
        elif growth_rate_pct < -1.0:
            trend_direction = "Decreasing"
        else:
            trend_direction = "Stable"

        # 95% Confidence Interval
        margin_of_error = 1.96 * (std_err if std_err > 0 else (latest_rev * 0.05))
        conf_lower = max(0.0, round(predicted_sales - margin_of_error, 2))
        conf_upper = round(predicted_sales + margin_of_error, 2)

        # Generate forecast curve for charting (historical fitted + future forecast)
        fitted_curve = [round(beta_0 + (beta_1 * x), 2) for x in x_steps]
        forecast_points = []
        last_period_str = records[-1].period_date
        
        # Calculate next month label (e.g. 2026-09 -> 2026-10)
        try:
            year, month = map(int, last_period_str.split('-'))
            for step in range(1, horizon_months + 1):
                month += 1
                if month > 12:
                    month = 1
                    year += 1
                period_label = f"{year}-{month:02d}"
                pred_val = max(0.0, round(beta_0 + (beta_1 * (n + step)), 2))
                forecast_points.append({
                    'period': period_label,
                    'predicted_revenue': pred_val
                })
        except Exception:
            forecast_points.append({'period': 'Next Month', 'predicted_revenue': predicted_sales})

        # Persist prediction to database for history tracking
        try:
            history_entry = PredictionHistory(
                user_id=user_id,
                metric_name='Sales Revenue',
                horizon_label=forecast_points[0]['period'] if forecast_points else 'Next Month',
                predicted_value=predicted_sales,
                confidence_lower=conf_lower,
                confidence_upper=conf_upper,
                trend_direction=trend_direction,
                model_name='OLS Linear Regression',
                growth_rate_pct=growth_rate_pct
            )
            db.session.add(history_entry)
            db.session.commit()
        except Exception:
            db.session.rollback()

        return {
            'predicted_sales': predicted_sales,
            'trend_direction': trend_direction,
            'growth_rate_pct': round(growth_rate_pct, 2),
            'confidence_lower': conf_lower,
            'confidence_upper': conf_upper,
            'r_squared': round(r_squared, 4),
            'std_error': round(std_err, 2),
            'forecast_horizon': forecast_points[0]['period'] if forecast_points else 'Next Month',
            'historical_fitted': fitted_curve,
            'forecast_points': forecast_points
        }

    @staticmethod
    def detect_anomalies(user_id):
        """
        Detects statistical anomalies and outliers in expenses and revenue.
        Uses Z-Score analysis (outliers where |z| >= 1.75).
        """
        anomalies = []
        records = BusinessRecord.query.filter_by(user_id=user_id).all()
        if len(records) >= 3:
            expenses = [r.expenses for r in records]
            mean_exp = statistics.mean(expenses)
            std_exp = statistics.stdev(expenses) if len(expenses) > 1 else 0.0

            if std_exp > 0:
                for r in records:
                    z = (r.expenses - mean_exp) / std_exp
                    if z >= 1.75:
                        anomalies.append({
                            'period': r.period_date,
                            'type': 'Expense Spike',
                            'value': round(r.expenses, 2),
                            'z_score': round(z, 2),
                            'description': f"Expenses in {r.period_date} spiked to ₹{r.expenses:,.0f} (+{round(z, 1)} std dev above average)."
                        })

        return anomalies
