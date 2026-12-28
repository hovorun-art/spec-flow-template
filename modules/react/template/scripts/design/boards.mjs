// The local copy of the design canvas: where it lives and what its boards offer.
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import path from 'node:path';

// One copy for every worktree, next to the Turborepo cache in the shared git directory.
export function designDir() {
  const gitDir = execFileSync('git', ['rev-parse', '--path-format=absolute', '--git-common-dir'], { encoding: 'utf8' });
  return path.join(gitDir.trim(), 'design');
}

export function readCanvas(dir) {
  return JSON.parse(readFileSync(path.join(dir, 'project', 'canvas.json'), 'utf8'));
}

// "Main" or "Main.dc.html" → its entry in canvas.json, with the file name.
export function findBoard(canvas, name) {
  const file = name.endsWith('.dc.html') ? name : `${name}.dc.html`;
  const board = canvas.boards[file];
  if (!board) throw new Error(`No board "${name}". Boards: ${canvas.order.join(', ')}`);
  return { file, ...board };
}

const PROPS = /data-props='([^']*)'/;

function readProps(html) {
  const match = html.match(PROPS);
  return match ? JSON.parse(match[1]) : {};
}

// The enum props of a board: the states its designer made switchable (step, device...).
export function boardStates(html) {
  return Object.entries(readProps(html))
    .filter(([, prop]) => prop.editor === 'enum')
    .map(([name, prop]) => ({ name, options: prop.options, value: prop.default }));
}

const BOOLEANS = { true: true, false: false };

// The value a prop takes from a chosen option: an enum's option, or a boolean's true or false; undefined otherwise.
function optionValue(prop, option) {
  if (prop?.editor === 'boolean') return BOOLEANS[option];
  return prop?.options?.includes(option) ? option : undefined;
}

// The board's source with the chosen options as defaults, so it opens in that state.
export function withState(html, chosen) {
  const props = readProps(html);
  const valid = Object.entries(chosen)
    .map(([name, option]) => [name, optionValue(props[name], option)])
    .filter(([, value]) => value !== undefined);
  if (valid.length === 0) return html;
  for (const [name, value] of valid) props[name].default = value;
  return html.replace(PROPS, () => `data-props='${JSON.stringify(props)}'`);
}
