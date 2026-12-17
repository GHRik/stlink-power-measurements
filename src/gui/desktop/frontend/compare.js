const comparisonSelection = new Set();
let comparisonGenerating = false;

function comparisonCheckbox(name) {
  const checkbox = document.createElement('input');
  checkbox.type = 'checkbox'; checkbox.className = 'compare-select'; checkbox.checked = comparisonSelection.has(name);
  checkbox.setAttribute('aria-label', `Select ${name} for comparison`);
  checkbox.addEventListener('click', event => event.stopPropagation());
  checkbox.addEventListener('change', () => {
    if (checkbox.checked) comparisonSelection.add(name); else comparisonSelection.delete(name);
    updateComparisonSelection();
  });
  return checkbox;
}

function updateComparisonSelection() {
  const button = document.querySelector('#compare-results');
  button.textContent = `Compare selected (${comparisonSelection.size})`;
  button.disabled = comparisonSelection.size < 2 || comparisonGenerating;
  document.querySelector('#import-comparison').disabled = comparisonGenerating;
}

async function openComparison(importSaved) {
  if (comparisonGenerating) return;
  comparisonGenerating = true;
  updateComparisonSelection();
  const message = document.querySelector('#comparison-status');
  message.classList.add('is-busy');
  message.setAttribute('aria-busy','true');
  message.textContent = importSaved ? 'Opening saved comparison…' : 'Generating comparison from saved samples…';
  try {
    const api = window.pywebview.api;
    const opened = importSaved
      ? await api.import_comparison()
      : await api.compare_results([...comparisonSelection]);
    message.textContent = opened === false ? '' : 'Comparison opened in a separate window.';
  } catch (error) { message.textContent = `Could not compare results: ${error.message || error}`; }
  finally {
    comparisonGenerating = false;
    message.classList.remove('is-busy');
    message.setAttribute('aria-busy','false');
    updateComparisonSelection();
  }
}

document.querySelector('#compare-results').addEventListener('click', () => openComparison(false));
document.querySelector('#import-comparison').addEventListener('click', () => openComparison(true));
