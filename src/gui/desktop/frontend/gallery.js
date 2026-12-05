// Existing results and newly completed measurements share the same gallery.
function filterResults() {
  const query = document.querySelector('#results-search').value.trim().toLowerCase();
  const cards = [...document.querySelectorAll('#results-gallery .result-session')];
  let matches = 0;
  cards.forEach(card => {
    card.hidden = !card.dataset.name.includes(query);
    if (!card.hidden) matches++;
  });
  document.querySelectorAll('#results-gallery .result-day').forEach(group => {
    group.hidden = ![...group.querySelectorAll('.result-session')].some(card => !card.hidden);
  });
  document.querySelector('#results-matches').textContent = query ? `${matches} of ${cards.length} result sets` : '';
}

document.querySelector('#results-search').addEventListener('input', filterResults);

async function loadResultPreview(image) {
  const paths = [image.dataset.path, image.dataset.fallbackPath]
    .filter((path, index, all) => path && all.indexOf(path) === index);
  let lastError = 'image could not be decoded';
  for (const path of paths) {
    try {
      const source = image.dataset.previewUrl || (typeof window.pywebview.api.result_preview_url === 'function'
        ? await window.pywebview.api.result_preview_url(path)
        : await window.pywebview.api.result_preview(path));
      const loaded = await new Promise(resolve => {
        image.onload = () => resolve(true);
        image.onerror = () => resolve(false);
        image.src = source;
      });
      if (loaded) {
        image.hidden = false;
        image.closest('.preview-frame').classList.remove('is-loading');
        return;
      }
      lastError = 'image could not be decoded';
      if (typeof window.pywebview.api.result_preview_url === 'function') {
        const source = await window.pywebview.api.result_preview(path);
        const loadedFallback = await new Promise(resolve => {
          image.onload = () => resolve(true);
          image.onerror = () => resolve(false);
          image.src = source;
        });
        if (loadedFallback) {
          image.hidden = false;
          image.closest('.preview-frame').classList.remove('is-loading');
          return;
        }
      }
    } catch (error) {
      lastError = error.message || String(error);
    }
  }
  image.alt += ` (preview unavailable: ${lastError})`;
  const frame = image.closest('.preview-frame');
  frame.classList.remove('is-loading');
  frame.classList.add('is-error');
  frame.querySelector('.preview-state').textContent = `Preview unavailable: ${lastError}`;
}

const resultsPreviewObserver = new IntersectionObserver(entries => {
  for (const entry of entries) {
    if (!entry.isIntersecting) continue;
    const frame = entry.target;
    const image = frame.querySelector('img');
    resultsPreviewObserver.unobserve(frame);
    loadResultPreview(image);
  }
}, {rootMargin: '400px'});

function resultCardVersion(session) {
  return JSON.stringify([session.modified, session.plots.map(plot => [plot.preview, plot.preview_url, plot.path])]);
}

function createResultCard(session, expanded = false) {
  const sessionId = session.id || session.name;
  const card = document.createElement('details');
  card.className = 'result-session';
  card.dataset.sessionName = sessionId;
  card.dataset.version = resultCardVersion(session);
  card.open = expanded;
  card.dataset.name = `${session.name} ${session.date}`.toLowerCase();
  const title = document.createElement('summary');
  title.title = session.name;
  const sessionLabel = session.name.split('/').filter(Boolean).at(-1);
  title.append(
    comparisonCheckbox(sessionId),
    document.createTextNode(session.name === '.' ? 'results' : sessionLabel),
  );
  const plots = document.createElement('div');
  plots.className = 'result-plots';
  for (const plot of session.plots) {
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'result-preview';
    button.title = `Open ${plot.path}`;
    const image = document.createElement('img');
    image.dataset.path = plot.preview;
    image.dataset.fallbackPath = plot.path;
    image.dataset.previewUrl = plot.preview_url || '';
    image.alt = `${session.name}: ${plot.label}`;
    image.hidden = true;
    const frame = document.createElement('span');
    frame.className = 'preview-frame is-loading';
    const spinner = document.createElement('span');
    spinner.className = 'preview-spinner';
    spinner.setAttribute('aria-hidden', 'true');
    const loading = document.createElement('span');
    loading.className = 'preview-state';
    loading.textContent = 'Loading preview…';
    frame.append(image, spinner, loading);
    resultsPreviewObserver.observe(frame);
    const caption = document.createElement('span');
    caption.textContent = plot.label;
    button.append(frame, caption);
    button.addEventListener('click', async () => {
      try { await window.pywebview.api.open_result(plot.path); }
      catch (error) {
        document.querySelector('#results-note').textContent = `Could not open plot: ${error.message || error}`;
      }
    });
    plots.append(button);
  }
  card.append(title, plots);
  return card;
}

