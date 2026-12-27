# Benchmarks

Laravel in PHP, in Rust and in Blood, answering the same four requests from the same PostgreSQL data.

![Blood Laravel is 10 to 30 times faster than PHP-FPM, 5.5 to 16 times faster than Octane, and 1.5 to 3.8 times slower than Laravel for Rust](benchmarks.png)

## Results

Requests per second on two cores. Higher is better.

| Request | PHP-FPM | Octane | Rust | Blood |
|---|---:|---:|---:|---:|
| `/api/json`: a small JSON object | 943 | 1,838 | 107,886 | 28,658 |
| `/api/users/500`: one user | 444 | 1,281 | 27,661 | 12,930 |
| `/api/users`: 50 users | 328 | 604 | 16,928 | 8,164 |
| `/page`: 50 users in a template, with a session | 316 | 594 | 4,807 | 3,269 |

Slowest 1% of requests (99th percentile), in milliseconds. Lower is better.

| Request | PHP-FPM | Octane | Rust | Blood |
|---|---:|---:|---:|---:|
| `/api/json` | 42.1 | 34.2 | 0.7 | 3.4 |
| `/api/users/500` | 93.4 | 41.9 | 1.7 | 6.1 |
| `/api/users` | 133.6 | 87.2 | 2.8 | 9.4 |
| `/page` | 143.5 | 71.5 | 9.6 | 21.5 |

| Cost | Rust | Blood |
|---|---:|---:|
| Program, without debug symbols | 43.6 MB | 15.6 MB |
| Memory under load, nginx included | 42 MB | 19 MB |
| Clean release build | 4m 58s | 2m 00s |
| Start-up | 8.6 ms | 2.7 ms |

## How it was measured

- 25 December 2026, on a shared cloud machine with 4 cores of an Intel Xeon at 2.1 GHz. The ratios say more than the numbers.
- Each application had two cores. PostgreSQL 16 had the other two, and shared one with the load generator.
- `wrk` kept 32 connections busy for 8 seconds, three times per request, in turns. The tables have the median. No request failed.
- **PHP-FPM:** Laravel 13.49, PHP 8.3 with OPcache and without its JIT, 8 workers behind nginx, everything cached by `artisan optimize`.
- **Octane:** 2.28 on FrankenPHP 1.14, which has PHP 8.6, with 8 workers.
- **Rust:** Laravel for Rust 0.5, one process with 2 threads.
- **Blood:** 0.0.22, commit `3abd24b`, 4 processes behind nginx, because a process handled one request at a time. Since then `serve` uses several threads, which these numbers don't show.

The four run equivalent queries, and `/page` reads and writes the visitor's session in the database. Rust and Blood answer the API requests with the same bytes. PHP's differ in the format of dates.

## Keep in mind

- The program is smaller and builds faster partly because this port leaves out features that the Rust framework has, such as S3 and AI.
- Program size, build time and start-up are measured by hand, in `results/footprint.json`. Build times are from one run each.
- PostgreSQL ran with `synchronous_commit=off`, so that `/page` measures the frameworks and not the disk.
- PHP-FPM connects to the database for each request, as Laravel does by default.
- `results/one-core.json` has the same test on one core, where Blood is 2.3 to 3.4 times slower than Rust. Neither is at its best there: Tokio does much worse with one thread than with two, and Blood's only process waits for the database.

## Run it

You need Linux with 4 cores, Blood, Rust, PHP 8.3 or newer with PHP-FPM, Composer, nginx, `wrk`, and a local PostgreSQL server without a password.

`setup.sh` builds the applications in `bench/work`, or in `$WORK`. It **replaces the databases** `bench_php`, `bench_octane`, `bench_rust` and `bench_blood`.

```sh
export PGHOST=127.0.0.1 PGPORT=5432 PGUSER=postgres
bench/setup.sh
python3 bench/run.py                # 8 minutes. It replaces results/two-cores.json
python3 bench/chart/make.py         # writes chart/index.html
node bench/chart/screenshot.cjs     # writes benchmarks.png, with Playwright
```

`run.py` moves PostgreSQL to its cores with `taskset`, so it needs the right to do that.

## Credits

The chart copies the look of [blood-lang.org](https://blood-lang.org). `chart/shader.js` and the styles come from [its source](https://github.com/anomalyco/blood/tree/HEAD/site), under the MIT License, Copyright (c) 2026 Anomaly. The fonts are under the SIL Open Font License, in `chart/fonts`.
