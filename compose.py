"""Builds the project side of the flow for a set of modules: the template, then each module laid over it.
  python3 compose.py <empty folder> [<module> ...]     a module is a folder of modules/; the ones it depends on come first

From a module: template/ holds whole files (they replace the template's), parts/ holds additions to a file of the same
path: a .json is merged into it, any other file is added at its end. without lists what of the modules it depends on
does not fit it, as paths from modules/, a file or a folder. Prints the plugins the modules are."""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MODULES = os.path.join(HERE, 'modules')
PREFIX = 'flow-'


def read(path):
    with open(path, encoding='utf-8') as found:
        return found.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as out:
        out.write(text)


def manifest(module):
    path = os.path.join(MODULES, module, '.claude-plugin', 'plugin.json')
    if not os.path.isfile(path):
        sys.exit(f"error: no module '{module}'; there are: {', '.join(sorted(os.listdir(MODULES)))}")
    return json.loads(read(path))


def with_dependencies(modules):
    """The modules in the order they apply: what a module depends on comes before it, each once."""
    ordered = []
    for module in modules:
        needed = [name[len(PREFIX):] for name in manifest(module).get('dependencies', []) if name.startswith(PREFIX)]
        ordered += [name for name in [*with_dependencies(needed), module] if name not in ordered]
    return ordered


def files(folder):
    return [os.path.relpath(os.path.join(base, name), folder)
            for base, _, names in os.walk(folder) for name in sorted(names)
            if name != '.DS_Store' and not base.endswith('__pycache__')]


def merged(base, more):
    """Objects key by key, lists joined without repeats, anything else from `more`."""
    if isinstance(base, dict) and isinstance(more, dict):
        return base | {key: merged(base[key], value) if key in base else value for key, value in more.items()}
    if isinstance(base, list) and isinstance(more, list):
        return base + [item for item in more if item not in base]
    return more


def add_part(target, part):
    base = read(target) if os.path.isfile(target) else ''
    if target.endswith('.json'):
        text = json.dumps(merged(json.loads(base or '{}'), json.loads(read(part))), indent=2) + '\n'
    else:
        gap = '\n' if base and target.endswith('.md') else ''
        text = base + gap + read(part)
    write(target, text)


def left_out(modules):
    """The files and folders the modules leave out of the ones they depend on (their `without` lists)."""
    paths = []
    for module in modules:
        listed = os.path.join(MODULES, module, 'without')
        if os.path.isfile(listed):
            paths += [line.strip() for line in read(listed).splitlines() if line.strip() and not line.startswith('#')]
    return [os.path.join(MODULES, path) for path in paths]


def kept(folder, without):
    """The files of the folder, as paths from it, without the ones left out."""
    return [path for path in files(folder)
            if not any(os.path.join(folder, path) == gone or os.path.join(folder, path).startswith(gone + os.sep)
                       for gone in without)]


def lay(folder, out, without=()):
    for path in kept(folder, without):
        os.makedirs(os.path.dirname(os.path.join(out, path)), exist_ok=True)
        shutil.copy2(os.path.join(folder, path), os.path.join(out, path))


def compose(out, modules):
    modules = with_dependencies(modules)
    names = [manifest(module)['name'] for module in modules]
    without = left_out(modules)
    lay(os.path.join(HERE, 'template'), out)
    for module in modules:
        lay(os.path.join(MODULES, module, 'template'), out, without)
    for module in modules:
        parts = os.path.join(MODULES, module, 'parts')
        for path in kept(parts, without):
            add_part(os.path.join(out, path), os.path.join(parts, path))
    conf = os.path.join(out, '.claude', 'flow.conf')
    write(conf, read(conf).replace("\nMODULES=''\n", f"\nMODULES='{' '.join(names)}'\n"))
    settings = os.path.join(out, '.claude', 'settings.json')
    enabled = {'enabledPlugins': {f'{name}@spec-flow': True for name in names}}
    write(settings, json.dumps(merged(json.loads(read(settings)), enabled), indent=2) + '\n')
    return names


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    print(' '.join(compose(sys.argv[1], sys.argv[2:])))
