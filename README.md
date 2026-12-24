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
blood check
blood test pkg/core
```

[`AGENTS.md`](AGENTS.md) explains how Laravel's Rust APIs map to Blood. Each package's `README.md` lists what is ported and what isn't.

## License

MIT, like both projects it builds on. See [`LICENSE.md`](LICENSE.md).
