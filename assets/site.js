const filters = document.querySelector('.filters');
if (filters) {
  const buttons = [...filters.querySelectorAll('button[data-filter]')];
  const years = [...document.querySelectorAll('[data-year]')];
  const noMatches = document.querySelector('[data-no-matches]');
  filters.hidden = false;

  filters.addEventListener('click', (event) => {
    const active = event.target.closest('button[data-filter]');
    if (!active) return;

    buttons.forEach((button) => button.setAttribute('aria-pressed', String(button === active)));
    let visibleCount = 0;
    for (const year of years) {
      const papers = [...year.querySelectorAll('[data-paper]')];
      for (const paper of papers) {
        const topics = paper.dataset.topics.split(' ');
        paper.hidden = Boolean(active.dataset.filter) && !topics.includes(active.dataset.filter);
        if (!paper.hidden) visibleCount++;
      }
      year.hidden = papers.every((paper) => paper.hidden);
    }
    noMatches.hidden = visibleCount > 0;
  });
}

for (const button of document.querySelectorAll('[data-copy]')) {
  if (!navigator.clipboard) {
    button.hidden = true;
    continue;
  }
  const originalLabel = button.textContent;
  button.addEventListener('click', async () => {
    const code = button.closest('details').querySelector('code');
    try {
      await navigator.clipboard.writeText(code.textContent);
      button.textContent = button.dataset.done;
      window.setTimeout(() => { button.textContent = originalLabel; }, 1600);
    } catch {
      const selection = window.getSelection();
      const range = document.createRange();
      range.selectNodeContents(code);
      selection.removeAllRanges();
      selection.addRange(range);
    }
  });
}
