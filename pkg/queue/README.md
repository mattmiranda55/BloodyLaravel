# laravel.queue

Runs work outside a request: jobs, workers, retries, chains and batches.

A job is a struct. Its attribute has its name and its options:

```blood
@derive(std.Json, laravel.queue.Job)
@laravel.queue.Job(name: "podcasts.process", queue: "podcasts", tries: 3, backoff: "10s, 1m", timeout: "2m")
pub struct ProcessPodcast { podcast: i64 }
```

Your `Jobs` layer runs each job by its name:

```blood
layer Jobs.App: laravel.queue.Jobs needs { laravel.errors.Reporter } {
    fn registered() -> Vec<laravel.queue.Registered> { [laravel.queue.registered<ProcessPodcast>()] }

    fn run(mut attempt: laravel.queue.Attempt) fails { laravel.Error } {
        let values = attempt.values.clone()
        provide { laravel.context.Context.Scoped(values), laravel.context.FinishCallbacks.None } {
            laravel.queue.in_context(mut attempt) { mut attempt =>
                match attempt.name {
                    "podcasts.process" => process(attempt.job<ProcessPodcast>()?)?
                    _ => fail attempt.unknown()
                }
            }?
        }
    }
}
```

Dispatch it, and run a worker with `queue:work`:

```blood
laravel.queue.dispatch(ProcessPodcast { podcast: 7 })?
laravel.queue.job(ProcessPodcast { podcast: 7 })?.on_queue("urgent").delay(laravel.time.minutes(5)).dispatch()?
laravel.queue.chain(ProcessPodcast { podcast: 7 })?.then(NotifyListeners { podcast: 7 })?.dispatch()?
let id = laravel.queue.batch()?.add(ProcessPodcast { podcast: 7 })?.then(laravel.queue.callback("done", 7i64)?).dispatch()?
```

In a test, provide `Queue.Fake` and check with `assert_pushed<ProcessPodcast>()`.

## Ported

- The payload, in the Rust framework's format, with the context's values.
- `Queue.Sync`, `Queue.Memory`, `Queue.Database` (SQLite and PostgreSQL), `Queue.Discard` and `Queue.Fake`. The database layer also serves the `discard` connections.
- Delays, tries, backoff, `retry_for`, timeouts, unique jobs, rate-limited jobs, and `Attempt.release`, `delete` and `fail_with`.
- Failed jobs, with the `Jobs.failed` hook, `FailedJobs.Database` and `FailedJobs.Discard`.
- Chains of jobs with a failure callback. Batches of jobs with `then`, failure and `finally` callbacks, cancelling, and adding jobs.
- `queue:work`, `queue:clear`, `queue:failed`, `queue:retry`, `queue:forget` and `queue:flush`, in the `Commands.Queue` layer.

`laravel.queue.create_tables(config)` creates the tables, for a migration.

Good to know:

- A job that never waits can't be interrupted, so its timeout only takes effect when it next waits.
- A trap in a job stops the worker. The job runs again once its reservation lapses, if it has tries left.
- A worker runs one job at a time, as a `sql.Db` can't be shared between tasks. Run several processes for more.

## Left out of the proof of concept

- The Redis, SQS and cloud drivers, MySQL and failover connections.
- Debouncing, deduplication, `max_errors`, and pausing or restarting workers from another process.
- Dispatching after a commit. A job pushed to the `database` queue inside a transaction on the same database already joins it.
- Job middleware, job events and encrypted payloads.
- Batches inside chains and chains inside batches. A payload that has a batch in its chain fails with an error.
- `queue:monitor`, and pruning or retrying whole batches.
