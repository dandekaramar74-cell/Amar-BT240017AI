from collections import defaultdict
from models.database import BusinessRecord, Sale, Expense

class BIEngine:
    @staticmethod
    def get_summary_kpis(user_id, period_filter=None):
        """
        Calculates executive business KPIs:
        - Total Revenue
        - Total Expenses
        - Total Profit
        - Profit Margin %
        - Total Units Sold
        - Total Customers
        - MoM Sales Growth %
        - Best Selling Product
        """
        records_query = BusinessRecord.query.filter_by(user_id=user_id).order_by(BusinessRecord.period_date.asc())
        all_records = records_query.all()

        if not all_records:
            return {
                'total_revenue': 0.0,
                'total_expenses': 0.0,
                'total_profit': 0.0,
                'profit_margin_pct': 0.0,
                'total_customers': 0,
                'total_products_sold': 0,
                'current_month_revenue': 0.0,
                'current_month_expenses': 0.0,
                'current_month_profit': 0.0,
                'mom_growth_pct': 0.0,
                'best_selling_product': "N/A",
                'best_selling_revenue': 0.0,
                'period_label': "No Data"
            }

        # Select latest or filtered record as the active benchmark
        if period_filter:
            target_record = next((r for r in all_records if r.period_date == period_filter), all_records[-1])
        else:
            target_record = all_records[-1]

        # Calculate MoM growth based on previous period
        mom_growth = 0.0
        target_idx = all_records.index(target_record)
        if target_idx > 0:
            prev_record = all_records[target_idx - 1]
            if prev_record.revenue > 0:
                mom_growth = ((target_record.revenue - prev_record.revenue) / prev_record.revenue) * 100

        # Totals across all periods
        total_rev = sum(r.revenue for r in all_records)
        total_exp = sum(r.expenses for r in all_records)
        total_profit = total_rev - total_exp
        overall_margin = (total_profit / total_rev * 100) if total_rev > 0 else 0.0

        # Active month specific KPIs
        active_rev = target_record.revenue
        active_exp = target_record.expenses
        active_profit = target_record.profit
        active_margin = (active_profit / active_rev * 100) if active_rev > 0 else 0.0

        # Best selling product analysis from detailed sales table
        best_product_info = BIEngine.get_best_selling_products(user_id, limit=1)
        top_product = best_product_info[0] if best_product_info else {'product_name': 'N/A', 'total_revenue': 0.0}

        return {
            'total_revenue': round(total_rev, 2),
            'total_expenses': round(total_exp, 2),
            'total_profit': round(total_profit, 2),
            'overall_margin_pct': round(overall_margin, 2),
            # Benchmark current period metrics
            'active_period': target_record.period_date,
            'revenue': round(active_rev, 2),
            'expenses': round(active_exp, 2),
            'profit': round(active_profit, 2),
            'profit_margin_pct': round(active_margin, 2),
            'customers_count': target_record.customers_count,
            'products_sold': target_record.products_sold,
            'mom_growth_pct': round(mom_growth, 2),
            'best_selling_product': top_product['product_name'],
            'best_selling_revenue': round(top_product['total_revenue'], 2)
        }

    @staticmethod
    def get_monthly_trends(user_id):
        """Returns ordered monthly arrays for charting Revenue, Expenses, and Profit."""
        records = BusinessRecord.query.filter_by(user_id=user_id).order_by(BusinessRecord.period_date.asc()).all()
        periods = []
        revenues = []
        expenses = []
        profits = []
        margins = []

        for r in records:
            periods.append(r.period_date)
            revenues.append(round(r.revenue, 2))
            expenses.append(round(r.expenses, 2))
            profits.append(round(r.profit, 2))
            m = (r.profit / r.revenue * 100) if r.revenue > 0 else 0.0
            margins.append(round(m, 2))

        return {
            'periods': periods,
            'revenues': revenues,
            'expenses': expenses,
            'profits': profits,
            'margins': margins
        }

    @staticmethod
    def get_expense_breakdown(user_id):
        """Aggregates expenses by category."""
        expenses = Expense.query.filter_by(user_id=user_id).all()
        category_totals = defaultdict(float)

        for exp in expenses:
            category_totals[exp.category] += exp.amount

        categories = list(category_totals.keys())
        amounts = [round(category_totals[c], 2) for c in categories]
        total_sum = sum(amounts)
        percentages = [round((amt / total_sum * 100), 1) if total_sum > 0 else 0.0 for amt in amounts]

        return {
            'categories': categories,
            'amounts': amounts,
            'percentages': percentages,
            'total_expense': round(total_sum, 2)
        }

    @staticmethod
    def get_best_selling_products(user_id, limit=5):
        """Ranks products by total revenue and unit sales."""
        sales = Sale.query.filter_by(user_id=user_id).all()
        prod_stats = defaultdict(lambda: {'units': 0, 'revenue': 0.0, 'category': ''})

        for s in sales:
            prod_stats[s.product_name]['units'] += s.units_sold
            prod_stats[s.product_name]['revenue'] += s.total_amount
            prod_stats[s.product_name]['category'] = s.category

        # Sort descending by total revenue
        sorted_prods = sorted(prod_stats.items(), key=lambda x: x[1]['revenue'], reverse=True)

        results = []
        for name, data in sorted_prods[:limit]:
            results.append({
                'product_name': name,
                'category': data['category'],
                'units_sold': data['units'],
                'total_revenue': round(data['revenue'], 2)
            })

        return results

    @staticmethod
    def get_category_sales(user_id):
        """Returns revenue breakdown by sales category."""
        sales = Sale.query.filter_by(user_id=user_id).all()
        cat_totals = defaultdict(float)

        for s in sales:
            cat_totals[s.category] += s.total_amount

        categories = list(cat_totals.keys())
        totals = [round(cat_totals[c], 2) for c in categories]

        return {
            'categories': categories,
            'totals': totals
        }
