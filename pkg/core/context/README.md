# laravel.context

The state of one request, command or job: values for its log lines, memoized results, and work to run when it finishes.

```blood
namespace app

fn user_count() -> u64 needs { laravel.context.Context } fails { laravel.Error } {
    laravel.context.once<u64>("users.count") { .Ok(42) }?
}

pub fn handle(tenant: str) -> u64 needs { laravel.context.Context } fails { laravel.Error } {
    laravel.context.add("tenant", tenant)
    laravel.context.on_finish("remove_upload", "/tmp/import-1")?
    user_count()?
}

/// The work that `on_finish` names.
pub layer Callbacks.App: laravel.context.FinishCallbacks {
    fn call(callback: laravel.context.Callback) fails { laravel.Error } {
        match callback.name {
            "remove_upload" => { let _path = callback.input<str>()? }
            name => fail laravel.Error.msg("unknown finish callback `$name`")
        }
    }
}

pub fn main() -> i32 needs { std.Log, std.sys.Stdio } {
    provide { laravel.errors.Reporter.Log, laravel.context.Context.Scoped(laravel.context.Values {}), Callbacks.App } {
        let count = laravel.context.run<u64>() { handle("acme")? } catch { _ => return 1 }
        std.sys.Stdio.eprintln("$count")
        0
    }
}
```

Provide a new `Context.Scoped` for each request or job. Tasks forked inside it share it. A queued job starts with `Context.Scoped(values)`, where `values` is what `laravel.context.values()` answered where it was dispatched, stored as JSON.

## Ported

- `add`, `add_hidden`, `get`, `get_hidden`, `has`, `forget`, `forget_hidden`, `all`, `values`, `locale` and `set_locale`
- `once` and `once_for`. Calls that run at the same time share one computation, and failures are remembered.
- `on_finish` and `on_finish_for`, run by `run` or `finish`

## Differences

- `once` takes a key, since Blood has no caller location to tell two calls apart, and keeps the value as JSON.
- `once`'s block answers a `Result`: write `try` before a call that can fail.
- A finish callback is a name and an input, not a closure, since Blood can't store closures.
- `on_finish` fails after the context has finished, where the Rust framework panics.

## Not ported

- `Context.current` and panics outside the application: a function that uses the context says so in `needs`, and the compiler checks it.
- The current request, route and origin, and a response body that streams in its context: they belong to `laravel.http`.
- Cutting work off at the shutdown deadline: it belongs to the server.
