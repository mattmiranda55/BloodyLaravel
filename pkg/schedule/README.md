# laravel.schedule

Runs tasks at set times, from one process or from cron.

List the tasks in a `Schedule` layer, which also runs each one by its name:

```blood
layer Schedule.App: laravel.schedule.Schedule needs { sql.Db } {
    fn tasks() -> Vec<laravel.schedule.Task> {
        [
            laravel.schedule.call("prune-tokens").daily_at("02:30").without_overlapping(),
            laravel.schedule.command("emails:send --force").weekdays().hourly(),
        ]
    }

    fn run(task: str) fails { laravel.Error } {
        match task {
            "prune-tokens" => prune_tokens()?
            _ => fail laravel.schedule.unknown_task(task)
        }
    }
}
```

Provide `laravel.schedule.Commands.Schedule(config.app.env)` inside the layer with your own commands. Then run `schedule:work`, or run `schedule:run` every minute from cron.

## Ported

- Tasks that the application runs by name, and its console commands.
- Frequencies from every minute to yearly, `cron`, `between`, `unless_between` and `environments`. As in Laravel for Rust, two restricted days are joined by "or".
- `without_overlapping`, with a lock in the application's cache.
- `schedule:run`, `schedule:work`, `schedule:list` and `schedule:clear-cache`.

`timezone` is an addition: Laravel for Rust runs every task in UTC, which is still the default here.

Good to know:

- Tasks run one after another, in the order they're listed. `schedule:work` runs in one process, so a task that came due while others ran starts once they end, up to an hour late. Dispatch a job for long work.
- A trap in a task stops the scheduler, and leaves the task's overlap lock held until it expires. `schedule:clear-cache` releases it.
- A command task prints to the scheduler's console.

## Left out of the proof of concept

- Repeats within a minute, such as `every_second`, and `schedule:interrupt`.
- `on_one_runner`, `blocking` and `use_cache`.
- `when`, `skip`, `before`, `after`, `on_success` and `on_failure`, and the task events. Check a condition or do the extra work in `Schedule.run`.
- Scheduled jobs as a kind of task. Dispatch the job in `Schedule.run`.
- External programs and shell commands as a kind of task, and output files. Run them in `Schedule.run` with `laravel.process`.
- `schedule:list --json`.
- `W` and `#` in cron expressions, which Blood's cron parser doesn't read. `L` works alone, as the last day of the month.
