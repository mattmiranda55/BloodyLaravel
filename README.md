# BloodyLaravel

[Laravel for Rust](https://github.com/laravel/rust), rewritten in [Blood](https://github.com/anomalyco/blood).

- `pkg/`: the framework, ported from [`laravel/rust-framework`](https://github.com/laravel/rust-framework)
- `skeleton/`: the starter application, ported from [`laravel/rust`](https://github.com/laravel/rust)

Blood is pre-alpha, and its cryptography and TLS are unaudited. **Don't run this in production.**

This is a proof of concept: it ports what a typical application uses.

- **In scope:** configuration, console, database, models, validation, views, routing, sessions, cache, HTTP client, queues, scheduling, events, local storage, authentication and authorization, Inertia, mail, and testing
- **Left out:** S3, SMS, Slack, social login, search, AI, workflows, feature flags, and the Reverb server

## Use it

You need Blood 0.0.22 and Clang 16 or newer.

```sh
blood check                 # the whole workspace
blood test pkg/core         # one package: testing them all at once takes a lot of memory
```

To run the starter application on SQLite, as its [README](skeleton/README.md) describes:

```sh
cd skeleton
cp .env.example .env        # then set DB_CONNECTION=sqlite and DATABASE_URL as in the README
blood run . -- key:generate
blood run . -- migrate
blood run . -- serve        # http://127.0.0.1:8000
npm install && npm run build   # for the React page; a plain one shows without it
```

Some tests also run on real servers when `LARAVEL_TEST_POSTGRES_URL` or `LARAVEL_TEST_REDIS_URL` names a disposable one. They delete what's in it.

## Limits

- The server works on as many requests at once as it has worker threads: 8 or more, set with `SERVER_WORKERS`. On SQLite they share one connection, so queries take turns. A queue worker does one job at a time.
- The application doesn't know a client's address without a proxy, so guests share one rate limit.
- Streamed responses are sent whole.
- There's no MySQL, because Blood has no driver for it.

[`AGENTS.md`](AGENTS.md) explains how Laravel's Rust APIs map to Blood. Each package's `README.md` lists what is ported and what isn't.

## License

MIT, like both projects it builds on. See [`LICENSE.md`](LICENSE.md).
