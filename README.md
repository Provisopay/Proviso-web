# Proviso web app

The web app for [Proviso](https://github.com/Provisopay/Proviso-contracts): purchasing and budgeting on Stellar.

> **Status: scaffold.** Every screen is a placeholder that names its roadmap task.

## What it will do

- **Buyers:** request, approve, receive and close purchases, and see what each budget can still spend
- **Sellers:** see whether the money is really reserved before starting work
- **Arbiters:** decide contested quantities

Users sign every action in their own wallet. Screens must work at 360 px wide and with a keyboard.

| Repository | Job |
|---|---|
| [Proviso-contracts](https://github.com/Provisopay/Proviso-contracts) | The rules and the money |
| [Proviso-sdk](https://github.com/Provisopay/Proviso-sdk) | Safe access to the contract |
| [Proviso-api](https://github.com/Provisopay/Proviso-api) | Private details, search and indexing |
| **Proviso-web** (this one) | The app people use |

## Install

Needs Node 22 or later and [pnpm](https://pnpm.io/installation).

```bash
git clone https://github.com/Provisopay/Proviso-web.git
cd Proviso-web
pnpm setup:dev
```

## Usage

| Command | What it does |
|---|---|
| `pnpm dev` | Starts the app on http://localhost:3000 |
| `pnpm check` | Everything CI runs: lint, types, tests and build |
| `pnpm test` | Tests only |
| `pnpm build` | Production build |

## Tests

`pnpm check` passes today. One real test checks that cached data is separated by account. Browser tests are task U-16.

## Deployment

Not deployed anywhere. Next.js is a provisional choice (D-014).

## Layout

| Path | Contents |
|---|---|
| `src/app/` | Routes only |
| `src/features/` | Screen content. Features do not import each other |
| `src/components/` | Shared parts |
| `src/lib/tx/`, `src/lib/wallet/` | Changes need maintainer approval |

## Environment variables

Copy `.env.example` to `.env`. Never commit `.env`.

| Variable | Purpose |
|---|---|
| `NEXT_PUBLIC_API_URL` | API address. Public |
| `NEXT_PUBLIC_STELLAR_NETWORK` | Network name. Public |
| `NEXT_PUBLIC_STELLAR_RPC_URL` | Stellar RPC server. Public |

Nothing reads these yet. Values starting with `NEXT_PUBLIC_` are visible to everyone.

## Contributing

1. Pick an issue labelled [`ready`](https://github.com/Provisopay/Proviso-web/issues?q=is%3Aopen+label%3Aready). Nothing blocks those.
2. Wait to be assigned.
3. Read [CONTRIBUTING.md](CONTRIBUTING.md) and [the limits](docs/Constraints.md) first.

Please follow the [Code of Conduct](CODE_OF_CONDUCT.md). Report security problems [privately](SECURITY.md).

## Read next

- [Architecture essentials](docs/ARCHITECTURE_ESSENTIALS.md): the design in two pages
- [Full architecture](https://github.com/Provisopay/Proviso-contracts/blob/main/docs/ARCHITECTURE.md), [data flows](https://github.com/Provisopay/Proviso-contracts/blob/main/docs/FLOW.md) and [requirements](https://github.com/Provisopay/Proviso-contracts/blob/main/docs/PRD.md)
- [Roadmap](https://github.com/Provisopay/Proviso-contracts/blob/main/ROADMAP.md): all remaining work
- [AGENTS.md](AGENTS.md): rules for coding agents

## License

No license has been chosen yet (P-09 in the roadmap). Until then, all rights are reserved and outside contributions cannot be merged.
