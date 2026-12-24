# laravel.errors

Reports failures and lets the caller carry on. `laravel.Error` itself is in `pkg/core/error.blood`.

```blood
namespace app

fn recommendations() -> Vec<str> fails { laravel.Error } {
    fail laravel.Error.msg("the recommendation service is down")
}

/// The page shows without its recommendations when the service is down.
pub fn page() -> str needs { laravel.errors.Reporter } {
    let names = laravel.errors.report_error(try recommendations()) ?? []
    "Recommended: ${names.len()}"
}

pub fn main() needs { std.Log, std.sys.Stdio } {
    provide { laravel.errors.Reporter.Log } { std.sys.Stdio.eprintln(page()) }
}
```

`Reporter.Log` writes to `std.Log`, so provide a log layer to see the line.

To send failures to an error tracker too, wrap the layer:

```
pub layer Reporter.Tracker: laravel.errors.Reporter needs { laravel.errors.Reporter, Tracker } {
    fn record(error: laravel.Error) {
        Tracker.send(error)
        laravel.errors.Reporter.record(error)
    }
}
```

## Ported

- `report`, which skips errors with a status below 500, and `report_error` for a `Result`
- `public_message`
- `Reporter.Log`: the error's message, `type` and `causes` in an `error` line for `laravel::errors`
- `Reporter.Except(kinds)` for `dont_report`
- `Reporter.Fake` with `reported`, `assert_reported`, `assert_not_reported` and `assert_nothing_reported`

## Not ported

- Panics as errors: a trap in Blood ends the process, so there's nothing to catch and report.
- Locations, backtraces and `capture_backtraces`: `laravel.Error` doesn't hold where it was made.
- `errors.status::<T>()` and `#[status]`: an error is one struct that carries its status, so set it with `laravel.Error.new(status, message)`.
- `render`, `respond` and `dont_flash`: they work on requests and responses, which belong to `laravel.http`.
- Laravel Cloud's error monitoring: it describes the current HTTP request, which the core doesn't have.
