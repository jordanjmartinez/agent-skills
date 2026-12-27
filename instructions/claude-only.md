## Claude Code

- Use the loaded `CLAUDE.md` instructions and read any other
  applicable repository guidance, including scoped `AGENTS.md` files
  where a project uses them.
- Use `/skill-name` for explicit invocation. Shared references written
  as `$skill-name` refer to the same workflow. Preserve user-only
  invocation where declared in skill frontmatter.
- Shared skill directories live under `~/.agents/skills/`. Resolve
  relative companion and cross-skill paths from the real directory of
  the Markdown file that contains the link, including for links into
  `~/.agents/agents/`.
- Check the discovered skill's source when names overlap. Use the
  namespaced entry shown by `/skills` for a same-named synced skill.
- When delegating, use the Agent tool with the named native persona when
  available. For independent or blinded work, use a fresh named subagent
  and pass only its brief and permitted evidence. A subagent also receives
  the user's latest message, so it is not fully blind. For high-risk skill
  tests, use separate sessions as `skill-evals` describes. Use the shared persona
  in `~/.agents/agents/<name>/AGENT.md` for the source instructions.
- Give read-only reviewers Git evidence in the brief or as an accessible
  artifact. Their native allowlists cover reads and search. The test
  engineer may write assigned test files and run tests only with the
  authority and containment required by the assignment. The skill tester
  can read fixtures, and a guard limits its writes to the test folder
  assigned as `skill-evals` describes. It cannot run commands. Treat
  persona prompts and tool lists as separate from filesystem and network
  containment.
