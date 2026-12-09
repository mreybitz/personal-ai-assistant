(() => {
  const button = document.querySelector('.grinch-expand-input');
  const composer = button?.closest('.st-key-grinch-composer');
  if (!composer) return;

  const input = () => composer.querySelector('[data-testid="stChatInput"] textarea');
  const refreshButton = () => {
    const toggle = composer.querySelector('.grinch-expand-input');
    const textarea = input();
    if (!toggle) return;
    const expanded = composer.dataset.grinchExpanded === 'true';
    const label = expanded ? 'Collapse code editor' : 'Expand code editor';
    toggle.setAttribute('aria-expanded', String(expanded));
    toggle.setAttribute('aria-label', label);
    toggle.title = expanded ? `${label} (Esc)` : label;
    if (textarea) {
      if (!textarea.id) textarea.id = 'grinch-question-editor';
      toggle.setAttribute('aria-controls', textarea.id);
    }
  };
  const expand = (expanded, focus = true) => {
    composer.dataset.grinchExpanded = String(expanded);
    refreshButton();
    // The same React-controlled textarea stays mounted. Its value is never copied.
    if (focus) input()?.focus({preventScroll: true});
  };

  refreshButton();
  if (composer.dataset.grinchExpandBound) return;
  composer.dataset.grinchExpandBound = 'true';

  // Delegate to the composer so replacement buttons after reruns also work.
  composer.addEventListener('click', event => {
    if (event.target.closest('.grinch-expand-input')) {
      expand(composer.dataset.grinchExpanded !== 'true');
    } else if (event.target.closest('[data-testid="stChatInputSubmitButton"]:not(:disabled)')) {
      expand(false, false);
    }
  });
  composer.addEventListener('keydown', event => {
    if (composer.dataset.grinchExpanded !== 'true') return;
    if (event.key === 'Escape') {
      event.preventDefault();
      event.stopPropagation();
      expand(false);
    } else if (event.target === input() && event.key === 'Enter'
               && !event.shiftKey && !event.isComposing) {
      // Keep Streamlit's normal Enter-to-send and Shift+Enter-to-newline behavior.
      expand(false, false);
    }
  });
})();
