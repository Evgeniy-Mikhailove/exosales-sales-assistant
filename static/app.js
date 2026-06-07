const form = document.querySelector('#dealForm');
const loadDemoButton = document.querySelector('#loadDemo');
const resultOutput = document.querySelector('#resultOutput');
const copyCrmButton = document.querySelector('#copyCrm');

let lastCrm = '';

loadDemoButton?.addEventListener('click', async () => {
  const response = await fetch('/api/demo');
  const demo = await response.json();
  for (const [key, value] of Object.entries(demo)) {
    const field = form.elements[key];
    if (field) field.value = value;
  }
  resultOutput.className = 'result-output empty-state';
  resultOutput.innerHTML = '<strong>Демо-кейс загружен</strong><p>Нажмите кнопку генерации, чтобы собрать пакет после встречи.</p>';
});

form?.addEventListener('submit', async (event) => {
  event.preventDefault();
  resultOutput.className = 'result-output loading-state';
  resultOutput.textContent = 'Собираю пакет...';

  const payload = Object.fromEntries(new FormData(form).entries());
  const response = await fetch('/api/generate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    resultOutput.className = 'result-output error-state';
    resultOutput.textContent = 'Ошибка генерации. Проверьте ввод и перезапустите сервер.';
    return;
  }

  const result = await response.json();
  lastCrm = result.crm_summary;
  resultOutput.className = 'result-output';
  resultOutput.innerHTML = renderResult(result);
});

copyCrmButton?.addEventListener('click', async () => {
  if (!lastCrm) return;
  await navigator.clipboard?.writeText(lastCrm);
  copyCrmButton.textContent = 'Скопировано';
  window.setTimeout(() => {
    copyCrmButton.textContent = 'Копировать CRM';
  }, 1400);
});

function renderResult(result) {
  return `
    <article class="result-card">
      <span>БЛОК 1 - CRM</span>
      <pre>${escapeHtml(result.crm_summary)}</pre>
    </article>
    <article class="result-card">
      <span>БЛОК 2 - FOLLOW-UP</span>
      <pre>${escapeHtml(result.follow_up)}</pre>
    </article>
    <article class="result-card">
      <span>БЛОК 3 - NEXT ACTION</span>
      <pre>${escapeHtml(result.next_action)}</pre>
    </article>
    <article class="result-card">
      <span>Файлы</span>
      <div class="download-grid">
        <a href="/${result.presentation_path}" download>Скачать PPTX</a>
        <a href="/${result.payload_path}" download>Скачать JSON</a>
        <a href="/${result.blocks_path}" download>Скачать TXT</a>
      </div>
    </article>
  `;
}

function escapeHtml(value) {
  return String(value || '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#039;');
}
