# Contributing

Follow the [Code of Conduct](CODE_OF_CONDUCT.md). Report security problems [privately](SECURITY.md), never in a public issue.

## Set up

```bash
pnpm setup:dev
pnpm check
```

## Make a change

1. Pick a task from `ROADMAP.md` in `proviso-contracts`. For Drips Wave issues, wait to be assigned.
2. Read `docs/Constraints.md`. Locked files need a maintainer's approval first.
3. Make one focused change and add tests.
4. Run `pnpm check`.
5. **Update `ROADMAP.md`.** Required for every contribution. Open a small pull request in `proviso-contracts` and link it in yours.
6. Open a pull request using the template.

## Style

- Branch: `type/short-name`, such as `fix/late-delivery-check`
- Commit: [Conventional Commits](https://www.conventionalcommits.org), such as `fix(delivery): reject claims after deadline`
- One purpose per pull request, with `Closes #<issue>`
- Formatting and lint rules are enforced by the check command

## License

This project uses [Apache-2.0](LICENSE). Unless you say otherwise, contributions you submit are under the same license.
