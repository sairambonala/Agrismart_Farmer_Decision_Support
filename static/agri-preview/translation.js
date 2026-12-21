(() => {
  let language = window.AGRI_DATA?.language || 'en';
  let generation = 0;
  let timer = null;
  let translating = false;
  let activeController = null;
  let retryDelay = 500;
  let pending = [];
  let queued = new WeakSet();
  let queuedAttributes = new WeakMap();
  let retryCounts = new WeakMap();
  const originalText = new WeakMap();
  const originalAttributes = new WeakMap();
  const textNodes = new Set();
  const elements = new Set();
  const ignored = 'script,style,noscript,textarea,.global-translator option,#language-select option,[data-no-translate]';
  const observer = new MutationObserver(records => records.forEach(record => record.addedNodes.forEach(scan)));

  function rememberText(node) {
    if (!originalText.has(node)) {
      originalText.set(node, node.nodeValue);
      textNodes.add(node);
    }
    enqueue({node, value: originalText.get(node)});
  }

  function rememberAttributes(element) {
    if (!(element instanceof Element) || element.closest(ignored)) return;
    let saved = originalAttributes.get(element);
    if (!saved) {
      saved = new Map();
      originalAttributes.set(element, saved);
      elements.add(element);
    }
    for (const name of ['placeholder', 'title', 'aria-label', 'alt']) {
      const value = element.getAttribute(name);
      if (value && !saved.has(name)) saved.set(name, value);
      if (saved.has(name)) enqueue({element, name, value: saved.get(name)});
    }
  }

  function enqueue(item) {
    if (language === 'en' || !item.value?.trim()) return;
    if (item.node) {
      if (queued.has(item.node)) return;
      queued.add(item.node);
    } else {
      let names = queuedAttributes.get(item.element);
      if (!names) {
        names = new Set();
        queuedAttributes.set(item.element, names);
      }
      if (names.has(item.name)) return;
      names.add(item.name);
    }
    pending.push(item);
    schedule();
  }

  function scan(root) {
    if (root.nodeType === Node.TEXT_NODE) {
      const parent = root.parentElement;
      if (parent && !parent.closest(ignored) && root.nodeValue.trim()) rememberText(root);
      return;
    }
    if (!(root instanceof Element || root instanceof Document)) return;
    if (root instanceof Element && root.matches(ignored)) return;
    if (root instanceof Element) rememberAttributes(root);
    const tree = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode(node) {
        const parent = node.parentElement;
        return parent && !parent.closest(ignored) && node.nodeValue.trim()
          ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
      }
    });
    while (tree.nextNode()) rememberText(tree.currentNode);
    if (root.querySelectorAll) root.querySelectorAll('[placeholder],[title],[aria-label],[alt]').forEach(rememberAttributes);
  }

  function schedule() {
    if (language !== 'en' && pending.length && timer === null) timer = setTimeout(flush, 80);
  }

  function retryable(items) {
    const next = [];
    for (const item of items) {
      const target = item.node || item.element;
      if (!target || !(item.node?.isConnected || item.element?.isConnected)) continue;
      let counts = retryCounts.get(target);
      if (!counts) {
        counts = new Map();
        retryCounts.set(target, counts);
      }
      const key = item.name || '';
      const count = (counts.get(key) || 0) + 1;
      counts.set(key, count);
      if (count <= 3) next.push(item);
      else console.warn('AgriSmart left one phrase untranslated after repeated failures.');
    }
    return next;
  }

  async function flush() {
    timer = null;
    if (translating || language === 'en') return;
    translating = true;
    const pass = generation;
    try {
      while (pending.length && pass === generation) {
        const batch = [];
        let chars = 0;
        while (pending.length && batch.length < 60) {
          const item = pending.shift();
          if (item.value.length > 2500) continue;
          if (batch.length && chars + item.value.length > 3500) {
            pending.unshift(item);
            break;
          }
          batch.push(item);
          chars += item.value.length;
        }
        if (!batch.length) continue;
        const controller = new AbortController();
        activeController = controller;
        const requestTimeout = setTimeout(() => controller.abort(), 30000);
        try {
          const response = await fetch('/translate-ui', {
            method: 'POST',
            headers: {'Content-Type': 'application/json', 'X-CSRFToken': document.querySelector('meta[name=csrf-token]').content},
            body: JSON.stringify({texts: batch.map(item => item.value)}),
            signal: controller.signal,
          });
          if (!response.ok) throw new Error(`Translation request returned ${response.status}.`);
          const data = await response.json();
          if (pass !== generation) continue;
          if (!Array.isArray(data.translations) || data.translations.length !== batch.length) {
            throw new Error('Translation response did not match the requested batch.');
          }
          if (data.translations.some(value => value !== null && (typeof value !== 'string' || !value.trim()))) {
            throw new Error('Translation response contained an empty result.');
          }
          const failedItems = [];
          batch.forEach((item, index) => {
            const translated = data.translations?.[index];
            if (translated === null) {
              if (item.node?.isConnected || item.element?.isConnected) failedItems.push(item);
            } else if (item.node?.isConnected) {
              item.node.nodeValue = translated;
            } else if (item.element?.isConnected) {
              item.element.setAttribute(item.name, translated);
            }
          });
          if (failedItems.length) {
            pending.unshift(...retryable(failedItems));
            if (pending.length) {
              timer = setTimeout(() => { timer = null; flush(); }, retryDelay);
              retryDelay = Math.min(retryDelay * 2, 10000);
              return;
            }
          }
          retryDelay = 500;
        } catch (error) {
          console.warn('AgriSmart translation request failed.', error);
          if (pass === generation) {
            pending.unshift(...retryable(batch));
            if (pending.length) {
              timer = setTimeout(() => { timer = null; flush(); }, retryDelay);
              retryDelay = Math.min(retryDelay * 2, 10000);
              return;
            }
          }
        } finally {
          clearTimeout(requestTimeout);
          if (activeController === controller) activeController = null;
        }
      }
    } finally {
      translating = false;
      schedule();
    }
  }

  async function changeLanguage(nextLanguage) {
    const form = new FormData();
    form.set('lang', nextLanguage);
    form.set('next', location.pathname);
    const response = await fetch('/set-language', {
      method: 'POST', body: form,
      headers: {'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': document.querySelector('meta[name=csrf-token]').content}, credentials: 'same-origin'
    });
    if (!response.ok) throw new Error('Language selection could not be saved.');
    await response.json();
    generation++;
    activeController?.abort();
    activeController = null;
    language = nextLanguage;
    if (timer !== null) clearTimeout(timer);
    timer = null;
    retryDelay = 500;
    pending = [];
    queued = new WeakSet();
    queuedAttributes = new WeakMap();
    retryCounts = new WeakMap();
    observer.disconnect();
    textNodes.forEach(node => { if (node.isConnected) node.nodeValue = originalText.get(node); });
    elements.forEach(element => {
      if (!element.isConnected) return;
      originalAttributes.get(element)?.forEach((value, name) => element.setAttribute(name, value));
    });
    scan(document.body);
    observer.observe(document.body, {childList: true, subtree: true});
    schedule();
  }

  window.changeAgriLanguage = changeLanguage;
  scan(document.body);
  observer.observe(document.body, {childList: true, subtree: true});
  schedule();
})();
