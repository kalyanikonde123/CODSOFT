document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('predictionForm');
    const predictBtn = document.getElementById('predictBtn');
    const loader = document.getElementById('loader');
    const salesNumber = document.getElementById('salesNumber');
    
    // Get all input elements
    const tvInput = document.getElementById('tv');
    const radioInput = document.getElementById('radio');
    const newspaperInput = document.getElementById('newspaper');
    
    // Get insight display elements
    const insightTv = document.getElementById('insightTv');
    const insightRadio = document.getElementById('insightRadio');
    const insightNewspaper = document.getElementById('insightNewspaper');
    const insightRoi = document.getElementById('insightRoi');
    const tvImpact = document.getElementById('tvImpact');
    const radioImpact = document.getElementById('radioImpact');
    const newsImpact = document.getElementById('newsImpact');

    // Fetch statistics on load
    fetchStats();

    // Form submission
    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        // Validate inputs
        const tv = parseFloat(tvInput.value);
        const radio = parseFloat(radioInput.value);
        const newspaper = parseFloat(newspaperInput.value);
        
        if (isNaN(tv) || isNaN(radio) || isNaN(newspaper) || tv < 0 || radio < 0 || newspaper < 0) {
            showError('Please enter valid non-negative numbers for all fields.');
            return;
        }
        
        // Show loader
        showLoader(true);
        predictBtn.disabled = true;
        predictBtn.innerHTML = '<i class="fas fa-spinner fa-pulse"></i> Predicting...';
        
        try {
            const response = await fetch('/predict', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ tv, radio, newspaper })
            });
            
            const data = await response.json();
            
            if (data.status === 'error') {
                showError(data.error);
                return;
            }
            
            // Update UI with prediction
            updateResult(data);
            
        } catch (error) {
            showError('Failed to get prediction. Please try again.');
            console.error('Error:', error);
        } finally {
            showLoader(false);
            predictBtn.disabled = false;
            predictBtn.innerHTML = '<i class="fas fa-rocket"></i> Predict Sales Now';
        }
    });

    // Real-time updates on input change
    [tvInput, radioInput, newspaperInput].forEach(input => {
        input.addEventListener('input', function() {
            const tv = parseFloat(tvInput.value) || 0;
            const radio = parseFloat(radioInput.value) || 0;
            const newspaper = parseFloat(newspaperInput.value) || 0;
            
            // Update insight values in real-time
            insightTv.textContent = tv.toFixed(1) + 'K';
            insightRadio.textContent = radio.toFixed(1) + 'K';
            insightNewspaper.textContent = newspaper.toFixed(1) + 'K';
            
            // Update ROI in real-time
            const total = tv + radio + newspaper;
            if (total > 0) {
                const currentSales = parseFloat(salesNumber.textContent) || 0;
                const roi = (currentSales / total * 100);
                insightRoi.textContent = roi.toFixed(1) + '%';
            }
        });
    });

    // Update result function
    function updateResult(data) {
        const prediction = data.prediction;
        const insights = data.insights;
        const inputs = data.inputs;
        const impact = insights.impact_analysis;
        
        // Update main prediction
        salesNumber.textContent = prediction.toFixed(1);
        
        // Update insight values
        insightTv.textContent = inputs.tv.toFixed(1) + 'K';
        insightRadio.textContent = inputs.radio.toFixed(1) + 'K';
        insightNewspaper.textContent = inputs.newspaper.toFixed(1) + 'K';
        insightRoi.textContent = insights.roi.toFixed(1) + '%';
        
        // Update impact labels with colors
        tvImpact.textContent = impact.tv.label;
        tvImpact.style.color = impact.tv.color;
        
        radioImpact.textContent = impact.radio.label;
        radioImpact.style.color = impact.radio.color;
        
        newsImpact.textContent = impact.newspaper.label;
        newsImpact.style.color = impact.newspaper.color;
        
        // Animate result
        animateResult();
    }

    // Animate result function
    function animateResult() {
        const display = document.getElementById('predictionDisplay');
        display.style.transform = 'scale(1.02)';
        setTimeout(() => {
            display.style.transform = 'scale(1)';
        }, 300);
    }

    // Fetch statistics function
    async function fetchStats() {
        try {
            const response = await fetch('/stats');
            const data = await response.json();
            
            if (!data.error) {
                document.getElementById('totalRecords').textContent = data.total_records + '+';
                document.getElementById('avgSales').textContent = '$' + data.avg_sales + 'K';
            }
        } catch (error) {
            console.error('Failed to fetch stats:', error);
        }
    }

    // Show/hide loader
    function showLoader(show) {
        const loader = document.getElementById('loader');
        loader.style.display = show ? 'flex' : 'none';
    }

    // Show error
    function showError(message) {
        alert(message);
    }

    // Reset inputs function
    window.resetInputs = function() {
        tvInput.value = '17.2';
        radioInput.value = '45.9';
        newspaperInput.value = '69.3';
        // Trigger prediction update
        form.dispatchEvent(new Event('submit'));
    };

    // Export result function
    window.exportResult = function() {
        const sales = salesNumber.textContent;
        const tv = insightTv.textContent;
        const radio = insightRadio.textContent;
        const newspaper = insightNewspaper.textContent;
        const roi = insightRoi.textContent;
        
        const report = `
Sales Prediction Report
========================
Predicted Sales: $${sales}K
TV Spend: ${tv}
Radio Spend: ${radio}
Newspaper Spend: ${newspaper}
ROI: ${roi}
Generated: ${new Date().toLocaleString()}
        `;
        
        // Create download
        const blob = new Blob([report], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `sales_prediction_${Date.now()}.txt`;
        a.click();
        URL.revokeObjectURL(url);
    };
});