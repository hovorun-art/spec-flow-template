"""No heredoc (PreToolUse of Bash): a Bash command with a heredoc (`<<EOF`, `<<-EOF`, `<< 'END'`) is denied, so
files are written with the Write and Edit tools, never by `cat <<EOF >`, `tee` or `python3 - <<'EOF'`. A here-string
(`<<<`) and `<<` inside quotes pass, and so does a message passed as "$(cat <<'EOF' ... EOF)". A command that cannot
be split into words (an unbalanced quote in a heredoc's body) is judged by a search for the operator."""
import re

from flowlib import answer
from flowlib.shell import segments, without_heredoc_messages

OPERATOR = re.compile(r'(?<!<)<<-?\s*[\'"]?\w')
HEREDOC_TOKENS = ('<<', '<<-')

REFUSAL = ('Project rule: no heredoc in Bash. Write a new file with the Write tool and change one with the Edit tool; '
           'a commit message goes in one -m per paragraph, as in `git add <paths> && git commit -m "<summary>" '
           '-m "<body>" -m "Co-Authored-By: <trailer>"`; a script or input a program needs goes into a file in the '
           'scratchpad (Write), passed by its path (`python3 <scratchpad>/check.py`).')


def has_heredoc(command):
    command = without_heredoc_messages(command)
    words = segments(command)
    if words is None:
        return bool(OPERATOR.search(command))
    return any(token in HEREDOC_TOKENS for segment in words for token in segment)


def check(event, project):
    if event.get('tool_name') != 'Bash' or not has_heredoc((event.get('tool_input') or {}).get('command', '')):
        return answer.Result()
    return answer.deny(REFUSAL)
