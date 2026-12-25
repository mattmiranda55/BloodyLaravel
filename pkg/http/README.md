# laravel.http

Routing, requests, responses, middleware, sessions, CSRF protection, URLs and error pages, over Blood's `http` server.

```blood
layer AppRoutes: laravel.http.Routes {
    fn map(mut route: laravel.routing.Router) {
        route.health = "/up"
        route.web { route => route.get("/users/{user}", "users.show") }
        route.api { route => route.post("/users", "users.store") }
    }
}

layer AppHandlers: laravel.http.Handlers needs { laravel.validation.Validator } {
    fn call(action: str, mut request: laravel.http.Request) -> laravel.http.Response fails { laravel.Error } {
        match action {
            "users.show" => laravel.http.Response.text("user ${request.param_id("user")?}")
            "users.store" => laravel.http.Response.json(request.validate<NewUser>()?)
            _ => fail laravel.Error.msg("no handler for `$action`")
        }
    }
}
```

A route names an action, and `Handlers.call` matches on it. Middleware is a layer around `Kernel`. The full stack is in `readme_tests.blood`, which runs; `App` is the `http.App` that `http.serve` and `http.call_req` take.

List middleware in `provide` itself, from the handler outwards. A `bundle` doesn't keep the order of layers that wrap the same service.

```blood
Kernel.Dispatch, CacheHeaders, ThrottleRequests, ValidateSignature,
laravel.session.PreventRequestForgery(app, session, laravel.session.Forgery {}),
laravel.session.StartSession(app, session), EncryptCookies([]),
Kernel.Routing,
SpoofMethods, ConvertEmptyStringsToNull([]), TrimStrings([]), HandleCors(cors), SecurityHeaders,
laravel.session.CookieDefaults(app, session), TrustHosts(app, []), TrustProxies([]), AssignRequestId
```

Layers inside `Kernel.Routing` see the matched route and act on the names in its middleware list. Those outside see every request.

| To | Call |
| --- | --- |
| read input | `request.input(path)`, `.text(name)`, `.query(path)`, `.json<T>()`, `.param(name)`, `.param_id(name)`, `.files` |
| validate it | `request.validate<T>()`, `.validate_with<T>(rules)`, `.validate_query<T>()` |
| use the session | `request.session.get<T>(key)`, `.put`, `.flash`, `.pull`, `.forget`, `.regenerate()`, `.invalidate()`, `.token()` |
| render a view | `request.view(laravel.view.View.new("users.show", data))` |
| paginate | `provide { laravel.pagination.Location.Of(request) } { query.paginate(15)? }` in the handler |
| redirect | `Redirect.to(path)`, `.route(name, params)`, `.back()`, then `.with(key, value)`, `.with_errors(errors)` |
| build URLs | `laravel.url.to(path)`, `laravel.url.route(name, params)`, and the signed and temporary ones in `url/signed.blood` |

Invalid input answers JSON clients with a 422. A browser goes back to the form, with the errors and what was typed in the session. Password fields and files are never kept.

## Ported

- Routes: every verb, `any`, groups, prefixes, names, domains, constraints, optional and wildcard parameters, resources, redirects, view routes, fallbacks, the health check and `route:list`'s data.
- Requests: query, form, JSON and multipart input, cookies, content negotiation, client address and scheme.
- Responses: text, HTML, JSON, redirects, files with ranges, downloads and cookies.
- Middleware: trusted proxies and hosts, CORS, request IDs, security headers, method spoofing, input cleaning, cookie encryption, cache headers, signed URLs and throttling.
- Sessions in memory, files, cookies and a SQLite or PostgreSQL table (`laravel.session.create_table()`), with flash data and CSRF protection.
- Error pages in HTML and JSON, and a plain debug page with the error's causes.

## Differences

- `laravel.pagination.Location.Of(request)` goes around the query in each handler. A layer keeps the services it was built with, so the kernel can't provide a new one to `Handlers` for each request.
- Blood's server doesn't tell an application the peer's address. `request.ip()` and per-client throttling need a proxy in front and `TrustProxies(["*"])`. Only do that when clients can't reach the server directly.
- `App` sends a streamed or server-sent-event response once all of it is written.
- Blood refuses paths with a segment that is empty or ends in a dot or a space, and those deeper than 16 segments with `%2F` in them, with its own 400.

## Left out of the proof of concept

- Precognition, Redis and cache-backed sessions, and live streaming through `http.Exchange`.
- Source excerpts and backtraces on the debug page, and the application's own `errors.404` views. An `Errors` layer can render those.
- Static files from `public/` and `vendor` assets. `Response.file` serves single files.
- `{post:slug}` columns in URLs that templates build.
- Request timeouts, since a running handler can't be cancelled, and maintenance mode, which the Rust framework doesn't have either.
