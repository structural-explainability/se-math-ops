/* Execute the generated page against a minimal DOM test double.
 * This checks script behavior, not browser layout or accessibility.
 * Run: node tests/structural_page_smoke.cjs PATH/observatory.html
 */
'use strict';
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
class Element {
  constructor(tag) { this.tag = tag; this.children = []; this.style = {}; this.value = ''; this.textContent = ''; }
  append(...children) { this.children.push(...children); }
  replaceChildren(...children) { this.children = children; }
  setAttribute(key, value) { this[key] = value; }
}
const elements = new Map();
const document = {
  getElementById(id) { if (!elements.has(id)) elements.set(id, new Element('div')); return elements.get(id); },
  createElement(tag) { return new Element(tag); },
  createElementNS(ns, tag) { return new Element(tag); },
};
for (const [id, value] of [['direction', 'direct'], ['pattern', 'most_referenced_assertions']]) document.getElementById(id).value = value;
const html = fs.readFileSync(process.argv[2], 'utf8');
const script = html.match(/<script>([\s\S]*)<\/script>/)[1];
const context = vm.createContext({document, Node: Element, console});
vm.runInContext(script, context, {timeout: 30000});
assert.equal(document.getElementById('label').textContent, 'syl');
assert.match(document.getElementById('searchCount').textContent, /122,001 matches/);
vm.runInContext("select('addcom'); el('direction').value='transitive'; neighborhood();", context, {timeout: 30000});
assert.match(document.getElementById('neighborCount').textContent, /2,237 matching/);
vm.runInContext("el('search').value='ssdifidlprm'; search();", context);
assert.match(document.getElementById('searchCount').textContent, /8 matches/);
assert.ok(vm.runInContext("matches.some(r => r[0] === 'ssdifidlprm')", context));
for (const mode of ['direct', 'users', 'transitive', 'ancestors', 'associated']) {
  vm.runInContext(`select('syl'); el('direction').value='${mode}'; neighborhood();`, context, {timeout: 30000});
  assert.ok(document.getElementById('neighbors').children.length > 0);
}
for (const mode of ['most_referenced_assertions', 'most_referenced', 'frequent_pairs', 'rare_pairs', 'repeated_stars', 'cross_sections']) {
  vm.runInContext(`el('pattern').value='${mode}'; patterns();`, context);
  assert.ok(document.getElementById('patterns').children[0].children.length > 1);
}
vm.runInContext("el('neighborFilter').value='DOES_NOT_EXIST'; neighborhood();", context);
assert.match(document.getElementById('neighborCount').textContent, /0 matching/);
vm.runInContext("el('search').value=''; el('kind').value='assertion-theorem'; el('section').value='0'; search();", context);
assert.ok(vm.runInContext('matches.every(r => r[1] === "assertion-theorem" && r[4].includes(0))', context));
console.log('PASS: page startup; search; kind/section filters; five neighborhood modes; six pattern views; empty filter; known transitive result. DOM test double only; visual browser inspection remains separate.');
