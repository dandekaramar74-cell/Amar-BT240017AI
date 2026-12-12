/**
 * Chart.js Visualizations for Executive Dashboard & ML Predictions
 */
const NexusCharts = {
    revenueChartInstance: null,
    expenseChartInstance: null,
    productsChartInstance: null,
    predictionChartInstance: null,

    initDashboardCharts: async function() {
        try {
            // Fetch required data from APIs concurrently
            const [trendsRes, expenseRes, productsRes] = await Promise.all([
                fetch('/api/trends'),
                fetch('/api/expenses/breakdown'),
                fetch('/api/products/best-sellers')
            ]);

            const trendsData = await trendsRes.json();
            const expenseData = await expenseRes.json();
            const productsData = await productsRes.json();

            NexusCharts.renderTrendsChart(trendsData);
            NexusCharts.renderExpenseChart(expenseData);
            NexusCharts.renderProductsChart(productsData);
        } catch (e) {
            console.error('Error initializing dashboard charts:', e);
        }
    },

    renderTrendsChart: function(data) {
        const ctx = document.getElementById('revenueTrendChart');
        if (!ctx) return;

        if (this.revenueChartInstance) this.revenueChartInstance.destroy();

        this.revenueChartInstance = new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.periods,
                datasets: [
                    {
                        label: 'Sales Revenue',
                        data: data.revenues,
                        borderColor: '#6366f1',
                        backgroundColor: 'rgba(99, 102, 241, 0.1)',
                        fill: true,
                        tension: 0.3,
                        pointBackgroundColor: '#6366f1',
                        pointBorderColor: '#ffffff',
                        pointHoverRadius: 6,
                        borderWidth: 2.5
                    },
                    {
                        label: 'Operating Expenses',
                        data: data.expenses,
                        borderColor: '#f59e0b',
                        backgroundColor: 'rgba(245, 158, 11, 0.05)',
                        fill: true,
                        tension: 0.3,
                        pointBackgroundColor: '#f59e0b',
                        pointBorderColor: '#ffffff',
                        pointHoverRadius: 5,
                        borderWidth: 2
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        backgroundColor: '#0f172a',
                        titleColor: '#e2e8f0',
                        bodyColor: '#e2e8f0',
                        borderColor: '#334155',
                        borderWidth: 1,
                        callbacks: {
                            label: function(ctx) {
                                return ` ${ctx.dataset.label}: ₹${Number(ctx.parsed.y).toLocaleString('en-IN')}`;
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        grid: { color: 'rgba(51, 65, 85, 0.25)' },
                        ticks: { color: '#94a3b8', font: { family: 'Inter', size: 11 } }
                    },
                    y: {
                        grid: { color: 'rgba(51, 65, 85, 0.25)' },
                        ticks: {
                            color: '#94a3b8',
                            font: { family: 'Inter', size: 11 },
                            callback: function(val) {
                                return '₹' + (val >= 1000 ? (val / 1000).toFixed(0) + 'k' : val);
                            }
                        }
                    }
                }
            }
        });
    },

    renderExpenseChart: function(data) {
        const ctx = document.getElementById('expenseCategoryChart');
        if (!ctx) return;

        if (this.expenseChartInstance) this.expenseChartInstance.destroy();

        const colors = ['#6366f1', '#ec4899', '#f59e0b', '#10b981', '#3b82f6', '#8b5cf6'];

        this.expenseChartInstance = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: data.categories,
                datasets: [{
                    data: data.amounts,
                    backgroundColor: colors.slice(0, data.categories.length),
                    borderColor: '#0f172a',
                    borderWidth: 2,
                    hoverOffset: 4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                cutout: '70%',
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        backgroundColor: '#0f172a',
                        titleColor: '#e2e8f0',
                        bodyColor: '#e2e8f0',
                        borderColor: '#334155',
                        borderWidth: 1,
                        callbacks: {
                            label: function(ctx) {
                                const val = ctx.parsed;
                                return ` ${ctx.label}: ₹${Number(val).toLocaleString('en-IN')} (${data.percentages[ctx.dataIndex]}%)`;
                            }
                        }
                    }
                }
            }
        });

        // Populate legend element
        const legendEl = document.getElementById('expenseCategoryLegend');
        if (legendEl && data.categories.length > 0) {
            legendEl.innerHTML = data.categories.map((cat, idx) => `
                <div class="flex items-center justify-between text-slate-300">
                    <span class="flex items-center gap-1.5 truncate">
                        <span class="w-2.5 h-2.5 rounded-full shrink-0" style="background-color: ${colors[idx % colors.length]}"></span>
                        <span class="truncate">${cat}</span>
                    </span>
                    <span class="font-mono text-slate-400 font-medium">₹${Number(data.amounts[idx]).toLocaleString('en-IN')} (${data.percentages[idx]}%)</span>
                </div>
            `).join('');
        }
    },

    renderProductsChart: function(data) {
        const ctx = document.getElementById('productsBarChart');
        if (!ctx) return;

        if (this.productsChartInstance) this.productsChartInstance.destroy();

        const names = data.map(p => p.product_name);
        const revenues = data.map(p => p.total_revenue);

        this.productsChartInstance = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: names,
                datasets: [{
                    label: 'Total Revenue (₹)',
                    data: revenues,
                    backgroundColor: 'rgba(99, 102, 241, 0.75)',
                    hoverBackgroundColor: '#6366f1',
                    borderRadius: 8,
                    borderSkipped: false
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                indexAxis: 'y',
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        backgroundColor: '#0f172a',
                        borderColor: '#334155',
                        borderWidth: 1,
                        callbacks: {
                            label: function(ctx) {
                                return ` Revenue: ₹${Number(ctx.parsed.x).toLocaleString('en-IN')}`;
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        grid: { color: 'rgba(51, 65, 85, 0.25)' },
                        ticks: {
                            color: '#94a3b8',
                            font: { family: 'Inter', size: 11 },
                            callback: function(val) {
                                return '₹' + (val >= 1000 ? (val / 1000).toFixed(0) + 'k' : val);
                            }
                        }
                    },
                    y: {
                        grid: { display: false },
                        ticks: { color: '#cbd5e1', font: { family: 'Inter', size: 11 } }
                    }
                }
            }
        });
    },

    initPredictionCharts: async function(horizon = 3) {
        const ctx = document.getElementById('predictionChart');
        if (!ctx) return;

        try {
            const [trendsRes, predRes] = await Promise.all([
                fetch('/api/trends'),
                fetch(`/api/predictions/sales?horizon=${horizon}`)
            ]);

            const trendsData = await trendsRes.json();
            const predData = await predRes.json();

            const histPeriods = trendsData.periods;
            const histRevs = trendsData.revenues;
            const futurePoints = predData.forecast_points || [];

            // Combine labels
            const allLabels = [...histPeriods, ...futurePoints.map(p => p.period)];
            
            // Historical actuals series (padded with null for future)
            const actualsSeries = [...histRevs, ...futurePoints.map(() => null)];

            // Fitted OLS curve spanning both historical and future
            const fittedHistorical = predData.historical_fitted || [];
            const futureForecasts = futurePoints.map(p => p.predicted_revenue);
            const continuousTrendSeries = [...fittedHistorical, ...futureForecasts];

            // Projected milestone points (null for historical, with points on forecast)
            const forecastSeries = histPeriods.map(() => null);
            futurePoints.forEach(p => forecastSeries.push(p.predicted_revenue));

            if (this.predictionChartInstance) this.predictionChartInstance.destroy();

            this.predictionChartInstance = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: allLabels,
                    datasets: [
                        {
                            label: 'Actual Revenue',
                            data: actualsSeries,
                            borderColor: '#6366f1',
                            backgroundColor: 'rgba(99, 102, 241, 0.1)',
                            pointBackgroundColor: '#6366f1',
                            pointRadius: 5,
                            borderWidth: 2.5
                        },
                        {
                            label: 'Fitted OLS Trend & Trajectory',
                            data: continuousTrendSeries,
                            borderColor: '#a855f7',
                            borderDash: [5, 5],
                            pointRadius: 0,
                            borderWidth: 2
                        },
                        {
                            label: 'ML Forecast Milestones',
                            data: forecastSeries,
                            borderColor: '#10b981',
                            pointBackgroundColor: '#10b981',
                            pointBorderColor: '#ffffff',
                            pointRadius: 6,
                            borderWidth: 2.5
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: false },
                        tooltip: {
                            backgroundColor: '#0f172a',
                            borderColor: '#334155',
                            borderWidth: 1,
                            callbacks: {
                                label: function(ctx) {
                                    if (ctx.parsed.y === null) return '';
                                    return ` ${ctx.dataset.label}: ₹${Number(ctx.parsed.y).toLocaleString('en-IN')}`;
                                }
                            }
                        }
                    },
                    scales: {
                        x: {
                            grid: { color: 'rgba(51, 65, 85, 0.25)' },
                            ticks: { color: '#94a3b8', font: { family: 'Inter', size: 11 } }
                        },
                        y: {
                            grid: { color: 'rgba(51, 65, 85, 0.25)' },
                            ticks: {
                                color: '#94a3b8',
                                font: { family: 'Inter', size: 11 },
                                callback: function(val) {
                                    return '₹' + (val >= 1000 ? (val / 1000).toFixed(0) + 'k' : val);
                                }
                            }
                        }
                    }
                }
            });
        } catch (e) {
            console.error('Error initializing prediction charts:', e);
        }
    }
};
