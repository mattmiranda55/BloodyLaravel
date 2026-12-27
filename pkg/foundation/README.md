# laravel.foundation

Composes the other packages into an application, and adds the commands every application has.

[`skeleton/src`](../../skeleton/src) is the whole example. In short, `main` provides what the process shares, and a layer gives each request a scope of its own:

```blood
/// `Http` in short: what the handlers need goes before them, and the middleware goes around them.
layer Http: http.App needs { laravel.foundation.Services } {
    fn routes(mut b: http.RouterBuilder) fails { http.RouteConflict } { laravel.http.accept_paths(mut b)? }

    fn handle(mut req: http.Request) -> http.Response {
        let arrival = laravel.foundation.Arrival.of(req)
        provide {
            laravel.context.Context.Scoped(laravel.context.Values {}), laravel.logging.Logger.In(arrival.work()), laravel.foundation.Defaults,
            ..,
            Handlers, laravel.http.Kernel.Dispatch, laravel.foundation.WebMiddleware(laravel.auth.Pages {}),
            laravel.http.Kernel.Routing, laravel.foundation.PublicFiles, laravel.foundation.GlobalMiddleware(arrival, []),
            laravel.http.App, laravel.foundation.RequestLog(arrival)
        } { http.App.handle(mut req) }
    }
}
```

Layers of the same service wrap each other in the order they're listed, from the inside out. Middleware has to be in the `provide` itself: a `bundle` doesn't keep its order.

## Ported

- **Configuration to layers**: `database(config)`, `encrypter(app, args)`, `Configured` (the cache and session stores that the configuration names), `QueueConnections` (`sync`, `database` or `discard`) and `BatchTables`. `NoDatabase(reason)` stands in when there's no usable database.
- **Bundles**: `Services` is what the process shares, and `Defaults` is what a scope gets when the application has none of its own.
- **Requests**: `Arrival`, `RequestLog(arrival)`, `WebMiddleware(pages)` with sessions, cookies, forgery protection, signed URLs, authentication, throttling and authorization, `GlobalMiddleware(arrival, proxies)`, and `PublicFiles` for `public`.
- **Threads**: `serve` answers requests on `SERVER_WORKERS` threads. The application writes the layer of `Workers`, which provides each thread's services and calls `requests.answer()`. `Workers.support` is a thread more, for what only one can hold. `shared_connection_of(database)` and `pool_of(database)` are the connections that threads share.
- **Jobs and events**: `Dispatching` queues jobs and dispatches events, and runs both at once on `sync`. `NoJobs` is for an application without jobs.
- **Authentication email**: `AuthMail` queues password reset and verification emails, encrypted, since their links are secrets. `add_views(mut views)` registers their templates.
- **Commands** (`Commands.BuiltIn`): `serve`, `about`, `key:generate`, `route:list`, `event:list`, `migrate`, `migrate:fresh`, `migrate:status`, `db:seed`, `db:wipe`, `cache:clear`, `cache:prune` and `lang:publish`. `list` and `help` come from `laravel.console`.
- `Tty`, the terminal through the `stty` program. Blood refuses `std.sys.Tty.Live` in a program whose server or worker shares layers between threads.
- `quote()`, for `inspire`.

## Not ported

- An `Application` builder with stored providers and callbacks. Blood can't store closures, so an application lists its layers.
- `auth:prune-tokens` isn't among the built-in commands, because it needs a tokens table that applications don't have by default. Add `laravel.auth.Commands.Auth`.
- Redis sessions and Redis and SQS queues, custom and failover stores: left out of the proof of concept. Choosing one fails with a message that names it.
- `migrate --database`, `--prune`, schema dumps, and creating a missing database: left out of the proof of concept.
- `make:` commands: left out of the proof of concept.
- `down` and `up`, and `storage:link`: Laravel for Rust doesn't have them.
- Requests whose path has encoded slashes and more than 16 segments get a 400 or 404, a limit of Blood's router.
- Listening on IPv6: Blood's server binds IPv4 addresses only. `::` listens on every IPv4 address.
- `Server.body_timeout`: Blood's server has no limit of that kind.
- The path of `/reset-password/{token}` is in the request log, as in Laravel for Rust.
