# laravel.config

Reads `.env` files and environment variables into typed configuration sections, and reports every invalid variable at once.

```blood
namespace app

@derive(laravel.config.Section)
pub struct Services {
    @laravel.config.Section(env: "STRIPE_KEY", required: true)
    pub stripe_key: str
    @laravel.config.Section(env: "SERVICES_TIMEOUT", seconds: true)
    pub timeout: laravel.time.ExactDuration = laravel.time.ExactDuration.from_seconds(10)
}

pub fn main() -> u8 needs { std.sys.Env, std.sys.Fs, std.sys.Stdio } {
    let env = laravel.config.Env.from_process()
    let config = laravel.config.Config.from_env(mut env)
    let services = Services.from_env(mut env)
    try { env.validate()? } catch {
        laravel.config.InvalidEnv { problems } => {
            for problem in problems { std.sys.Stdio.eprintln(problem) }
            return 1
        }
    }
    std.sys.Stdio.eprintln("${config.app.name} calls Stripe for up to ${services.timeout.as_seconds()} seconds")
    0
}
```

## Ported

- `Env`: `from_process` (with `.env`), `from_testing_dir` (with `.env.testing`), `from_pairs`, `get`, the typed reads `get_bool`, `get_u16`, `get_u32`, `get_u64`, `get_i64`, `get_f64`, `get_seconds`, `get_minutes`, `get_list` and `get_as<T>`, `require`, and `validate`, which fails with `InvalidEnv` naming every problem
- `.env` files: quotes, escapes, comments, `export`, multi-line values and variable expansion
- `@derive(Section)`, with the attributes `env`, `fallback`, `required`, `seconds`, `minutes` and `separator`
- `Config`, with every section of the framework: `app`, `broadcasting`, `cache`, `cloud`, `cors`, `database`, `features`, `filesystems`, `hashing`, `inertia`, `logging`, `mail`, `opentelemetry`, `queue`, `redis`, `reverb`, `server`, `session`, `slack`, `sms`, `social` and `workflow`, with their variables and defaults
- `Settings`, the service that holds the running application's configuration, and `current()`, which reads it
- Showing a section never prints its keys, passwords or tokens

## Not ported

- `config.set`, `config.get::<T>()` and `config.section::<T>()`, which find a section by its type. Blood has no type-keyed map, so an application keeps its own sections in a struct of its own.
- Section discovery by crate, for the same reason: call each section's `from_env`.
- `DriverSettings`, arbitrary settings stored in a `Custom` driver. A `Custom` value carries the driver's name, and the layer that implements the driver takes its settings.
- `password_provider` on database connections, a stored closure. Blood closures can't be stored.
- `#[env(with = function)]`. Write a `from_env` for your section that calls `laravel.config.Section.from_env<YourSection>(mut env)` and then changes the fields, as `Server.from_env` does.
- MySQL and MariaDB connection options. A MySQL URL is kept as written.
