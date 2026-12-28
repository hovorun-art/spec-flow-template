"""A look at the branch in the browser: `npm run preview` and `npm run preview:stop`.

`start` runs the servers scripts/preview.json names, waits until the site answers and opens it in the browser. The preview
outlives the command and the session: a process of its own (`serve`) holds the servers until `stop`, or until the
worktree is removed. Starting again replaces the branch's preview.

scripts/preview.json: "servers", the commands, each run from the project's folder; "env", their variables; "unset", variables
of the shell they must not see; "note", what to print for the user. {site_port}, {stub_port}, {data} (a folder of the
preview's own) and {site} (the address, in "note") are filled in."""
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path

SCRIPT = Path(__file__).resolve()
ROOT = SCRIPT.parent.parent
FOLDER = ROOT / ".preview"
START_SECONDS = 600
STOP_SECONDS = 30


def settings() -> dict:
    return json.loads(SCRIPT.with_name("preview.json").read_text())


def filled(text: str, values: dict) -> str:
    for name, value in values.items():
        text = text.replace("{" + name + "}", str(value))
    return text


def current_branch() -> str:
    asked = subprocess.run(["git", "branch", "--show-current"], cwd=ROOT, capture_output=True, text=True)
    return asked.stdout.strip() or "detached"


def site_address(branch: str, port: int) -> str:
    # Cookies ignore the port, so each branch needs a host of its own; *.localhost is always this computer.
    slug = re.sub(r"[^a-z0-9]+", "-", branch.lower())[:40].strip("-")
    return f"http://{slug}.localhost:{port}"


def server_env(site_port: int, stub_port: int) -> dict:
    asked = settings()
    values = {"site_port": site_port, "stub_port": stub_port, "data": FOLDER / "data"}
    env = {name: value for name, value in os.environ.items() if name not in asked.get("unset", [])}
    return env | {name: filled(value, values) for name, value in asked["env"].items()}


def free_ports(count: int) -> list:
    sockets = [socket.create_server(("127.0.0.1", 0)) for _ in range(count)]
    ports = [each.getsockname()[1] for each in sockets]
    for each in sockets:
        each.close()
    return ports


def is_preview(pid: str) -> bool:
    """The process still runs and is a preview: the system gives the number of an ended process to another one."""
    command = subprocess.run(["ps", "-o", "command=", "-p", pid], capture_output=True, text=True).stdout
    return f"{SCRIPT} serve" in command


def stop() -> None:
    pid_file = FOLDER / "pid"
    pid = pid_file.read_text() if pid_file.exists() else ""
    if pid and is_preview(pid):
        os.kill(int(pid), signal.SIGTERM)
        deadline = time.monotonic() + STOP_SECONDS
        while is_preview(pid):
            if time.monotonic() > deadline:
                sys.exit(f"preview: process {pid} did not end in {STOP_SECONDS} seconds")
            time.sleep(0.2)
    shutil.rmtree(FOLDER, ignore_errors=True)


def serve(site_port: int, stub_port: int) -> None:
    """Holds the servers, each a process group of its own, and ends them all when it is stopped."""
    signal.signal(signal.SIGTERM, lambda *_: sys.exit())
    env = server_env(site_port, stub_port)
    servers = []
    try:
        for command in settings()["servers"]:
            servers.append(subprocess.Popen(command, cwd=ROOT, env=env, start_new_session=True))
        while SCRIPT.exists() and all(server.poll() is None for server in servers):
            time.sleep(1)
    finally:
        for server in servers:
            if server.poll() is None:
                os.killpg(server.pid, signal.SIGTERM)
                server.wait()


def answers(port: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://localhost:{port}/", timeout=30):
            return True
    except (urllib.error.URLError, OSError):
        return False


def wait_for_site(server: subprocess.Popen, port: int, log: Path) -> None:
    deadline = time.monotonic() + START_SECONDS
    while not answers(port):
        if server.poll() is not None or time.monotonic() > deadline:
            sys.exit(f"preview: the site did not start. The end of its log:\n{log.read_text()[-3000:]}")
        time.sleep(1)


def start() -> None:
    stop()
    FOLDER.mkdir(parents=True)
    site_port, stub_port = free_ports(2)
    log = FOLDER / "log"
    with log.open("w") as output:
        server = subprocess.Popen([sys.executable, str(SCRIPT), "serve", str(site_port), str(stub_port)],
                                  stdin=subprocess.DEVNULL, stdout=output, stderr=output, start_new_session=True)
    (FOLDER / "pid").write_text(str(server.pid))
    wait_for_site(server, site_port, log)
    site = site_address(current_branch(), site_port)
    webbrowser.open(site)
    print(f"The preview: {site}\n{filled(settings().get('note', ''), {'site': site})}".strip())


def main(argv: list) -> None:
    if argv == ["start"]:
        start()
    elif argv == ["stop"]:
        stop()
    elif argv[:1] == ["serve"] and len(argv) == 3:
        serve(int(argv[1]), int(argv[2]))
    else:
        sys.exit("Usage: npm run preview | npm run preview:stop")


if __name__ == "__main__":
    main(sys.argv[1:])
