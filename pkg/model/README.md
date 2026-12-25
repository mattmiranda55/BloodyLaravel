# laravel.model

Models: structs that read and write database rows, with relations, events, pagination and factories.

```blood
@derive(Eq, Show, laravel.model.Model)
pub struct User {
    pub id: i64
    pub name: str
    @laravel.model.Model(hidden: true) pub password: laravel.hash.PasswordHash
    @laravel.model.Model(default: true) pub votes: i64
    pub created_at: laravel.time.Timestamp
    pub updated_at: laravel.time.Timestamp
    pub posts: laravel.model.HasMany<Post>
}

@derive(Eq, Show, laravel.model.Model)
pub struct Post {
    pub id: i64
    pub user_id: i64
    pub title: str
    pub user: laravel.model.BelongsTo<User>
}

pub fn popular() -> Vec<User> needs { sql.Db } fails { laravel.Error } {
    User.query()
        .filter(User.c().votes.gt(100))
        .with(User.c().posts.order_by(Post.c().id.desc()).limit(3))
        .order_by(User.c().name)
        .get()?
}

pub fn publish(title: str) -> Post needs { laravel.model.Writes } fails { laravel.Error } {
    let user = User.find_or_fail(1)?
    let post = Post.create(Post.New { user_id: user.id, title: title.clone() })?
    let _ = post.update { p => p.title = "Second draft" }?
    post
}
```

Writes need `sql.Db`, `laravel.model.Events`, `std.sys.Clock` and `std.sys.Random`, which the bundle `laravel.model.Writes` names. Provide `laravel.model.Events.None` when the application has no hooks.

## From Laravel for Rust

| Rust | Blood |
| --- | --- |
| `#[model]` | `@derive(laravel.model.Model)` |
| `create!(User { name })` | `User.create(User.New { name })`. A missing column doesn't compile |
| `update!(user { name })` | `user.update { u => u.name = name }` |
| `User::name` | `User.c().name` |
| `User::posts` | `User.c().posts` |
| `user.posts` | `user.posts.get()?`, which fails when no query loaded it |
| `user.posts().filter(..)` | `User.c().posts.of(user).filter(..)` |
| A dotted `with` | `User.c().posts.with(Post.c().comments)` |
| A scope method | A function from `Query<User>` to `Query<User>`, used with `.scope(popular)` |
| Hooks and event listeners | One layer of `laravel.model.Events`, which matches on the model's name |
| `quietly()`, `without_events` | `provide { laravel.model.Events.Muted } { .. }` |
| `#[factory(User)]` | `impl laravel.model.HasFactory for User`, and `laravel.model.factory<User>(3)` |
| An associated type for a relation's target | The type parameters of `Relation<P, R, S>`, and generated `collect` and `attach` functions that reach each field by name |

Attributes, in `@laravel.model.Model(..)`:

- On the struct: `table`, `route_key` and `morph`.
- On a column: `column`, `key`, `default`, `hidden` and `soft_delete`.
- On a relation: `foreign_key`, `local_key` and `hidden`, and for many to many also `table`, `related_key`, `pivot` and `pivot_timestamps`.

An application provides `laravel.pagination.Location.At(url, query_string)` around a handler that paginates, so links start at the request's address.

## Ported

- The derive: table names, typed columns, keys the database makes, UUID, ULID and application keys, timestamps, hidden fields, database defaults and JSON.
- `find`, `find_or_fail`, `find_many`, `all`, `first`, `first_or_fail`, `sole`, `count`, `exists`, `pluck`, `value`, joins, ordering and typed conditions.
- `create`, `create_many`, `insert`, `upsert`, `first_or_create`, `update_or_create`, `update`, `save`, `increment`, `decrement`, `delete`, `destroy`, `fresh`, `refresh`, `replicate` and `is`.
- Events: `creating`, `updating` and `deleting`, which can change or stop a write, and `created`, `updated` and `deleted`, with `Changes` and snapshots. `Events.Fake` records them.
- Soft deletes: `with_trashed`, `only_trashed`, `restore`, `force_delete` and `trashed`.
- Relations: has one, has many, belongs to and many to many. `with` runs one query for each relation, nested ones and limits for each parent included. `with_count`, `with_sum`, `with_max`, `has`, `doesnt_have`, `load`, `load_many` and `load_count`.
- Join rows: `attach`, `attach_with`, `detach`, `detach_all`, `sync`, `sync_without_detaching`, `toggle`, `update_pivot` and `pivots`.
- Casts: timestamps, dates, decimals, UUIDs, `PasswordHash`, `laravel.db.Json<T>`, and enums with `@derive(laravel.model.EnumColumn)`.
- `laravel.pagination`: `Paginator` and `SimplePaginator`, with Laravel's JSON and links.
- Factories with a faker, states, sequences and `for_parent`.

## Left out of the proof of concept

- Polymorphic relations, has one or many through, one of many, and typed join row models.
- Cursor pagination, and the metadata for Inertia's infinite scroll.
- Encrypted columns, and custom casts beyond `laravel.db.IntoExpr` and `laravel.db.Decode`.
- Hooks that are queued or that wait for the transaction to commit.
- Reading in chunks or lazily.
- Factories: `has`, `recycle`, parents in a definition, and `after_creating`. Create the parent first, then pass it to `for_parent`. Most of the faker's rarer methods are left out too.
- A derive that fills a model from an input struct. Implement `laravel.model.Fill` for the struct instead.
- Route model binding, and a model's own database connection.

## Differences

- Blood can't store closures, so a factory's count comes first, `factory<User>(3)`, and its states run at once.
- `create_many` and factories don't open a transaction. Wrap them in `laravel.db.transaction`.
- A model with a hidden column can't be read back from its own JSON.
- Everything was tested on SQLite. The queries haven't run against PostgreSQL or MySQL.
The tests run on SQLite. `postgres_tests.blood` also runs models on the disposable PostgreSQL database of `LARAVEL_TEST_POSTGRES_URL` when it's set.

