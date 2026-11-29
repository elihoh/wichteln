const contentEl = document.getElementById('content');

// Baut ein Element; Texte werden immer als textContent gesetzt, nie als HTML.
function el(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  Object.assign(node, props);
  node.append(...children);
  return node;
}

function show(...nodes) {
  contentEl.replaceChildren(...nodes);
}

function showError(message) {
  show(el('p', { className: 'error', textContent: message }));
}

function base64ToBytes(base64) {
  const binary = atob(base64);
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i++) {
    bytes[i] = binary.charCodeAt(i);
  }
  return bytes;
}

async function deriveKey(token) {
  const tokenBytes = new TextEncoder().encode(token);
  const hash = await crypto.subtle.digest('SHA-256', tokenBytes);
  return crypto.subtle.importKey('raw', hash, 'AES-GCM', false, ['decrypt']);
}

async function decryptEntry(entry, token) {
  const key = await deriveKey(token);
  const iv = base64ToBytes(entry.iv);
  const ciphertext = base64ToBytes(entry.ciphertext);
  const plainBuffer = await crypto.subtle.decrypt({ name: 'AES-GCM', iv }, key, ciphertext);
  // Auffüll-Null-Bytes am Ende entfernen (siehe pad_to in generate.py)
  const json = new TextDecoder().decode(plainBuffer).replace(/\0+$/, '');
  return JSON.parse(json); // { owner, recipient }
}

async function main() {
  const params = new URLSearchParams(location.hash.replace(/^#/, ''));
  const idParam = params.get('id');
  const key = params.get('key');

  if (idParam === null || !key) {
    showError('Dieser Link ist unvollständig. Bitte den persönlichen Link verwenden, der dir geschickt wurde.');
    return;
  }

  const id = Number(idParam);

  let entries;
  try {
    const response = await fetch('data.json', { cache: 'no-store' }); // nie eine alte Auslosung aus dem Browser-Cache nehmen
    entries = await response.json();
  } catch {
    showError('Die Wichtel-Daten konnten nicht geladen werden.');
    return;
  }

  const entry = entries.find((e) => e.id === id);
  if (!entry) {
    showError('Dieser Link ist ungültig.');
    return;
  }

  const revealButton = el('button', { textContent: 'Mein Los aufdecken 🎁' });
  show(el('p', { textContent: 'Hallo! 🎄 Dein persönliches Los wartet auf dich.' }), revealButton);

  revealButton.addEventListener('click', async () => {
    try {
      const { owner, recipient } = await decryptEntry(entry, key);
      show(
        el('p', {}, 'Hallo ', el('strong', { textContent: owner }), '! Du beschenkst:'),
        el('p', { className: 'recipient', textContent: recipient }),
        el('p', { textContent: 'Frohes Wichteln! 🎁' }),
      );
    } catch {
      showError('Dieser Link ist ungültig oder beschädigt.');
    }
  });
}

main();
