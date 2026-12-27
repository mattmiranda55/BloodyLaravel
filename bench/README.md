# Benchmarks

Laravel in PHP, in Rust and in Blood, answering the same four requests from the same PostgreSQL data.

![Blood Laravel is 15 to 47 times faster than PHP-FPM and 7.5 to 21 times faster than Octane. Laravel for Rust is 1.3 to 2.8 times faster than it on the API requests, and even with it on the page](benchmarks.png)

## Results

Requests per second on two cores. Higher is better.

| Request | PHP-FPM | Octane | Rust | Blood |
|---|---:|---:|---:|---:|
| `/api/json`: a small JSON object | 751 | 1,561 | 89,833 | 32,023 |
| `/api/users/500`: one user | 373 | 1,128 | 22,439 | 17,459 |
| `/api/users`: 50 users | 285 | 565 | 14,677 | 9,909 |
| `/page`: 50 users in a template, with a session | 256 | 512 | 3,842 | 3,827 |

Slowest 1% of requests (99th percentile), in milliseconds. Lower is better.

| Request | PHP-FPM | Octane | Rust | Blood |
|---|---:|---:|---:|---:|
| `/api/json` | 57.7 | 40.5 | 0.7 | 2.6 |
| `/api/users/500` | 129.2 | 47.4 | 2.1 | 3.4 |
| `/api/users` | 152.7 | 92.3 | 3.2 | 5.4 |
| `/page` | 156.1 | 93.9 | 13.2 | 12.3 |

| Cost | Rust | Blood |
|---|---:|---:|
| Program, without debug symbols | 43.6 MB | 15.6 MB |
| Memory under load | 38 MB | 23 MB |
| Clean release build | 4m 32s | 1m 55s |
| Start-up | 10.1 ms | 4.6 ms |

### What the threads changed

Until commit `5410cf6`, a Blood process handled one request at a time, so the first benchmark had four processes behind nginx. Here is that version, `3abd24b`, against `668a258`, which is one process with threads. They took turns on the same two cores, for 4 seconds three times.

| Request | Before | Now | | 99th percentile, before | Now |
|---|---:|---:|---:|---:|---:|
| `/api/json` | 27,315 | 31,684 | +16% | 3.3 ms | 5.1 ms |
| `/api/users/500` | 11,626 | 18,507 | +59% | 7.0 ms | 3.2 ms |
| `/api/users` | 7,005 | 9,743 | +39% | 11.1 ms | 5.6 ms |
| `/page` | 2,725 | 3,674 | +35% | 25.8 ms | 13.2 ms |

## How it was measured

- 27 December 2026, on a shared cloud machine with 4 cores of an Intel Xeon at 2.1 GHz. The ratios say more than the numbers: PHP and Rust, which didn't change, were 6 to 20% slower than on 25 December.
- Each application had two cores. PostgreSQL 16 had the other two, and shared one with the load generator.
- `wrk` kept 32 connections busy for 8 seconds, three times per request, in turns. The tables have the median. No request failed.
- **PHP-FPM:** Laravel 13.49, PHP 8.3 with OPcache and without its JIT, 8 workers behind nginx, everything cached by `artisan optimize`.
- **Octane:** 2.28 on FrankenPHP 1.14, which has PHP 8.6, with 8 workers.
- **Rust:** Laravel for Rust 0.5, one process with 2 threads.
- **Blood:** 0.0.22, commit `668a258`, one process with 8 threads for requests, the default.

The four run equivalent queries, and `/page` reads and writes the visitor's session in the database. Rust and Blood answer the API requests with the same bytes. PHP's differ in the format of dates.

## Keep in mind

- The program is smaller and builds faster partly because this port leaves out features that the Rust framework has, such as S3 and AI.
- Program size, build time and start-up are measured by hand, in `results/footprint.json`. Build times are from one run each, with the packages already downloaded.
- PostgreSQL ran with `synchronous_commit=off`, so that `/page` measures the frameworks and not the disk.
- PHP-FPM connects to the database for each request, as Laravel does by default.
- `results/one-core.json` has the same test on one core, where Blood is 1.7 to 1.8 times slower than Rust on the API requests and 1.1 times faster on the page. Rust isn't at its best there: Tokio does much worse with one thread than with two.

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
