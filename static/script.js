document.addEventListener('DOMContentLoaded', function () {
    // 1. Inputs Focus State Effects
    const inputs = document.querySelectorAll('.form-control');
    inputs.forEach((item) => {
        item.addEventListener('focus', () => {
            const card = item.closest('.card');
            if (card) {
                card.style.borderColor = 'rgba(99, 102, 241, 0.4)';
                card.style.boxShadow = '0 0 25px rgba(99, 102, 241, 0.2)';
            }
        });
        item.addEventListener('blur', () => {
            const card = item.closest('.card');
            if (card) {
                card.style.borderColor = '';
                card.style.boxShadow = '';
            }
        });
    });

    // 2. Submit Button Loading States
    const forms = document.querySelectorAll('form');
    forms.forEach((form) => {
        form.addEventListener('submit', (e) => {
            const submitButton = form.querySelector('button[type="submit"]');
            if (submitButton) {
                const originalText = submitButton.innerHTML;
                submitButton.disabled = true;
                submitButton.innerHTML = `
                    <span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
                    Processing...
                `;
            }
        });
    });

    // 3. Balance visibility toggle
    const balanceAmountEl = document.getElementById('balance-amount');
    const toggleBalanceBtn = document.getElementById('toggle-balance-btn');
    if (balanceAmountEl && toggleBalanceBtn) {
        let isVisible = true;
        const originalValue = balanceAmountEl.innerText;
        
        toggleBalanceBtn.addEventListener('click', function () {
            isVisible = !isVisible;
            if (isVisible) {
                balanceAmountEl.innerText = originalValue;
                toggleBalanceBtn.innerHTML = '👁️ Hide';
            } else {
                balanceAmountEl.innerText = '••••••';
                toggleBalanceBtn.innerHTML = '👁️ Show';
            }
        });
    }

    // 4. Style Transaction Badges dynamically
    const tableRows = document.querySelectorAll('table tbody tr');
    tableRows.forEach(row => {
        const remarksCell = row.cells[2];
        const amountCell = row.cells[3];
        if (remarksCell && amountCell) {
            const text = remarksCell.textContent.toLowerCase();
            const badgeSpan = document.createElement('span');
            badgeSpan.className = 'badge rounded-pill ';
            
            if (text.includes('deposit')) {
                badgeSpan.className += 'badge-deposit';
                badgeSpan.textContent = 'Deposit';
            } else if (text.includes('withdraw')) {
                badgeSpan.className += 'badge-withdraw';
                badgeSpan.textContent = 'Withdrawal';
            } else if (text.includes('transfer')) {
                badgeSpan.className += 'badge-transfer';
                badgeSpan.textContent = 'Transfer';
            } else {
                badgeSpan.className += 'bg-secondary text-white';
                badgeSpan.textContent = 'Other';
            }
            
            remarksCell.innerHTML = '';
            remarksCell.appendChild(document.createTextNode(remarksCell.textContent));
            remarksCell.prepend(badgeSpan);
            badgeSpan.style.marginRight = '8px';
        }
    });

    // 5. Client-Side Transaction Search Feature
    const searchInput = document.getElementById('transaction-search');
    if (searchInput) {
        searchInput.addEventListener('keyup', function () {
            const query = searchInput.value.toLowerCase();
            tableRows.forEach(row => {
                const text = row.textContent.toLowerCase();
                if (text.includes(query)) {
                    row.style.display = '';
                } else {
                    row.style.display = 'none';
                }
            });
        });
    }

    // 6. Interactive Calculator / Preview feature for forms
    const depositInput = document.querySelector('form[action$="deposit"] input[name="amount"]');
    const currentBalanceVal = parseFloat(document.getElementById('raw-balance-val')?.value || '0');
    
    if (depositInput && !isNaN(currentBalanceVal)) {
        const previewEl = document.createElement('div');
        previewEl.className = 'form-text text-secondary mt-2';
        depositInput.parentNode.appendChild(previewEl);
        
        depositInput.addEventListener('input', function() {
            const val = parseFloat(depositInput.value);
            if (!isNaN(val) && val > 0) {
                previewEl.innerHTML = `Estimated Balance: <span class="text-success">₹${(currentBalanceVal + val).toLocaleString()}</span>`;
            } else {
                previewEl.innerHTML = '';
            }
        });
    }

    const withdrawInput = document.querySelector('form[action$="withdraw"] input[name="amount"]');
    if (withdrawInput && !isNaN(currentBalanceVal)) {
        const previewEl = document.createElement('div');
        previewEl.className = 'form-text text-secondary mt-2';
        withdrawInput.parentNode.appendChild(previewEl);
        
        withdrawInput.addEventListener('input', function() {
            const val = parseFloat(withdrawInput.value);
            if (!isNaN(val) && val > 0) {
                if (val > currentBalanceVal) {
                    previewEl.innerHTML = `<span class="text-danger">⚠️ Insufficient funds</span>`;
                } else {
                    previewEl.innerHTML = `Estimated Balance: <span class="text-warning">₹${(currentBalanceVal - val).toLocaleString()}</span>`;
                }
            } else {
                previewEl.innerHTML = '';
            }
        });
    }
});
