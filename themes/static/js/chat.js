// Chat panel. Answers are inserted as text, never as HTML.
(() => {
  const el = (id) => document.getElementById(id);
  const panel = el('chat');
  const openButton = el('chat-open');
  const log = el('chat-log');
  const suggestions = el('chat-suggestions');
  const form = el('chat-form');
  const input = el('chat-question');
  const clearButton = el('chat-clear');
  const submit = form.querySelector('button');
  let loaded = false;
  let busy = false;

  const scrollToEnd = () => { log.scrollTop = log.scrollHeight; };

  function addBubble(kind, text, sources = []) {
    const bubble = document.createElement('div');
    bubble.className = `bubble ${kind}`;
    const body = document.createElement('p');
    body.textContent = text;
    bubble.append(body);
    if (sources.length) {
      const list = document.createElement('p');
      list.className = 'bubble-sources';
      list.append(sources.length === 1 ? 'Source: ' : 'Sources: ');
      sources.forEach((source, index) => {
        const link = document.createElement('a');
        link.href = source.url;
        link.textContent = source.title;
        if (index) list.append(', ');
        list.append(link);
      });
      bubble.append(list);
    }
    log.append(bubble);
    scrollToEnd();
    return bubble;
  }

  function updateControls() {
    const empty = !log.childElementCount;
    suggestions.hidden = !empty;
    clearButton.hidden = empty;
  }

  async function request(url, options) {
    const response = await fetch(url, { credentials: 'same-origin', ...options });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.error || '');
    return data;
  }

  async function open() {
    panel.hidden = false;
    openButton.hidden = true;
    openButton.setAttribute('aria-expanded', 'true');
    input.focus();
    if (loaded) return;
    loaded = true;
    try {
      const { messages } = await request(panel.dataset.url);
      // Skip if the visitor already asked something while this was loading.
      if (!log.childElementCount) {
        messages.forEach((message) => {
          addBubble('from-visitor', message.question);
          addBubble('from-site', message.answer, message.sources);
        });
      }
    } catch (error) { /* the conversation simply starts empty */ }
    updateControls();
  }

  function close() {
    panel.hidden = true;
    openButton.hidden = false;
    openButton.setAttribute('aria-expanded', 'false');
    openButton.focus();
  }

  async function ask(question) {
    if (busy || !question.trim()) return;
    busy = true;
    submit.disabled = true;
    const body = new FormData(form);
    body.set('question', question);
    addBubble('from-visitor', question);
    input.value = '';
    updateControls();
    const waiting = addBubble('from-site waiting', 'Looking through the site');
    try {
      const message = await request(panel.dataset.url, { method: 'POST', body });
      waiting.remove();
      addBubble('from-site', message.answer, message.sources);
    } catch (error) {
      waiting.remove();
      addBubble('from-site error', error.message || "That didn't go through. Check your connection and ask again.");
      input.value = question;
    }
    busy = false;
    submit.disabled = false;
    input.focus();
  }

  openButton.addEventListener('click', open);
  el('chat-close').addEventListener('click', close);
  panel.addEventListener('keydown', (event) => { if (event.key === 'Escape') close(); });
  form.addEventListener('submit', (event) => { event.preventDefault(); ask(input.value); });
  suggestions.addEventListener('click', (event) => {
    if (event.target.matches('button')) ask(event.target.textContent);
  });
  clearButton.addEventListener('click', async () => {
    try {
      await request(panel.dataset.clearUrl, { method: 'POST', body: new FormData(form) });
      log.replaceChildren();
      updateControls();
    } catch (error) {
      addBubble('from-site error', "The conversation couldn't be cleared. Try again.");
    }
    input.focus();
  });

  openButton.hidden = false;
})();
