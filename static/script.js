document.addEventListener('DOMContentLoaded', function () {
    const inputs = document.querySelectorAll('input');
    inputs.forEach((item) => {
        item.addEventListener('focus', () => item.classList.add('shadow-sm'));
        item.addEventListener('blur', () => item.classList.remove('shadow-sm'));
    });

    const forms = document.querySelectorAll('form');
    forms.forEach((form) => {
        form.addEventListener('submit', () => {
            const submitButton = form.querySelector('button[type="submit"]');
            if (submitButton) {
                submitButton.disabled = true;
                submitButton.innerText = 'Processing…';
            }
        });
    });
});