function updateResultsNote() {
  const count = document.querySelectorAll('#results-gallery .result-session').length;
  document.querySelector('#results-note').textContent = demoMode
    ? `${count} result sets · includes repository results and temporary synthetic captures (removed when Demo closes).`
    : count
    ? `${count} result sets · newest first. Click a preview to open the full plot (SVG when available).`
    : 'No English summary plots in results yet.';
}

async function updateResult(sessionPath) {
  if (typeof window.pywebview?.api?.get_result !== 'function') {
    await refreshResults();
    return;
  }
  const session = await window.pywebview.api.get_result(sessionPath);
  const sessionId = session.id || session.name;
  const gallery = document.querySelector('#results-gallery');
  const existing = [...gallery.querySelectorAll('.result-session')]
    .find(card => card.dataset.sessionName === sessionId);
  if (existing?.dataset.version === resultCardVersion(session)) return;
  const expanded = existing?.open || false;
  existing?.querySelectorAll('.preview-frame').forEach(frame => resultsPreviewObserver.unobserve(frame));
  existing?.remove();

  let group = [...gallery.querySelectorAll('.result-day')]
    .find(item => item.dataset.day === session.date);
  if (!group) {
    group = document.createElement('section');
    group.className = 'result-day';
    group.dataset.day = session.date;
    const heading = document.createElement('h3');
    heading.textContent = session.date;
    group.append(heading);
    gallery.prepend(group);
  }
  const card = createResultCard(session, expanded);
  group.insertBefore(card, group.children[1] || null);
  filterResults();
  updateComparisonSelection();
  updateResultsNote();
}

async function refreshResults() {
  if (typeof window.pywebview?.api?.list_results !== 'function') return;
  const note = document.querySelector('#results-note');
  try {
    const sessions = await window.pywebview.api.list_results();
    const expanded = new Set([...document.querySelectorAll('#results-gallery .result-session[open]')]
      .map(card => card.dataset.sessionName));
    const available = new Set(sessions.map(session => session.id || session.name));
    for (const name of comparisonSelection) if (!available.has(name)) comparisonSelection.delete(name);
    resultsPreviewObserver.disconnect();
    const groups = new Map();
    sessions.forEach(session => {
      const sessionId = session.id || session.name;
      if (!groups.has(session.date)) {
        const group = document.createElement('section');
        group.className = 'result-day';
        group.dataset.day = session.date;
        const heading = document.createElement('h3');
        heading.textContent = session.date;
        group.append(heading);
        groups.set(session.date, group);
      }
      const card = document.createElement('details');
      card.className = 'result-session';
      card.dataset.sessionName = sessionId;
      card.dataset.version = resultCardVersion(session);
      card.open = expanded.has(sessionId);
      card.dataset.name = `${session.name} ${session.date}`.toLowerCase();
      const title = document.createElement('summary');
      title.title = session.name;
      const sessionLabel = session.name.split('/').filter(Boolean).at(-1);
      title.append(comparisonCheckbox(sessionId), document.createTextNode(session.name === '.' ? 'results' : sessionLabel));
      const plots = document.createElement('div');
      plots.className = 'result-plots';
      for (const plot of session.plots) {
        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'result-preview';
        button.title = `Open ${plot.path}`;
        const image = document.createElement('img');
        image.dataset.path = plot.preview;
        image.dataset.fallbackPath = plot.path;
        image.dataset.previewUrl = plot.preview_url || '';
        image.alt = `${session.name}: ${plot.label}`;
        image.hidden = true;
        const frame = document.createElement('span');
        frame.className = 'preview-frame is-loading';
        const spinner = document.createElement('span');
        spinner.className = 'preview-spinner';
        spinner.setAttribute('aria-hidden', 'true');
        const loading = document.createElement('span');
        loading.className = 'preview-state';
        loading.textContent = 'Loading preview…';
        frame.append(image, spinner, loading);
        resultsPreviewObserver.observe(frame);
        const caption = document.createElement('span');
        caption.textContent = plot.label;
        button.append(frame, caption);
        button.addEventListener('click', async () => {
          try { await window.pywebview.api.open_result(plot.path); }
          catch (error) { note.textContent = `Could not open plot: ${error.message || error}`; }
        });
        plots.append(button);
      }
      card.append(title, plots);
      groups.get(session.date).append(card);
    });
    document.querySelector('#results-gallery').replaceChildren(...groups.values());
    filterResults();
    updateComparisonSelection();
    note.textContent = demoMode
      ? `${sessions.length} result sets · includes repository results and temporary synthetic captures (removed when Demo closes).`
      : sessions.length
      ? `${sessions.length} result sets · newest first. Click a preview to open the full plot (SVG when available).`
      : 'No English summary plots in results yet.';
  } catch (error) {
    note.textContent = `Could not load results: ${error.message || error}`;
  }
}
