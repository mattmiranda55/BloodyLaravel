# The starter application

A Laravel application in Blood, ported from [`laravel/rust`](https://github.com/laravel/rust): a welcome page with Inertia and React, one API route, a user model, sessions, a cache, a queue and a schedule.

## Run it

You need Blood 0.0.22, Clang 16 or newer, and PostgreSQL. Run every command in this directory, since the application looks for `.env`, `resources`, `public` and `storage` where it starts.

```sh
cd skeleton
cp .env.example .env            # then set DATABASE_URL to a database that exists
blood run . -- key:generate
blood run . -- migrate
blood run . -- serve            # http://127.0.0.1:8000
```

SQLite works too: set `DB_CONNECTION=sqlite` and `DATABASE_URL="sqlite://database/database.sqlite?mode=rwc"`.

The welcome page works right away: like PHP's Laravel, it has its styles in the page until npm has built the assets (`resources/views/welcome.html`). Other pages need the build, and fail with `Vite manifest not found` without it.

```sh
npm install
npm run build
npm run dev                     # instead: the server, the queue worker and Vite, restarted when files change
```

`blood run . -- list` shows every command. Others are `db:seed`, `queue:work`, `schedule:work`, `route:list`, `cache:clear` and `inspire`.

Run the tests from the directory above with `blood test skeleton`, or here with `blood test .`. They use a database, a cache and sessions in memory, and no `.env`.

## Where things are

| Path | What |
|---|---|
| `src/main.blood` | Starts the process: configuration, and what the whole process shares |
| `src/app.blood` | What each request, command and job gets, and the order of the middleware |
| `src/config.blood` | Configuration that `.env` doesn't set, such as CORS |
| `src/routes/` | Web, API and broadcast channel routes. A route names an action |
| `src/http/handlers/` | `handlers.blood` runs the action that a route names |
| `src/http/middleware/` | What every page shares, and an example of a middleware |
| `src/models/` | The `User` model with its factory, and how signing in finds users |
| `src/{events,listeners,jobs}.blood` | Events, what happens after them, and queued jobs |
| `src/console/` | The `inspire` command and the schedule |
| `database/` | Migrations and seeders |
| `tests/application_tests.blood` | The application as tests run it |

To add a page: name an action in `src/routes/web.blood`, add it to the `match` in `handlers.blood`, and put its component in `resources/js/pages`.

## Common additions

**Pagination** needs the request's address, for the links to other pages:

```blood
fn list_users(request: laravel.http.Request) -> laravel.http.Response
    needs { sql.Db, laravel.model.Events, laravel.lang.Translator, std.sys.Clock, laravel.context.Context }
    fails { laravel.Error }
{
    let page = provide { laravel.pagination.Location.Of(request) } { User.query().order_by(User.c().id).paginate(15)? }
    laravel.http.Response.json(page)
}
```

Add the services that a handler needs to the `needs` of `Handlers`.

**API tokens** aren't set up, because the starter has no table for them. Add a migration that calls `laravel.auth.create_tokens_table()`. In `app.blood`, provide `laravel.auth.AccessTokens.Database(prefix)` before `laravel.auth.Guard.Session` and `laravel.auth.Guard.Tokens` after it, and `laravel.auth.Commands.Auth` for `auth:prune-tokens`. `pkg/foundation/auth_tests.blood` has a whole application that does.

**Permissions**: replace `laravel.auth.Gate.None` in `app.blood` with your own layer.

## Before you put it on a server

- Blood is pre-alpha, and its cryptography and TLS are unaudited. Don't run this in production.
- **The client's address is unknown without a proxy.** Blood's server doesn't tell it to the application, so throttling by client counts all clients together. Put a proxy in front, and set `PROXIES` in `src/app.blood` to `["*"]`, with its type `[str; 1]`. Listing the proxy's own address has no effect, because the server can't tell that the request came from it. Only use `*` when clients can't reach this server directly: otherwise they can claim any address.
- The server works on as many requests at once as it has worker threads: two per processor and at least 8, or what `SERVER_WORKERS` says. Further requests wait.
- On SQLite, the threads share one connection. A query waits for other requests' queries and transactions, and fails after SQLite's busy timeout. Use PostgreSQL for more than a little traffic.
- It listens on IPv4 only.
- Email queued inside a database transaction may go out before the commit, unless the `database` queue uses the same connection as the transaction.
- With `QUEUE_CONNECTION=sync`, a job or a listener can't dispatch another of the application's jobs. Use the `database` queue for that.

## Not ported

- `services.rs`, which configured Sentry, and settings of features that aren't ported: SMS, Slack, SQS and OpenTelemetry.
- Server-side rendering of pages (`build:ssr`).
- `make:` commands.

The JavaScript comes from the Rust starter. `npm run build` works, and the welcome page was tried in Chromium. `npm run dev` wasn't tried.

## License

MIT. See [`LICENSE.md`](LICENSE.md).
