"""Files of an OpenSpec change: the approved brief and schema, and the folders of the active changes.

The approval marker holds `sha256:` of brief.md and `schema:`, a hash of the lines the branch itself adds to or
removes from the Prisma schema (SCHEMA_FILE in flow.conf; a diff against its merge-base with the main branch).
Merging the main branch in or adding an index leaves that hash as it is; a change to a model voids the approval like
an edit of the brief. With no SCHEMA_FILE the approval covers the brief alone."""
import hashlib
import os
import re

from flowlib import git
from flowlib.conf import Project
from flowlib.files import read_bytes, read_text

INDEX = re.compile(r'@@index\b')


def brief_hash(folder):
    try:
        return hashlib.sha256(read_bytes(os.path.join(folder, 'brief.md'))).hexdigest()
    except OSError:
        return None


def schema_hash(root, main):
    """The hash of the branch's own lines in the Prisma schema, index and blank lines left out."""
    schema = Project(root).conf['SCHEMA_FILE']
    base = git.git(root, 'merge-base', main, 'HEAD')
    diff = (git.git(root, 'diff', '-U0', base, '--', schema) if schema and base else None) or ''
    own = [line for line in diff.splitlines()
           if line[:1] in ('+', '-') and not line.startswith(('+++', '---'))
           and line[1:].strip() and not INDEX.search(line)]
    return hashlib.sha256('\n'.join(own).encode()).hexdigest()


def marker_value(folder, key):
    try:
        marker = read_text(os.path.join(folder, '.decisions-approved'))
    except OSError:
        return None
    found = re.search(rf'^{key}: ([0-9a-f]{{64}})$', marker, re.M)
    return found.group(1) if found else None


def root_of(folder):
    """The checkout of openspec/changes/<name>."""
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(folder))))


def approved(folder, main=None):
    """The marker holds the sha256 of brief.md as it is now, and the schema hash as it is now (a marker without
    a `schema:` line approves the brief alone)."""
    current = brief_hash(folder)
    if current is None or current != marker_value(folder, 'sha256'):
        return False
    schema = marker_value(folder, 'schema')
    root = root_of(folder)
    return schema is None or schema == schema_hash(root, main or Project(root).main)


def open_items(folder):
    try:
        return [l.strip() for l in read_text(os.path.join(folder, 'brief.md')).splitlines() if re.match(r'\s*- \[ \]', l)]
    except OSError:
        return []


def active(root):
    folder = os.path.join(root, 'openspec', 'changes')
    if not os.path.isdir(folder):
        return []
    return [n for n in os.listdir(folder) if n != 'archive' and os.path.isdir(os.path.join(folder, n))]


def named_in(text, names):
    """The change name (longest first) that the text names as a whole word."""
    return next((n for n in sorted(names, key=len, reverse=True)
                 if re.search(r'(?<![\w-])' + re.escape(n) + r'(?![\w-])', text)), None)


def session_root(event, project):
    """The checkout the session works in: a worktree's own root, not the project dir it was opened from."""
    cwd = event.get('cwd') or ''
    if cwd:
        top = git.top(cwd)
        if top:
            return top
    return project.dir or cwd or os.getcwd()
