// Asks "are you sure?" for forms that have data-confirm,
// and shows a loading state on forms that have data-loading.
document.addEventListener('submit', (event) => {
  const form = event.target;
  if (form.dataset.confirm && !confirm(form.dataset.confirm)) {
    event.preventDefault();
    return;
  }
  if ('loading' in form.dataset) {
    const button = form.querySelector('button');
    button.disabled = true;
    button.textContent = 'Please wait…';
  }
});

// Coming back with the Back button: reload so no button stays disabled.
window.addEventListener('pageshow', (event) => {
  if (event.persisted) location.reload();
});
