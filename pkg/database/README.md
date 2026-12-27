# database

Laravel's database layer in `namespace laravel.db`: the query builder, transactions, the schema builder, migrations and seeders, over Blood's `sql.Db`.

```blood
@derive(Eq, Show, laravel.db.FromRow)
struct Flight { id: i64, name: str }

layer Migrations: laravel.db.Migrations needs { sql.Db } {
    fn all() -> Vec<laravel.db.Migration> { [laravel.db.migration("2026_10_27_143000_create_flights_table")] }
    fn migrate(name: str) fails { laravel.Error } {
        match name {
            "2026_10_27_143000_create_flights_table" => laravel.db.schema.create("flights", |table| [
                table.id()
                table.string("name")
                table.integer("seats").default(0i64)
                table.timestamps()
            ])?
            _ => fail laravel.db.unknown_migration(name)
        }
    }
}

test "flights" {
    provide { std.sys.Clock.Fixed, sql.sqlite.Memory, laravel.db.AfterCommit.None } { provide { laravel.db.Connection } { provide { Migrations } {
        let _ = laravel.db.migrate()?
        let flights = laravel.db.table("flights")
        laravel.db.transaction(|| {
            let _ = flights.insert([laravel.db.values().set("name", "London").set("seats", 180i64)])?
        })?
        let open = flights.filter(laravel.db.col("seats").gt(0i64)).order_by("name").get<Flight>()?
        assert open == [Flight { id: 1, name: "London" }]
    } } }
}
```

`Connection` holds one transaction, so provide one for each request, job or command over the pool they share. A layer that queries the database in that transaction, such as `Migrations`, goes in a `provide` inside of it. `AfterCommit` goes outside.

## Ported

- **Queries.** `table`, `Query` with selects, nested wheres, joins, unions, aggregates, grouping, ordering, limits, locks, JSON columns, full-text and raw expressions. A `Query` is a value: it borrows nothing, and `to_sql` gives its text and bindings. SQLite, PostgreSQL, MySQL and MariaDB grammars write the same SQL as the Rust ones.
- **Running them.** `get`, `first`, `find`, `sole`, `value`, `pluck`, `exists`, chunks by page or id, `insert`, `insert_get_id`, `insert_returning`, `upsert`, `update`, `update_or_insert`, `increment`, `delete` and `truncate`.
- **Rows.** `@derive(laravel.db.FromRow)` with `rename` and `json`, tuples, single values and `Row`.
- **Transactions.** Savepoints, attempts after a deadlock, and `after_commit` work, which an `AfterCommit` layer does by name.
- **Threads.** `SharedConnection` and `OverShared` let threads use one SQLite connection, because Blood's SQLite checks the whole file again after another connection writes to it. PostgreSQL's pool needs no such help.
- **Schema.** `laravel.db.schema`: `create`, `alter`, `drop`, `rename`, every column type and modifier, indexes, foreign keys and checks, `without_foreign_key_constraints`, and `tables`, `columns`, `indexes`, `foreign_keys` and `views`. SQLite recreates a table for the changes it can't make in place.
- **Migrations.** The `migrations` table with batches, `migrate`, `migration_status` and `migrate_fresh`.
- **Seeders.** `seed`, with each seeder once in a run, and the whole run in one transaction.

Everything that runs is tested on `sql.sqlite.Memory`. `postgres_tests.blood` also runs migrations, queries, transactions and table changes on the disposable database of `LARAVEL_TEST_POSTGRES_URL` when it's set, and drops every table there. It passed on PostgreSQL 16. The MySQL and MariaDB grammars are tested as strings only.

## Not ported

Blood doesn't have it:

- Running on MySQL and MariaDB: there's no driver.
- The database's own error text: `sql.Error` only says which kind of failure it was, so messages name the kind and the SQL.
- Row cursors: `sql.Db` returns whole results. `lazy_by_id` and `chunk` read in pages.
- Temporary tables on SQLite, which its engine refuses.
- `#[seeder]` and `migrations!` discovery: functions can't be stored or found by name, so a layer lists them.

Left out of the proof of concept:

- Schema dumps and squashing, `make:migration`, and creating a missing database.
- Paginators here: the model package has pagination, and `for_page` with `count` pages a plain query.
- Several named connections, read and write replicas, and opening pools from the configuration: the application provides one `sql.Db` pool.
- Query listeners, hooks before a query, and transaction observers.
- Encrypted columns, and derived bindings for enums and newtypes: bind `.name()` or the inner value.
- Embeddings from text in vector queries.
- A `migrate:fresh` for MySQL and MariaDB.
