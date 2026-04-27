document.addEventListener('DOMContentLoaded', () => {
    // Navigation Logic
    const navBtns = document.querySelectorAll('.nav-btn');
    const sections = document.querySelectorAll('main > section');

    navBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            navBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            const targetId = btn.getAttribute('data-target');
            sections.forEach(sec => {
                if(sec.id === targetId) {
                    sec.classList.remove('hidden-section');
                    sec.classList.add('active-section');
                    
                    if(targetId === 'records-section') fetchRecords();
                    if(targetId === 'bank-section') {
                        fetchMetrics();
                        fetchQueue();
                    }
                } else {
                    sec.classList.add('hidden-section');
                    sec.classList.remove('active-section');
                }
            });
        });
    });

    // Predict Form Logic
    const form = document.getElementById('predict-form');
    const submitBtnSpan = form.querySelector('button span');
    const spinner = document.getElementById('form-spinner');
    const resultCard = document.getElementById('result-card');
    const riskBadge = document.getElementById('risk-badge');
    const keyFactorsList = document.getElementById('key-factors-list');

    if(form) {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            submitBtnSpan.textContent = 'Analyzing...';
            spinner.classList.remove('hidden');
            resultCard.classList.add('hidden');

            const payload = {
                crop_type: document.getElementById('crop_type').value,
                rainfall: parseInt(document.getElementById('rainfall').value),
                land_size: parseFloat(document.getElementById('land_size').value),
                loan_amount: parseInt(document.getElementById('loan_amount').value),
                market_trend: parseInt(document.getElementById('market_trend').value)
            };

            try {
                const response = await fetch('/api/predict', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(payload)
                });
                if (!response.ok) throw new Error('API Error');
                const data = await response.json();
                showResult(data.prediction, data.key_factors);
            } catch (error) {
                console.error(error);
                alert('Failed to get prediction.');
            } finally {
                submitBtnSpan.textContent = 'Analyze Risk';
                spinner.classList.add('hidden');
            }
        });
    }

    document.getElementById('reset-btn')?.addEventListener('click', () => {
        resultCard.classList.add('hidden');
        form.reset();
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });

    // Refresh Buttons
    document.querySelectorAll('.refresh-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const target = e.currentTarget.getAttribute('data-target');
            if (target === 'records') fetchRecords();
            if (target === 'bank') { fetchMetrics(); fetchQueue(); }
        });
    });

    // Filtering for Records
    const searchFilter = document.getElementById('search-filter');
    const statusFilter = document.getElementById('status-filter');
    
    if(searchFilter) searchFilter.addEventListener('input', applyFilters);
    if(statusFilter) statusFilter.addEventListener('change', applyFilters);

    let allRecords = [];

    function showResult(prediction, factors) {
        riskBadge.textContent = prediction + ' Risk';
        riskBadge.className = 'risk-badge risk-' + prediction;
        keyFactorsList.innerHTML = '';
        factors.forEach(f => {
            const li = document.createElement('li');
            li.textContent = f;
            keyFactorsList.appendChild(li);
        });
        resultCard.classList.remove('hidden');
        resultCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }

    async function fetchRecords() {
        const tbody = document.getElementById('records-body');
        tbody.innerHTML = '<tr><td colspan="7" style="text-align:center;">Loading...</td></tr>';
        try {
            const response = await fetch('/api/records');
            if (!response.ok) throw new Error('Failed to fetch');
            allRecords = await response.json();
            applyFilters();
        } catch (error) {
            console.error(error);
            tbody.innerHTML = '<tr><td colspan="7" style="text-align:center;color:var(--risk-high);">Failed to load records.</td></tr>';
        }
    }

    function applyFilters() {
        const tbody = document.getElementById('records-body');
        const searchTerm = searchFilter.value.toLowerCase();
        const statusTerm = statusFilter.value;

        const filtered = allRecords.filter(r => {
            const matchSearch = r.crop_type.toLowerCase().includes(searchTerm);
            const matchStatus = statusTerm === "" || r.status === statusTerm;
            return matchSearch && matchStatus;
        });

        tbody.innerHTML = '';
        if(filtered.length === 0) {
            tbody.innerHTML = '<tr><td colspan="7" style="text-align:center;">No records found.</td></tr>';
            return;
        }

        filtered.forEach(r => {
            const tr = document.createElement('tr');
            const date = new Date(r.timestamp).toLocaleString();
            tr.innerHTML = `
                <td>${date}</td>
                <td>${r.crop_type}</td>
                <td>${r.rainfall}mm</td>
                <td>${r.land_size}</td>
                <td>₹${r.loan_amount.toLocaleString('en-IN')}</td>
                <td><span class="badge-sm risk-${r.risk_category}">${r.risk_category}</span></td>
                <td><span class="badge-sm status-${r.status}">${r.status}</span></td>
            `;
            tbody.appendChild(tr);
        });
    }

    // Bank Dashboard Functions
    async function fetchMetrics() {
        try {
            const response = await fetch('/api/metrics');
            const data = await response.json();
            document.getElementById('metric-total').textContent = data.total_applications;
            document.getElementById('metric-pending').textContent = data.pending_reviews;
            document.getElementById('metric-high').textContent = data.high_risk_applications;
            document.getElementById('metric-approved').textContent = data.approved_applications;
        } catch(e) { console.error("Metrics error:", e); }
    }

    async function fetchQueue() {
        const tbody = document.getElementById('queue-body');
        tbody.innerHTML = '<tr><td colspan="5" style="text-align:center;">Loading...</td></tr>';
        try {
            const response = await fetch('/api/records');
            const records = await response.json();
            const pending = records.filter(r => r.status === 'Pending');
            
            tbody.innerHTML = '';
            if(pending.length === 0) {
                tbody.innerHTML = '<tr><td colspan="5" style="text-align:center;">No pending applications!</td></tr>';
                return;
            }

            pending.forEach(r => {
                const tr = document.createElement('tr');
                const date = new Date(r.timestamp).toLocaleDateString();
                tr.innerHTML = `
                    <td>${date}</td>
                    <td>${r.crop_type} (Size: ${r.land_size})</td>
                    <td>₹${r.loan_amount.toLocaleString('en-IN')}</td>
                    <td><span class="badge-sm risk-${r.risk_category}">${r.risk_category}</span></td>
                    <td class="action-btns">
                        <button class="btn-approve" onclick="updateStatus(${r.id}, 'Approved')">Approve</button>
                        <button class="btn-hold" onclick="updateStatus(${r.id}, 'Hold')">Hold</button>
                        <button class="btn-reject" onclick="updateStatus(${r.id}, 'Rejected')">Reject</button>
                    </td>
                `;
                tbody.appendChild(tr);
            });
        } catch(e) { console.error("Queue error:", e); }
    }

    window.updateStatus = async function(id, status) {
        try {
            const res = await fetch(`/api/records/${id}/status`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ status })
            });
            if(res.ok) {
                fetchMetrics();
                fetchQueue();
            } else {
                alert("Failed to update status");
            }
        } catch(e) { console.error("Update error:", e); }
    }
});
