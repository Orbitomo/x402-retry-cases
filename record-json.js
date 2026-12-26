// Validate the JSON grammar using the built-in parser. A second pass over
// the original member names detects ambiguous quantities before use.
(function (scope) {
  'use strict';
  function readJSON(text, lang = 'en') {
    const value = JSON.parse(text);
    const stack = [];
    for (let i = 0; i < text.length; i++) {
      const c = text[i];
      if (c === '"') {
        const start = i;
        while (++i < text.length && text[i] !== '"') {
          if (text[i] === '\\') i++;
        }
        let j = i + 1;
        while (j < text.length && ' \r\n\t'.includes(text[j])) j++;
        if (text[j] !== ':') continue;
        const key = JSON.parse(text.slice(start, i + 1));
        const seen = stack[stack.length - 1];
        if (seen.has(key))
          throw Error(lang === 'ja' ? '同じ項目名が2回指定されています。入力元の JSON を確認してください。' : 'Duplicate JSON field. Check the source file.');
        seen.add(key);
      } else if (c === '{' || c === '[') {
        if (stack.length > 63) throw Error(lang === 'ja' ? 'JSONの入れ子が深すぎます。' : 'JSON nesting exceeds 64 levels.');
        stack.push(c === '{' ? new Set() : null);
      } else if (c === '}' || c === ']') stack.pop();
    }
    return value;
  }
  scope.parseRecordJSON = readJSON;
})(globalThis);
