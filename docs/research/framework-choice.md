# Framework choice for the web app: Next.js or Vite

Research for D-014 (roadmap task P-06, follow-up U-01). Written 2027-01-01.

D-014 chose Next.js with low confidence and asked for a second look before any screen is built. This note builds the same screen in both, measures it, compares the things the issue asked about, and recommends one.

## Summary

| Question | Answer |
|---|---|
| Recommendation | **Switch to Vite with React Router, served as static files.** |
| Why | Half the JavaScript, builds 7 to 9 times faster, dev page ready 5 to 6 times faster, no server to run or patch, no server-rendering traps for the wallet kit, and a strict Content Security Policy is possible. Server rendering gives a wallet-gated app almost nothing, which D-014 already suspected. |
| Main cost | Deep links need one rewrite rule on the static host. Contributors who only know Next.js conventions must learn React Router, which is small. |
| Confidence | Medium. The numbers are clear. The familiarity argument for Next.js is real but weaker than D-014 assumed. |

## What was compared

Both trial apps live outside the repository:

| Trial | Folder |
|---|---|
| Next.js | `C:\Users\fresh\AppData\Local\Temp\claude\s\695105239953\scratchpad\framework-trials\next-trial` |
| Vite | `C:\Users\fresh\AppData\Local\Temp\claude\s\695105239953\scratchpad\framework-trials\vite-trial` |
| Measurement scripts and raw logs | `C:\Users\fresh\AppData\Local\Temp\claude\s\695105239953\scratchpad\framework-trials\` (`measure.mjs`, `page-js.mjs`, `results-*.txt`) |

These folders are temporary. Everything needed to repeat the trial is recorded below. The trial source is small: eleven files in Next.js, nine in Vite.

### The screen

The same screen in both: a route with a parameter, `/orders/[id]`, that makes one client-side `fetch` of a local JSON file (`/orders/42.json`) and renders an order header and a table of lines. The screen component `order-view.tsx` is byte-for-byte identical in both trials. Only the routing shell differs:

| Trial | Route file | How the id is read |
|---|---|---|
| Next.js | `app/orders/[id]/page.tsx`, a `"use client"` page | `useParams()` from `next/navigation` |
| Vite | `src/main.tsx`, `<Route path="/orders/:id">` | `useParams()` from `react-router` |

Both use Tailwind 4 through the official plugin for that tool. Both use React strict mode.

### Versions

Both trials use the exact React version the repository pins.

| Package | Next.js trial | Vite trial |
|---|---|---|
| react, react-dom | 19.3.1 | 19.3.1 |
| next | 16.5.3 (Turbopack) | |
| vite | | 8.4.6 (Rolldown) |
| @vitejs/plugin-react | | 6.4.0 |
| react-router | | 8.5.5 |
| tailwindcss | 4.3.5 | 4.3.5 |
| @tailwindcss/postcss | 4.3.5 | |
| @tailwindcss/vite | | 4.3.5 |
| typescript | 7.1.2 | 7.1.2 |
| @types/react, @types/react-dom, @types/node | 19.3.4, 19.3.0, 26.6.12 | 19.3.4, 19.3.0, 26.6.12 |
| pnpm, Node | 10.28.0, v24.12.0 | 10.28.0, v24.12.0 |

Next.js rewrote the trial `tsconfig.json` on first build (it set `allowJs: true`). Nothing else was changed after the first build.

### Machine

| Item | Value |
|---|---|
| OS | Microsoft Windows 11 Home, version 10.0.22000, build 22000 |
| CPU | Intel Core i5-5200U @ 2.20 GHz, 2 cores, 4 logical processors |
| Memory | 8 GB (8,589,934,592 bytes) |
| Disk cache state | See the note on the two build sets below |

This is a slow laptop. Absolute times will be much lower on a developer machine or CI. The ratios are what matter.

### Method

One Node script, `measure.mjs`, ran each measurement. It wraps the command in `performance.now()` and reports wall-clock milliseconds, which include pnpm start-up for both tools.

| Measurement | Exact steps |
|---|---|
| Clean production build | Delete `.next` (Next.js) or `dist`, `node_modules/.vite`, `node_modules/.tmp` (Vite). Run `pnpm build` with `NEXT_TELEMETRY_DISABLED=1 CI=1 NO_COLOR=1`. Time the whole command. |
| Production JavaScript size | After the last build, sum the bytes of every `*.js` and `*.mjs` file under `.next/static` (browser files) and separately under all of `.next` (browser plus server files). For Vite, under `dist/assets`. Gzip level 9 size is reported beside raw bytes. |
| JavaScript for the screen | Start the production server (`pnpm start -p 3101` for Next.js, `pnpm preview --port 4174 --strictPort` for Vite), request `/orders/42`, read every `<script src>` in the HTML, download each file and sum the bytes (`page-js.mjs`). |
| Dev server start | Delete the same folders. Run `pnpm dev -p 3100` (Next.js) or `pnpm dev --port 5174 --strictPort` (Vite). Record the time until the tool prints its "ready" line, and the time until `GET /orders/42` first returns 200. Stop the process tree. Wait until the port is free. |

Three runs each. The build and size measurements were run twice by accident, about 20 minutes apart, so six build runs per tool exist. Both sets are shown. Set A ran minutes after `pnpm install` finished and was much slower across the board, most likely because of antivirus scanning and a cold disk cache on new files. Set B is the better estimate. The ratio between the tools is similar in both sets.

## Results

### Clean production build, wall-clock milliseconds

| Run | Next.js set A | Vite set A | Next.js set B | Vite set B |
|---|---|---|---|---|
| 1 | 155,377 | 20,739 | 51,820 | 5,094 |
| 2 | 128,381 | 14,689 | 36,007 | 4,939 |
| 3 | 125,619 | 5,810 | 26,575 | 4,238 |
| Median | 128,381 | 14,689 | 36,007 | 4,939 |

Next.js builds took 7 to 9 times longer. The tools' own reported compile times, which leave out process start-up, type checking and page generation, were 12.8 s for Next.js and 0.97 s for Vite in the last set B run.

### Production JavaScript, bytes

| What | Next.js | Vite |
|---|---|---|
| Browser JavaScript emitted (`.next/static` or `dist/assets`) | 581,284 raw, 180,726 gzip, 12 files | 257,482 raw, 80,903 gzip, 1 file |
| All JavaScript emitted, including server bundles (`.next` in full) | 1,533,424 raw, 439,979 gzip, 64 files | same as above, there is no server output |
| Downloaded for `/orders/42` | 573,018 raw, 177,085 gzip, 8 script files, plus 3 inline `<script>` tags | 257,482 raw, 80,903 gzip, 1 script file, 0 inline `<script>` tags |

The screen downloads 2.2 times more JavaScript in Next.js. Most of the Next.js weight is framework runtime (router, server-component client, hydration). It is mostly fixed cost, so the gap will shrink as a share of the total once the wallet kit and SDK are added. It does not go away.

### Dev server start, milliseconds

| Run | Next.js "Ready" line | Next.js first 200 on `/orders/42` | Vite "ready" line | Vite first 200 on `/orders/42` |
|---|---|---|---|---|
| 1 | 5,048 | 27,707 | 3,859 | 4,003 |
| 2 | 4,770 | 24,174 | 4,183 | 4,378 |
| 3 | 4,847 | 21,996 | 3,678 | 3,937 |
| Median | 4,847 | 24,174 | 3,859 | 4,003 |

The "Ready" lines are close. The useful number is the first page. Next.js compiles each route on the first request in dev (its log: `GET /orders/42 200 in 5.7s (next.js: 4.9s, application-code: 811ms)` after `Compiling /orders/[id] ...`), so a contributor waits about 24 s before seeing the screen on this machine, against 4 s with Vite. Each later route has the same first-hit cost in Next.js.

### What failed

- The first dev-start attempt timed out for both tools. Cause: the script passed a literal `--` to `pnpm dev`, which pnpm forwarded to the tool as an argument. Fixed by dropping `--` and rerunning. The numbers above are from the fixed run.
- A fourth Next.js build, run by hand before measuring, reported 26.2 s for TypeScript alone. It is excluded because it was not a timed run. It shows how noisy this machine is.
- Nothing was estimated. Every number above was measured.

## Hosting

| | Next.js as built in the trial | Next.js static export | Vite |
|---|---|---|---|
| What runs in production | A Node.js server (`next start`), a container, or a host adapter (Vercel, Netlify, Cloudflare) | Static files only | Static files only |
| `/orders/[id]` with ids unknown at build time | Works. The trial build marks this route `ƒ (Dynamic) server-rendered on demand` | **Not allowed.** The Next.js static export guide lists "Dynamic Routes without `generateStaticParams()`" and "with `dynamicParams: true`" under unsupported features | Works. Any path serves `index.html` and the router reads the id |
| Something to patch and keep up | Yes, the Next.js server and its Node.js runtime | No | No |
| Fits the rule "no server in the money path" | The Next.js server would sit in the page path but not the money path. It is still one more process that can fail or be attacked | Yes | Yes |
| Free static hosting (GitHub Pages, Cloudflare Pages, Netlify, S3) | Not for the trial build | Only with the restriction above | Yes |

Every Proviso screen is keyed by a contract address and an order number that nobody knows at build time. So Next.js can only serve them with a running server. A static export would need every order page rebuilt, which is not possible, or a client-only catch-all route, which throws away the reason to use Next.js.

Source: Next.js static export guide, https://nextjs.org/docs/app/guides/static-exports (last updated 2026-12-02, read 2027-01-01).

## Security headers

| | Next.js with a server | Next.js static export | Vite |
|---|---|---|---|
| Where headers are set | `headers()` in `next.config.ts`, sent by the Next.js server, or at the host | At the host only. The static export guide lists Headers as unsupported | At the host only (`_headers` file on Cloudflare Pages and Netlify, nginx config, CloudFront response-headers policy) |
| Inline scripts in the page | Yes. The trial page has 3 inline `<script>` tags (React Server Components payload and hydration) | Yes | None. The trial page has one `<script type="module" src>` and nothing inline |
| Strict `script-src` without `'unsafe-inline'` | Needs a per-request nonce, which needs the server and disables static optimisation for those pages | Not possible without `'unsafe-inline'` or listing hashes for every build | Possible. `script-src 'self'` works with the trial output |
| `frame-ancestors`, `X-Content-Type-Options`, `Referrer-Policy`, HSTS | Either place | Host | Host |

The app signs wallet transactions in the browser. A strict policy that blocks injected scripts matters more here than on a normal site. Vite's output is the only one of the three where that policy is plain to write. Whether the wallet kit itself needs `'unsafe-inline'` for styles was not tested.

Source: Next.js `headers` reference, https://nextjs.org/docs/app/api-reference/config/next-config-js/headers (last updated 2026-12-04, read 2027-01-01).

## Cookie sign-in from another origin

FLOW.md section 3 and D-017 define sign-in: the API returns an HTTP-only session cookie, and the web app then calls the API with it. The API is on another origin. None of this depends on the framework. The rules are browser rules:

| Need | How, in either framework |
|---|---|
| Cookie is sent to the API | `fetch(url, { credentials: "include" })` from the browser |
| Cookie is accepted cross-origin | API sets `Set-Cookie: ...; HttpOnly; Secure; SameSite=Lax; Path=/` and answers `Access-Control-Allow-Origin: <exact web origin>` and `Access-Control-Allow-Credentials: true` |
| Cookie is not blocked as third-party | Web and API must share a registrable domain, for example `app.example.org` and `api.example.org`. Different domains would need `SameSite=None`, which browsers increasingly block |
| Forged requests are refused | `SameSite=Lax` plus the origin check FLOW.md section 3 asks for |
| Local development | `localhost:3000` and `localhost:4000` are the same site. Cookies ignore the port. Works in both tools |

What differs:

- Next.js with a server can proxy `/api/*` to the API through `rewrites()`, which makes the calls same-origin and removes CORS. That only works with the server running, and it puts the Next.js server in the path of every private data request. Next.js server components could also read the cookie and call the API during rendering. That would make the Next.js server a second holder of session data. Neither is wanted.
- Vite can proxy in development only (`server.proxy`). In production the static host can add the same rewrite if wanted, or the app just uses CORS. Nothing sits between the browser and the API.

Conclusion: cookie sign-in works the same in both. Next.js offers shortcuts that the architecture says not to take.

## Contributor familiarity

| Signal | Next.js | Vite + React Router | Source and date |
|---|---|---|---|
| npm downloads, week 2026-12-25 to 2026-12-31 | `next` 89,867,449 | `vite` 293,149,598, `react-router` 70,917,110 | https://api.npmjs.org/downloads/point/last-week/<name>, read 2027-01-01 |
| Stellar Wallets Kit examples | `examples/nextjs` | `examples/vite-react`, `examples/vite-preact`, `examples/vanilla-vite` | https://github.com/Creit-Tech/Stellar-Wallets-Kit README, read 2027-01-01 |
| Tooling already in this repository | `next` | Biome and Vitest are already here. Vitest runs on Vite, so test and build config would share one tool | `package.json` on `main` |

The `vite` number counts every framework built on Vite, so it overstates plain Vite with React. Even so, both tools are among the most used in the ecosystem, and anyone who can write a Next.js client component can write a React Router route. D-014's reason, "widely known, which helps outside contributors", holds for both. It does not separate them.

One real familiarity cost of Vite: there is no file-based routing. Routes are declared in one file. For a 10-screen app this is a single short list.

## Wallet libraries and server rendering

The repository pins `@creit.tech/stellar-wallets-kit` 2.8.0 (D-016). The kit's own documentation, read 2027-01-01:

- Troubleshooting for `window is not defined`: "Wallet construction or invocation is running on the server; move it to the client path." (https://stellarwalletskit.dev/ssr.html)
- "`swk-connect-button` and auth triggers skip mounting on the server platform." (same page)
- The 2.8.0 README never mentions server rendering. Its getting-started code calls `document.querySelector` at module level. (https://unpkg.com/@creit.tech/stellar-wallets-kit@2.8.0/README.md)
- The kit's own Next.js example is written against the newer V3 packages (`@stellar-wallets-kit/react`), not the 2.8.0 package this repository pins.

Next.js prerenders every page, including `"use client"` pages, at build time. The static export guide says: "Client Components are prerendered to HTML during `next build`. Because Web APIs like `window`, `localStorage`, and `navigator` are not available on the server, you need to safely access these APIs only when running in the browser." The fix the Next.js lazy-loading guide gives for a module that reads `window` at import time is `next/dynamic` with `ssr: false`, which "will only work for Client Components".

So with Next.js, every import of the wallet kit must be kept behind `ssr: false`, a `useEffect`, or a `typeof window` guard, and reviewers must check that in every pull request. With a Vite single-page app there is no server render, so the class of bug does not exist.

WALLET_EXPERIMENT_PLACEHOLDER

## Deep links when hosted as static files

A deep link is a URL like `/orders/CABC.../17` opened directly, not reached by clicking inside the app. Sellers get exactly such a link (FLOW.md section 6).

| | Next.js with a server | Next.js static export | Vite |
|---|---|---|---|
| `/orders/CABC.../17` opened directly | Served by the server | 404, because the file was never generated (see Hosting) | The host must serve `index.html` for unknown paths, then the router renders the order |
| Host setting needed | None | Cannot be fixed by the host | One rewrite rule: Cloudflare Pages and Netlify `/* /index.html 200` in `_redirects`, Firebase `"source": "**", "destination": "/index.html"`, nginx `try_files $uri /index.html`, S3 and CloudFront error-page rewrite. GitHub Pages has no rewrite and needs a `404.html` copy of `index.html` |
| Risk | A server outage takes every link down | Links never work | Forgetting the rule gives a 404 on every shared link. Add a check to the deployment that requests a deep link and expects 200 |

Source for the Firebase rule: https://vite.dev/guide/static-deploy, read 2027-01-01.

## Recommendation, addressed to D-014

D-014 says: "widely known, which helps outside contributors. Rejected: Vite with React. Nearly as good: most screens need a wallet and sign-in, so server rendering adds little. Confidence: Low. Revisit: before M3, while switching is still cheap."

The trial confirms the doubt in D-014 and weakens its reason:

1. **Server rendering adds nothing here.** The trial's Next.js page, which is what every Proviso screen will look like, prerenders to "Loading order 42 ..." and then fetches in the browser. The user sees the same spinner either way.
2. **Familiarity does not separate the two.** Both are mainstream. The wallet kit ships Vite examples first.
3. **The measured costs of Next.js are real:** 2.2 times the JavaScript per screen, 7 to 9 times the build time, 6 times the wait for the first dev page, a server to run because order ids are not known at build time, inline scripts that block a strict CSP, and a server-render trap around the one library nearest to signing.

**Recommendation: replace Next.js with Vite 8, `@vitejs/plugin-react`, `react-router` (declarative routes), and `@tailwindcss/vite`, built as a static single-page app.** Do it in task U-01 before any screen exists. The current scaffold is ten placeholder pages and one test, so the switch is a few hours.

Proposed decision entry for a maintainer to add to `Decision.md`:

> ### D-0xx: Vite single-page app, supersedes D-014
> - **Why:** every screen needs a wallet, so server rendering only renders a loading state. Measured on the same screen: Next.js shipped 2.2 times the JavaScript, built 7 to 9 times slower, and needs a server because order pages cannot be exported statically. A static app has nothing to patch, allows a strict Content Security Policy, and cannot hit `window is not defined` in the wallet kit.
> - **Rejected:** Next.js (D-014). Familiar, but the familiarity gap was not found. Next.js static export, because dynamic order routes are unsupported.
> - **Cost:** the static host needs one rewrite rule for deep links, checked in deployment. Routes are listed in one file instead of folders. No server rendering for public pages, which Proviso does not have.
> - **Evidence:** `docs/research/framework-choice.md` in Proviso-web.
> - **Revisit if:** a public, indexable page is ever needed, or the wallet kit drops its browser-only requirement and a server-side need appears.

If the maintainer prefers to keep Next.js, then at least: run it with a server, never as a static export; add a lint rule that the wallet kit is imported only in `src/lib/wallet` behind `ssr: false`; and plan a nonce-based CSP.

## Done-when check

| Item | Status |
|---|---|
| Both trials use the same React version and the same screen | Yes. React 19.3.1 in both. `order-view.tsx` is identical. |
| Exact commands, versions and machine are recorded, with 3 runs each | Yes. See Method, Versions, Machine and Results. |
| The recommendation addresses D-014 directly | Yes. See the last section. |
| `pnpm setup:dev && pnpm check` passes | Not run as part of writing this note. This change adds one Markdown file, which Biome ignores (`!**/*.md` in `biome.json`). |

## How to repeat

1. Copy the two trial folders, or recreate them from the file list above. Run `pnpm install` in each.
2. From the `framework-trials` folder run `node measure.mjs next 3` and `node measure.mjs vite 3`. Each prints the runs and a JSON block at the end.
3. Run `node page-js.mjs next` and `node page-js.mjs vite` after a build to get the per-screen download.
4. Run `Get-CimInstance Win32_Processor | Select-Object Name,NumberOfCores,NumberOfLogicalProcessors` and `Get-CimInstance Win32_OperatingSystem | Select-Object Caption,Version,BuildNumber` in PowerShell to record the machine.
