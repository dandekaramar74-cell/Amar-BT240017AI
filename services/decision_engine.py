from models import db
from models.database import BusinessAlert
from services.bi_engine import BIEngine
from services.ml_engine import MLEngine

class DecisionEngine:
    @staticmethod
    def evaluate_business_health(user_id):
        """
        Evaluates current business indicators and generates a comprehensive
        health report with a composite score (0-100), automated alerts,
        and prioritized strategic recommendations.
        """
        kpis = BIEngine.get_summary_kpis(user_id)
        forecast = MLEngine.predict_next_sales(user_id, horizon_months=1)
        expense_breakdown = BIEngine.get_expense_breakdown(user_id)

        revenue = kpis.get('revenue', 0.0)
        expenses = kpis.get('expenses', 0.0)
        profit = kpis.get('profit', 0.0)
        margin = kpis.get('profit_margin_pct', 0.0)
        growth = kpis.get('mom_growth_pct', 0.0)
        pred_sales = forecast.get('predicted_sales', 0.0)
        trend = forecast.get('trend_direction', 'Stable')

        # Compute Composite Business Health Score (0 - 100)
        # Margin factor (up to 35 pts)
        margin_score = min(35.0, max(0.0, margin * 0.9))
        # Expense control factor (up to 25 pts)
        exp_ratio = (expenses / revenue) if revenue > 0 else 1.0
        exp_score = max(0.0, 25.0 * (1.0 - max(0.0, exp_ratio - 0.5) * 2))
        # Growth factor (up to 20 pts)
        growth_score = min(20.0, max(0.0, (growth + 10) * 1.0))
        # Trend factor (up to 20 pts)
        trend_score = 20.0 if trend == "Increasing" else (10.0 if trend == "Stable" else 0.0)

        health_score = round(min(100.0, max(10.0, margin_score + exp_score + growth_score + trend_score)), 1)

        # Health tier & summary badge
        if health_score >= 80:
            health_status = "Excellent"
            health_color = "emerald"
        elif health_score >= 60:
            health_status = "Healthy"
            health_color = "blue"
        elif health_score >= 40:
            health_status = "Moderate Caution"
            health_color = "amber"
        else:
            health_status = "Critical Attention Needed"
            health_color = "rose"

        # Generate rule-based & ML alerts
        alerts = []

        # 1. Predictive Demand Alert
        if trend == "Increasing" and pred_sales > revenue:
            alerts.append({
                'type': 'success',
                'severity': 'medium',
                'title': f'📈 Upward Growth Anticipated (Next Month: ₹{pred_sales:,.0f})',
                'message': f'Sales trend is increasing with an expected next-month revenue of ₹{pred_sales:,.0f} (+{forecast.get("growth_rate_pct", 0)}%).',
                'recommendation': 'Increase inventory capacity by 10-15% and allocate additional support resources to accommodate higher order volumes without delivery delays.'
            })
        elif trend == "Decreasing":
            alerts.append({
                'type': 'warning',
                'severity': 'high',
                'title': '⚠️ Sales Deceleration Detected',
                'message': f'ML model detects a decreasing sales trajectory towards ₹{pred_sales:,.0f}.',
                'recommendation': 'Launch targeted re-engagement campaigns to past customers and consider limited-time promotional bundles to stimulate immediate sales velocity.'
            })

        # 2. Profit Margin Benchmark Alert
        if margin >= 30.0:
            alerts.append({
                'type': 'success',
                'severity': 'low',
                'title': f'💎 Strong Profit Margin ({margin}%)',
                'message': f'Current period net profit stands at ₹{profit:,.0f}, yielding an exceptional {margin}% net margin.',
                'recommendation': 'Maintain cost discipline while reinvesting a portion of surplus capital into high-ROI marketing channels.'
            })
        elif margin < 20.0 and revenue > 0:
            alerts.append({
                'type': 'warning',
                'severity': 'high',
                'title': f'⚠️ Compressed Profit Margin ({margin}%)',
                'message': f'Operating expenses of ₹{expenses:,.0f} are consuming {round(exp_ratio * 100, 1)}% of your top-line revenue.',
                'recommendation': 'Conduct an immediate line-item review of non-essential operational and SaaS expenses to recover at least 5% margin.'
            })

        # 3. Expense Composition Alert
        if expense_breakdown['categories']:
            # Check for categories that consume more than 40% of total expenses
            for cat, amt, pct in zip(expense_breakdown['categories'], expense_breakdown['amounts'], expense_breakdown['percentages']):
                if pct >= 40.0:
                    alerts.append({
                        'type': 'info',
                        'severity': 'medium',
                        'title': f'💡 High Expense Concentration in {cat} ({pct}%)',
                        'message': f'{cat} represents ₹{amt:,.0f} ({pct}%) of all operational expenditure this period.',
                        'recommendation': f'Verify milestone outcomes for {cat}. Benchmark rates with competitive vendors or automate repetitive workflows.'
                    })

        # 4. Best Seller Revenue Driver Alert
        best_product = kpis.get('best_selling_product')
        if best_product and best_product != "N/A":
            alerts.append({
                'type': 'info',
                'severity': 'low',
                'title': f'⭐ Flagship Revenue Driver: {best_product}',
                'message': f'{best_product} generated ₹{kpis.get("best_selling_revenue", 0):,.0f} in current period transactions.',
                'recommendation': 'Create cross-sell bundles pairing this flagship product with complementary higher-margin accessories or services.'
            })

        # Persist alerts to DB if not already stored
        try:
            for a in alerts:
                existing = BusinessAlert.query.filter_by(user_id=user_id, title=a['title']).first()
                if not existing:
                    new_alert = BusinessAlert(
                        user_id=user_id,
                        alert_type=a['type'],
                        severity=a['severity'],
                        title=a['title'],
                        message=a['message'],
                        recommendation=a['recommendation']
                    )
                    db.session.add(new_alert)
            db.session.commit()
        except Exception:
            db.session.rollback()

        # Strategic Action Items
        recommendations = [
            {
                'priority': 'High' if health_score < 70 else 'Medium',
                'category': 'Sales & Revenue Expansion',
                'title': 'Leverage Forecast Momentum for Supplier Terms',
                'action': f'With forecast revenue hitting ₹{pred_sales:,.0f}, negotiate 3-5% bulk discounts with primary component vendors.',
                'potential_impact': '+₹15,000 - ₹25,000 to monthly profit'
            },
            {
                'priority': 'Medium',
                'category': 'Expense Optimization',
                'title': 'Cap Discretionary Operating Outflows',
                'action': 'Implement a 2-stage approval process on departmental purchases exceeding ₹10,000.',
                'potential_impact': 'Reduces monthly cash burn by ~8%'
            },
            {
                'priority': 'High',
                'category': 'Customer Lifetime Value',
                'title': 'Deploy Retention Nudge to Recent Accounts',
                'action': f'Engage the {kpis.get("customers_count", 0)} active customer base with an automated Net Promoter Score (NPS) check-in.',
                'potential_impact': 'Improves repeat order rate by ~12%'
            }
        ]

        return {
            'health_score': health_score,
            'health_status': health_status,
            'health_color': health_color,
            'alerts': alerts,
            'recommendations': recommendations,
            'kpis': kpis,
            'forecast': forecast
        }

    @staticmethod
    def simulate_what_if(user_id, sales_volume_pct=0.0, price_change_pct=0.0, expense_change_pct=0.0):
        """
        Interactive sensitivity simulator:
        Calculates projected Revenue, Expenses, Net Profit, and Margin
        based on simulated percentage adjustments.
        """
        kpis = BIEngine.get_summary_kpis(user_id)
        base_revenue = kpis.get('revenue', 0.0)
        base_expenses = kpis.get('expenses', 0.0)
        base_profit = kpis.get('profit', 0.0)
        base_margin = kpis.get('profit_margin_pct', 0.0)

        # Revenue responds to both unit volume and pricing adjustments
        volume_factor = 1.0 + (sales_volume_pct / 100.0)
        price_factor = 1.0 + (price_change_pct / 100.0)
        simulated_revenue = base_revenue * volume_factor * price_factor

        # Variable expenses scale somewhat with volume (approx 40% variable, 60% fixed)
        # plus any general expense adjustment
        expense_factor = 1.0 + (expense_change_pct / 100.0)
        variable_portion = base_expenses * 0.40 * volume_factor
        fixed_portion = base_expenses * 0.60
        simulated_expenses = (variable_portion + fixed_portion) * expense_factor

        simulated_profit = simulated_revenue - simulated_expenses
        simulated_margin = (simulated_profit / simulated_revenue * 100.0) if simulated_revenue > 0 else 0.0
        profit_delta = simulated_profit - base_profit

        return {
            'base_revenue': round(base_revenue, 2),
            'base_expenses': round(base_expenses, 2),
            'base_profit': round(base_profit, 2),
            'base_margin_pct': round(base_margin, 2),
            'simulated_revenue': round(simulated_revenue, 2),
            'simulated_expenses': round(simulated_expenses, 2),
            'simulated_profit': round(simulated_profit, 2),
            'simulated_margin_pct': round(simulated_margin, 2),
            'profit_delta': round(profit_delta, 2),
            'profit_delta_pct': round((profit_delta / base_profit * 100), 2) if base_profit != 0 else 0.0
        }
