// Replaces the local copy of the design canvas with the files the design-pull skill saved from the artifact,
// and says which boards changed since the previous copy.
// Usage: node scripts/design/sync.mjs <saved artifact folder> <artifact version>
import { createHash } from 'node:crypto';
import { cpSync, existsSync, mkdirSync, readFileSync, renameSync, rmSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { designDir, readCanvas } from './boards.mjs';

const [saved, version] = process.argv.slice(2);
if (!saved || !version) throw new Error('Usage: node scripts/design/sync.mjs <saved artifact folder> <artifact version>');

function boardHashes(dir) {
  if (!existsSync(path.join(dir, 'project', 'canvas.json'))) return {};
  return Object.fromEntries(readCanvas(dir).order.map((file) => [
    file,
    createHash('sha256').update(readFileSync(path.join(dir, 'project', file))).digest('hex'),
  ]));
}

function changedBoards(before, after) {
  const files = new Set([...Object.keys(before), ...Object.keys(after)]);
  return [...files].filter((file) => before[file] !== after[file])
    .map((file) => `${file.replace('.dc.html', '')}${!before[file] ? ' (new)' : !after[file] ? ' (removed)' : ''}`);
}

const target = designDir();
const fresh = `${target}.new`;
rmSync(fresh, { recursive: true, force: true });
mkdirSync(fresh, { recursive: true });
cpSync(path.join(saved, 'project'), path.join(fresh, 'project'), { recursive: true });
// The boards load the canvas runtime as ./support.js, as the artifact serves it.
cpSync(path.join(saved, 'artifact-type', 'dc-runtime.js'), path.join(fresh, 'project', 'support.js'));

const canvas = readCanvas(fresh);
const missing = canvas.order.filter((file) => !existsSync(path.join(fresh, 'project', file)));
if (missing.length > 0) throw new Error(`Not saved from the artifact: ${missing.join(', ')}`);

const changed = changedBoards(boardHashes(target), boardHashes(fresh));
writeFileSync(path.join(fresh, 'source.json'), `${JSON.stringify({ version, pulledAt: new Date().toISOString() }, null, 2)}\n`);
rmSync(target, { recursive: true, force: true });
renameSync(fresh, target);
console.log(`Design "${canvas.title}" version ${version}: ${canvas.order.length} boards in ${target}`);
console.log(`Changed boards: ${changed.length > 0 ? changed.join(', ') : 'none'}`);
