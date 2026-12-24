# Porting Laravel for Rust to Blood

The framework lives in `pkg/<name>`, namespace `laravel.<name>` (`pkg/core` is plain `laravel`). Target compiler: Blood 0.0.22.

## How Rust maps to Blood

| Laravel for Rust | Here |
|---|---|
| `laravel::Error`, `abort(404)?` | `fails { laravel.Error }`, `fail laravel.abort(404)` |
| Async functions | Plain functions. Concurrency is `scope`, `fork`, `race` |
| Container, facades, drivers behind `dyn` | A `service` with one `layer` per driver: `Store.Memory`, `Store.Database` |
| Fakes (`queue::fake()`) | A `.Fake` layer that records calls, plus assertion functions |
| Stored closures (handlers, jobs, listeners, commands) | A name in a table, and a `service` whose layer the application writes with a `match` on that name. See `pkg/http/kernel.blood` |
| Middleware | A layer that wraps the service: `layer Csrf: Kernel needs { Kernel }` |
| Derive and attribute macros | A trait with `@deriver` over `std.meta`. See `pkg/sql/derive` in the Blood repository |
| `Arc<Mutex<T>>`, task locals | `Shared<Mutex<T>>` inside a layer |
| Config sections | A plain struct with defaults and a `from_env(mut env: laravel.config.Env)` companion, in `pkg/core/config` |

## Rules

- This is a proof of concept. Port what a typical application uses and leave out the long tail, but what ships must work and be tested.
- Keep Laravel's names, defaults, messages, table schemas and wire formats. Behavior comes from the Rust source and its tests.
- Port the matching Rust tests next to the code as `*_tests.blood`. A test must be able to fail for a real reason.
- Never fake a feature. If Blood can't do something, leave it out and list it under "Not ported" in the package's `README.md` with the reason.
- Use Blood's packages (`http`, `sql`, `redis`, `regex`, `jwt`, `time`) before writing your own.
- Write `pub` on exports and `priv` on everything else. Document exports with `///`.
- Files stay focused: one concept each, usually under 500 lines.
- Untrusted map keys (headers, form fields, query parameters) go in `std.SecureMap`.
- A trap in a handler kills the server. On request data use operations that fail (`get`, `checked_add`), not ones that trap (`v[i]`, `+` on unbounded values).
