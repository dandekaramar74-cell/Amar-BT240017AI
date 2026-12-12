/**
 * Interactive "What-If" Sensitivity Simulator Controller
 */
const WhatIfSimulator = {
    debounceTimer: null,

    onSliderChange: function() {
        const volume = document.getElementById('slider-volume').value;
        const price = document.getElementById('slider-price').value;
        const expense = document.getElementById('slider-expense').value;

        // Update badge labels
        document.getElementById('label-volume').textContent = (volume > 0 ? '+' : '') + volume + '%';
        document.getElementById('label-price').textContent = (price > 0 ? '+' : '') + price + '%';
        document.getElementById('label-expense').textContent = (expense > 0 ? '+' : '') + expense + '%';

        clearTimeout(this.debounceTimer);
        this.debounceTimer = setTimeout(() => {
            WhatIfSimulator.runSimulation(volume, price, expense);
        }, 100);
    },

    runSimulation: async function(volume, price, expense) {
        try {
            const res = await fetch('/api/decisions/what-if', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    volume_pct: volume,
                    price_pct: price,
                    expense_pct: expense
                })
            });

            const data = await res.json();
            
            // Format currency in Indian Rupees
            const formatINR = (val) => '₹' + Math.round(val).toLocaleString('en-IN');

            document.getElementById('sim-revenue').textContent = formatINR(data.simulated_revenue);
            document.getElementById('sim-expenses').textContent = formatINR(data.simulated_expenses);
            document.getElementById('sim-profit').textContent = formatINR(data.simulated_profit);
            document.getElementById('sim-margin').textContent = data.simulated_margin_pct.toFixed(1) + '%';

            // Profit Delta formatting
            const deltaEl = document.getElementById('sim-delta');
            const sign = data.profit_delta >= 0 ? '+' : '';
            const deltaText = `${sign}${formatINR(data.profit_delta)} (${sign}${data.profit_delta_pct}%)`;

            deltaEl.textContent = deltaText;
            if (data.profit_delta > 0) {
                deltaEl.className = "text-sm font-bold font-mono text-emerald-400";
            } else if (data.profit_delta < 0) {
                deltaEl.className = "text-sm font-bold font-mono text-rose-400";
            } else {
                deltaEl.className = "text-sm font-bold font-mono text-slate-300";
            }

        } catch (e) {
            console.error('Error during simulation:', e);
        }
    },

    resetSliders: function() {
        document.getElementById('slider-volume').value = 0;
        document.getElementById('slider-price').value = 0;
        document.getElementById('slider-expense').value = 0;
        WhatIfSimulator.onSliderChange();
    }
};

// Initial simulation run on load
document.addEventListener('DOMContentLoaded', function() {
    if (document.getElementById('slider-volume')) {
        WhatIfSimulator.onSliderChange();
    }
});
