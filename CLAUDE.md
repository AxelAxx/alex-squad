# alex-squad: working rules

This repo is a Claude Code plugin marketplace. Each plugin lives in `plugins/<name>/` with `.claude-plugin/plugin.json`, `agents/` and `skills/`.

- Agent files: YAML frontmatter (name, description, tools, model, effort, color, skills) plus a system prompt in English. Agents reply in the language of the task.
- Keep each agent's `description` short: it decides when Claude delegates. Put detail in the prompt body.
- Plugin agents ignore `hooks`, `mcpServers` and `permissionMode`; do not add them.
- No absolute "never" rules in prompts; restrict behaviour with `tools` instead. No "think carefully" lines; effort controls thinking.
- Change one thing at a time in a prompt, then re-run the tests in `docs/TESTING.md`.
- Validate after every change: `claude plugin validate .`
- Sprites: `assets/squad/`, mapped to agents in `assets/squad/manifest.json`.
