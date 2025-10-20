document.addEventListener('DOMContentLoaded', function () {
  const modal = document.getElementById('confirmModal');
  const modalMessage = document.getElementById('confirmMessage');
  const modalCancel = document.getElementById('modalCancel');
  const modalConfirm = document.getElementById('modalConfirm');
  let activeForm = null;

  function openModal(message, form) {
    modalMessage.textContent = message || 'Tem certeza que deseja realizar esta ação?';
    modal.setAttribute('aria-hidden', 'false');
    modal.classList.add('open');
    activeForm = form;
  }

  function closeModal() {
    modal.setAttribute('aria-hidden', 'true');
    modal.classList.remove('open');
    activeForm = null;
  }

  modalCancel.addEventListener('click', closeModal);
  modal.addEventListener('click', function(e){
    if(e.target === modal) closeModal();
  });

  modalConfirm.addEventListener('click', function () {
    if (activeForm) {
      activeForm.submit();
      closeModal();
    }
  });

  // Attach to buttons with data-confirm attribute
  document.querySelectorAll('button[data-confirm]').forEach(function(btn){
    btn.addEventListener('click', function(e){
      e.preventDefault();
      const msg = btn.getAttribute('data-confirm') || 'Tem certeza?';
      const formSelector = btn.getAttribute('data-target');
      let form = null;
      if (formSelector) {
        form = document.querySelector(formSelector);
      } else {
        // try parent form
        form = btn.closest('form');
      }
      if (!form) return console.warn('Formulário alvo não encontrado para confirmação.');
      openModal(msg, form);
    });
  });
});