# laravel.task

Runs work at once, with a time limit, after a pause, beside a request or at an interval.

```blood
namespace app

fn main() -> i32 needs { std.sys.Clock, std.sys.Stdio, std.tasks.Tasks } {
    let names = ["laravel", "blood"]
    provide { laravel.task.Sleeper.Live } {
        let greetings = laravel.task.map<str, laravel.Error>(names.len(), 5) { i =>
            let _ = try laravel.task.sleep(laravel.time.milliseconds(10))
            .Ok("Hello, ${names[i]}")
        }
        if greetings is .Ok(all) { for line in all { let _ = try std.sys.Stdio.write_out("$line\n") } }
    }
    0
}
```

`timeout` fails with a 504 whose kind is `TimedOut`:

```blood
let rates = laravel.task.timeout<str>(laravel.time.seconds(3)) { try fetch_rates() }?
```

Rust's `join!`, `try_join!` and `select!` are Blood's `all { .. }` and `race { .. }`. A task forked in a
request shares its context.

## Ticks

A tick is a name in a list, and a layer of `TickWork` matches on the name:

```blood
let ticks: Vec<Tick> = [
    Tick.every("flush-view-counts", laravel.time.seconds(10)).run_on_shutdown(),
    Tick.every("flags:refresh", laravel.time.minutes(1)).immediately().jitter(laravel.time.seconds(5)),
]
laravel.task.with_ticks(ticks, server.shutdown_timeout) { serve() }?
```

A failed tick is reported and runs again after its interval. A test runs one with
`TickWork.run("flush-view-counts")`.

## Background work

`background("send-welcome", user.id)` answers at once. A layer of `BackgroundWork` matches on the
job's name, and `with_background(4, server.shutdown_timeout) { serve() }` runs the jobs beside the
server. The job carries a copy of the context's values. It lives in memory only: use a queued job
for work that must happen.

## Testing

`Sleeper.Fake` returns at once and records each pause for `slept()`. `Sleeper.FakeTravel` also moves
the clock of `laravel.time.Travel.Clock`.

## Ported

- `map`, `timeout`, `sleep`, and the sleep fake with and without travel
- Ticks: names, `immediately`, `jitter`, `run_on_shutdown`, their checks and messages
- Background work: reported failures, the 503 during shutdown, and the wait at shutdown

## Not ported

- `map` over items and its unlimited concurrency: Blood doesn't let a closure that runs on other
  threads call another closure, so `map` passes the index, and it runs at most 64 at once.
- `spawn` and `spawn_blocking`: a Blood task can't outlive its `scope`. Use `fork`, or `background`.
- Callbacks passed to `background` and `every`: Blood can't store a closure, hence the names.
- `when` and `Host`: leave a tick out of the list of a process that doesn't need it.
- Cutting off work that never waits: Blood cancels a task only where it waits.
- Reporting panics: a trap ends the process.
- The `tick` log span: give the run a `Logger.In(Work.tick(name))` in the layer of `TickWork`.
