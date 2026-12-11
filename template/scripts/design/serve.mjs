// Serves the local copy of the design canvas: every board live and clickable, each state one link away.
// Usage: node scripts/design/serve.mjs [port]   (default 4400, on 127.0.0.1 only)
import { existsSync, readFileSync } from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { boardStates, designDir, findBoard, readCanvas, withState } from './boards.mjs';

const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.json': 'application/json' };

function escape(text) {
  return String(text).replace(/[&<>"]/g, (char) => `&#${char.charCodeAt(0)};`);
}

function boardLink(file, chosen = {}) {
  const query = new URLSearchParams(chosen).toString();
  return `/${file}${query ? `?${query}` : ''}`;
}

// A fluid board fills the window; a fixed one (phone, dialog) opens in a frame of its own size.
function viewLink(board, chosen = {}) {
  const link = boardLink(board.file, chosen);
  return board.expand === 'fill' ? link : `/frame${link}`;
}

function framePage(board, link) {
  return `<!doctype html><meta charset="utf-8"><title>${escape(board.file)}</title>
    <body style="margin:0;padding:24px;background:#E8E8E3;font:13px system-ui">
    <p>${escape(board.title ?? board.file)} · ${board.w}×${board.h} · <a href="${escape(link)}">without the frame</a></p>
    <iframe src="${escape(link)}" width="${board.w}" height="${board.h}" style="border:0;background:#fff;box-shadow:0 8px 30px #0003"></iframe>`;
}

function indexPage(dir) {
  const canvas = readCanvas(dir);
  const { version } = JSON.parse(readFileSync(path.join(dir, 'source.json'), 'utf8'));
  const rows = canvas.order.map((file) => {
    const board = findBoard(canvas, file);
    const html = readFileSync(path.join(dir, 'project', file), 'utf8');
    const states = boardStates(html).map(({ name, options }) => `<div>${escape(name)}: ${options
      .map((option) => `<a href="${escape(viewLink(board, { [name]: option }))}" target="_blank">${escape(option)}</a>`)
      .join(' · ')}</div>`);
    return `<li><a href="${escape(viewLink(board))}" target="_blank"><b>${escape(file.replace('.dc.html', ''))}</b></a>
      ${escape(board.title ?? '')} <small>${board.w}×${board.h}${board.expand === 'fill' ? ', fluid' : ''}</small>${states.join('')}</li>`;
  });
  return `<!doctype html><meta charset="utf-8"><title>Design</title>
    <style>body{font:15px system-ui;margin:24px;max-width:900px}li{margin:10px 0}small{color:#777}div{margin-left:16px;font-size:13px}</style>
    <h1>${escape(canvas.title)}</h1><p>Artifact version ${escape(version)}. Every board is live: click through it.
    A fluid board fills the window; size the window to the board's size to see it as designed.</p><ul>${rows.join('')}</ul>`;
}

function html(response, body) {
  response.writeHead(200, { 'content-type': TYPES['.html'] });
  return response.end(body);
}

function answer(dir, request, response) {
  const url = new URL(request.url, 'http://localhost');
  if (url.pathname === '/') return html(response, indexPage(dir));
  if (url.pathname.startsWith('/frame/')) {
    const board = findBoard(readCanvas(dir), decodeURIComponent(url.pathname.slice('/frame/'.length)));
    return html(response, framePage(board, url.pathname.slice('/frame'.length) + url.search));
  }
  const file = path.join(dir, 'project', path.normalize(decodeURIComponent(url.pathname)));
  if (!file.startsWith(path.join(dir, 'project')) || !existsSync(file)) {
    response.writeHead(404);
    return response.end('Not in the design');
  }
  const source = readFileSync(file, 'utf8');
  const body = file.endsWith('.dc.html') ? withState(source, Object.fromEntries(url.searchParams)) : source;
  response.writeHead(200, { 'content-type': TYPES[path.extname(file)] ?? 'application/octet-stream' });
  return response.end(body);
}

export function serveDesign(port) {
  const dir = designDir();
  if (!existsSync(path.join(dir, 'source.json'))) {
    throw new Error(`No copy of the design in ${dir}: the main agent pulls it with the design-pull skill.`);
  }
  const server = http.createServer((request, response) => answer(dir, request, response));
  return new Promise((resolve) => server.listen(port, '127.0.0.1', () => resolve(server)));
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  const server = await serveDesign(Number(process.argv[2] ?? 4400));
  console.log(`Design boards: http://127.0.0.1:${server.address().port}/`);
}
