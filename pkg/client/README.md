# laravel.client

Outgoing HTTP requests with timeouts, retries and fakes, over Blood's `http.Client`.

```blood
// main, around the application. Http.Live also needs a std.Log layer.
provide { std.sys.Host, std.tasks.Tasks = std.tasks.PoolTasks, http.DnsLookup, http.Client.Live } {
    provide { laravel.client.Http.Live(laravel.client.Options {}) } { serve()? }
}

// Anywhere that has `needs { laravel.client.Http }`
let user = laravel.client.get("https://api.github.com/users/{login}")
    .url_parameters([("login", login)])
    .token(token)
    .retry(3, laravel.client.Backoff.exponential(std.time.millis(100)))
    .send()?
    .json<GitHubUser>()?

// Tests
provide { laravel.client.Http.Fake } {
    laravel.client.prevent_stray_requests()
    laravel.client.fake("api.github.com/*", laravel.client.response().json(user))
    sync_user("taylorotwell")?
    laravel.client.assert_sent { request => request.has_header("authorization", "Bearer secret") }
}
```

`send` fails with a `laravel.Error`. To look at the failure, call `try_send`, which returns `Result<Response, Error>`,
where `Error` is `Connection`, `Status` or `Invalid`. `http.Client.Live` refuses `http://` and private addresses, so
provide `http.Client.Reactor` with both allowed to call a local service.

## Ported

- `get`, `post`, `put`, `patch`, `delete`, `head`, `request` and `base_url` templates.
- `query`, `query_from`, `url_parameters`, `json`, `form`, `form_from`, `body` and `attach` for multipart forms.
- `header`, `headers`, `accept`, `accept_json`, `user_agent`, `token`, `basic_auth` and `redact_url`.
- `timeout`, `total_timeout`, `retry` with a fixed or exponential `Backoff` and `Retry-After`, `try_send_when` and
  `ensure_successful`.
- Response helpers, and error messages that leave out credentials, query strings and redacted paths.
- `Http.Fake` with URL patterns, sequences, failed connections, timeouts, stray-request prevention, `sent`, `recorded`
  and the assertions.

## Not ported (left out of the proof of concept)

- Streamed responses and server-sent events, and bodies or attachments read from disk while they're sent.
- Pools: send requests in turn, or call `http.Client.execute_all`, which this package's fake doesn't see.
- Closures as fakes, because a layer can't keep one: write a layer for `Http`, or use a sequence.
- `allow_stray_requests`: the fake never reaches the network.
- The client's hooks: write a layer that wraps `Http`.
- `Retry-After` as a date: such a response waits for the backoff only.
- `Response.url` after a redirect: it's the URL that was requested.
- Transport options, trace spans, and attaching an uploaded file or a guessed content type.
