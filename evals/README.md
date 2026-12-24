# Evals

Saved tests for skills, agents, and the global instructions. Code has unit tests. A skill is written instructions, so the way to test it is to give an agent a realistic request and see what it does.

```
evals/
  cases/<name>/<case>.request.txt   what the test agent is given
  cases/<name>/expected.txt         what a good answer does, one line per case
  fixtures/                         sample files that several cases share
```

`<name>` is a skill, an agent, or `global-instructions`.

The expected result is in its own file so that the test agent never sees it.

Every case needs both parts: a request file, and a line in `expected.txt` that starts with the case name and has a colon after the label, such as `revise:` or `revise, voice:`. A line that starts with `all cases:` applies to every case in the folder, but does not replace a case's own line. `scripts/check-harness.py` names any case that is missing a part, and the commit hook runs it.

## When to use them

After a risky change to a skill, an agent, or the global instructions, ask your agent to run `skill-evals` on it. It gives each request to a fresh test agent, compares the answer with the expected result, and reports what passed. Nothing here runs by itself, and your agents do not read this folder during normal work.

Everything in these files is made up, including any names, passwords, and addresses.
