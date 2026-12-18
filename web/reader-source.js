'use strict';

function withoutRepeatedTitle(body, title) {
  const text = String(body || '');
  const firstBreak = text.indexOf('\n');
  if (firstBreak < 0) return text;
  const firstLine = text.slice(0, firstBreak).trim();
  if (firstLine !== String(title || '').trim()) return text;
  return text.slice(firstBreak + 1).replace(/^\s*\n/, '').trimStart();
}

if (typeof module !== 'undefined' && module.exports) module.exports = { withoutRepeatedTitle };
