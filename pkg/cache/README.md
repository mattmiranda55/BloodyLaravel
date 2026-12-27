# laravel.cache

Cache stores, atomic locks, rate limits and Redis connections.

```blood
// main
provide {
    redis.Manager.Connect(config.redis)
    laravel.cache.Store.Redis(config.cache.redis)
} {
    let posts = laravel.cache.remember("posts", std.time.seconds(300)) { load_posts()? }?

    let lock = laravel.cache.lock("report", std.time.seconds(120))?
    if lock.get()? { defer lock.release() ?? false; build_report()? }

    laravel.rate_limit.throttle("login:$ip", laravel.rate_limit.per_minute(5))?

    let views = laravel.redis.incr("post:$id:views", 1)?
}
```

In tests, provide `Store.Memory` with `std.sys.Clock.Test`, or `Events.Fake` to record what happened to the cache,
or `redis.Manager.Fake` to record commands and answer them.

`postgres_tests.blood` runs the database store on the disposable database of `LARAVEL_TEST_POSTGRES_URL` when it's
set. `redis/live_tests.blood` and `redis_store_tests.blood` also run against the disposable server of
`LARAVEL_TEST_REDIS_URL` when it's set. They empty databases 1 to 3.

## Ported

- `Store`, a service, with the layers `Store.Memory`, `Store.InMemory(memory)` for values that threads share, `Store.File`, `Store.Database`, `Store.Redis`, `Store.Failover`
  and `Store.Discard`, and the wrappers `Store.Prefixed`, `Store.Named`, `Store.Observed` and `Store.Memo`.
- `get`, `has`, `many`, `pull`, `put`, `put_many`, `add`, `forever`, `increment`, `decrement`, `increment_or_add`,
  `forget`, `touch`, `flush`, `prune`, `remember`, `remember_forever` and `flexible`, for any type with `std.Json`.
- Locks with owners: `lock`, `restore_lock`, `acquire`, `get`, `block`, `block_get`, `release`, `force_release`,
  `refresh`, `is_locked` and `hand_off`.
- The `cache` and `cache_locks` tables, with `create_tables` and `drop_tables`.
- `Events` with `Events.Logged`, `Events.Fake` and its assertions.
- `laravel.rate_limit`: limits, `attempt`, `check`, `throttle`, `hit`, `clear` and `bucket`, with the 429 response's headers.
- `laravel.redis`: named connections, commands, pipelines, transactions, Lua scripts, dedicated connections,
  subscriptions that reconnect, and connections added while the application runs.

## Not ported (left out of the proof of concept)

- Tags, funnels, debouncing and named limiters: the Rust version doesn't have them.
- `cache::store(name)` and `cache::extend`: provide another `Store` layer around the code that needs it.
- Redis Cluster and Unix sockets, because Blood's `redis` client doesn't support them.
- MySQL, because Blood has no driver for it.
- Refreshing a `flexible` value in the background: the caller that finds it stale refreshes it before it returns.
- Pruning in the background: a store prunes while it writes, or when `prune` is called.
- `Store.Database` always uses the `sql.Db` around it, so it doesn't read the connection names in `cache.database`.
- The `cache:clear` and `cache:prune` commands: call `flush` and `prune` from the console package.

`Store.Database` is tested on SQLite. Its PostgreSQL queries haven't run against a server.
