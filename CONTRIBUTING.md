# Contributing

Thanks for your interest. Issues and pull requests are welcome.

## Before you open a pull request

1. Change one thing at a time in an agent or skill prompt.
2. Validate the plugin: `claude plugin validate .`
3. Run the relevant task from [docs/TESTING.md](docs/TESTING.md) on a real Unity XR project, with the squad agent and with the general-purpose agent, and include both scores in the pull request.
4. Follow the conventions in [CLAUDE.md](CLAUDE.md): agent prompts in English, short `description` fields, and tool restrictions through `tools` rather than prompt rules.

## Reporting a problem

Open an issue with the agent or skill name, the Unity version, the target headset, what you asked, and what the agent did.

## License

By contributing, you agree that your contributions are licensed under the [MIT License](LICENSE).
