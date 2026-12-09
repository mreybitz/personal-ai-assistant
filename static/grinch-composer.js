(() => {
  const removeLegacyLoadingOption = view => {
    try {
      const url = new URL(view.location.href);
      const options = url.searchParams.getAll('embed_options');
      if (!options.some(value => value.toLowerCase() === 'hide_loading_screen')) return;
      url.searchParams.delete('embed_options');
      options.filter(value => value.toLowerCase() !== 'hide_loading_screen')
        .forEach(value => url.searchParams.append('embed_options', value));
      // Clean up the old loading flag without navigating, clearing drafts, or changing other options.
      view.history.replaceState(view.history.state, '', url.href);
    } catch {
      // A page embedding the app from another origin owns its own URL.
    }
  };
  removeLegacyLoadingOption(window);
  if (window.parent !== window) removeLegacyLoadingOption(window.parent);

  const button = document.querySelector('.grinch-expand-input');
  const composer = button?.closest('.st-key-grinch-composer');
  if (!composer) return;

  const input = () => composer.querySelector('[data-testid="stChatInput"] textarea');
  const scene = composer.closest('.st-key-grinch-scene');
  if (scene && scene.dataset.grinchReady !== 'true' && !scene.dataset.grinchLoading) {
    scene.dataset.grinchLoading = 'true';
    let observer;
    let started = false;
    const reveal = () => {
      // Show the decoded illustration and the laid-out controls in the same paint.
      requestAnimationFrame(() => requestAnimationFrame(() => {
        if (scene.isConnected) scene.dataset.grinchReady = 'true';
        delete scene.dataset.grinchLoading;
      }));
    };
    const prepareScene = () => {
      if (started || !scene.isConnected) {
        observer?.disconnect();
        return;
      }
      const style = getComputedStyle(scene);
      const textarea = input();
      if (style.getPropertyValue('--grinch-ui-styled').trim() !== '1'
          || !textarea || !textarea.getBoundingClientRect().height) return;
      const background = style.backgroundImage.match(/^url\(["']?(.*?)["']?\)$/);
      if (!background) return;
      started = true;
      observer?.disconnect();
      const artwork = new Image();
      artwork.src = background[1];
      artwork.decode().then(reveal, () => {
        // Keep controls usable if an image cannot be decoded.
        console.warn('Coding Grinch artwork could not be decoded.');
        reveal();
      });
    };
    observer = new MutationObserver(prepareScene);
    // Style-only Streamlit HTML can arrive outside the visible scene container.
    observer.observe(document.documentElement, {childList: true, subtree: true, characterData: true});
    prepareScene();
  }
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
