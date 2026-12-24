# laravel.logging

Writes `std.Log` lines to standard error, standard output and daily files, as text or JSON, tagged with the work and context they belong to.

```blood
namespace app

fn publish(post: u64) needs { laravel.context.Context, std.Log } {
    laravel.context.add("tenant", "acme")
    std.Log.info("Post published", [.Uint("post.id", post)])
}

pub fn main() -> i32 needs { std.sys.Clock, std.sys.Env, std.sys.Fs, std.sys.Stdio } {
    let settings = laravel.logging.Settings {
        logging: laravel.config.Logging {}, local: true, colors: laravel.logging.Colors.detect(),
    }
    try {
        provide { laravel.logging.Logger.Channels(settings) } {
            let work = laravel.logging.Work.command("posts:publish")
            provide { laravel.context.Context.Scoped(laravel.context.Values {}), laravel.logging.Logger.In(move work) } { publish(42) }
        }
        0
    } catch { e => {
        std.sys.Stdio.eprintln(e.describe())
        1
    } }
}
```

It writes `2026-11-25T15:02:58.476885Z  INFO command{command="posts:publish"}: app: Post published post.id=42 tenant="acme"`.

- `Logger.Channels(settings)` writes to the channels of the `logging` config section. Provide it once, around the application.
- `Logger.In(work)` tags the lines of one request, command or job. Provide it with that work's `Context.Scoped`.
- `Logger.Printed` marks an error that the console showed already, so the terminal doesn't show it twice.
- To send lines elsewhere too, write a `Logger` layer that needs `Logger` and passes each `Line` on.

## Ported

- The `stderr`, `stdout` and `daily` channels, several at once, each with its own level and format
- Levels and filters such as `info,laravel::cache=debug`
- Daily files named `laravel.YYYY-MM-DD.log`, in UTC, keeping the newest `LOG_DAILY_DAYS`
- The text and JSON formats, with requests, commands, jobs, scheduled tasks, ticks, workflows and their steps, context values, and a reported error's type and causes
- Short lines for finished requests in a local terminal, and `FORCE_COLOR` and `NO_COLOR`

## Differences

- A line without a target, as `std.Log.info` writes, has the target `app`.
- Lines are written at once, not by a background thread, so a slow disk or terminal slows the work that logs.
- A newline or another control character in a message is escaped in text lines.
- The application's own spans are `Work.new(kind)` with `Logger.In`. `std.Log.span` writes nothing, since Blood doesn't tell a layer which span a line is in.

## Not ported

- The `laravel-cloud-socket` channel: listing it stops the application at startup, rather than losing its lines.
- OpenTelemetry export. A line does carry `trace_id` and `span_id` when the caller passes a span context.
- An error's `location`: Blood errors don't hold one.
