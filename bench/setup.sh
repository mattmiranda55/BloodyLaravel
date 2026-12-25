#!/bin/bash
# Builds the four applications in $WORK, and creates their databases. See README.md.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
WORK=${WORK:-$here/work}
PGHOST=${PGHOST:-127.0.0.1} PGPORT=${PGPORT:-5432} PGUSER=${PGUSER:-postgres}
export PGHOST PGPORT PGUSER COMPOSER_ALLOW_SUPERUSER=1
RUST_STARTER=2b825621c61a6118256dcc3186a084f18ef2da4b # what apps/rust.patch applies to

mkdir -p "$WORK/logs" "$WORK/run"
cd "$WORK"

echo "== databases bench_php, bench_octane, bench_rust and bench_blood (replaced if they exist)"
for app in php octane rust blood; do
    psql -q -d postgres -c "drop database if exists bench_$app" -c "create database bench_$app"
done

production() { # FILE DATABASE: an .env for production, for the Rust and Blood starters
    sed -i -E "s#^APP_ENV=.*#APP_ENV=production#; s#^APP_DEBUG=.*#APP_DEBUG=false#; s#^APP_URL=.*#APP_URL=http://127.0.0.1#
        s#^LOG_LEVEL=.*#LOG_LEVEL=error#; s#^DATABASE_URL=.*#DATABASE_URL=postgres://$PGUSER@$PGHOST:$PGPORT/$2?sslmode=disable#" "$1"
}
php_env() { # DATABASE
    sed -i -E "s/^APP_ENV=.*/APP_ENV=production/; s/^APP_DEBUG=.*/APP_DEBUG=false/; s/^LOG_LEVEL=.*/LOG_LEVEL=error/; /^(# )?DB_/d" .env
    printf 'DB_CONNECTION=pgsql\nDB_HOST=%s\nDB_PORT=%s\nDB_DATABASE=%s\nDB_USERNAME=%s\nDB_PASSWORD=\n' "$PGHOST" "$PGPORT" "$1" "$PGUSER" >> .env
}

echo "== PHP"
if [ ! -d php ]; then
    composer create-project -q --no-interaction --prefer-dist "laravel/laravel:^13" php
    cp "$here/apps/php/api.php" "$here/apps/php/web.php" php/routes/
    cp "$here/apps/php/users.blade.php" php/resources/views/
    sed -i "s#web: __DIR__.'/../routes/web.php',#&\n        api: __DIR__.'/../routes/api.php',#" php/bootstrap/app.php
fi
if [ ! -d octane ]; then
    cp -r php octane
    [ -x frankenphp ] || curl -fsSL -o frankenphp "https://github.com/php/frankenphp/releases/latest/download/frankenphp-linux-$(uname -m)"
    chmod +x frankenphp && cp frankenphp octane/
    (cd octane && composer require -q --no-interaction laravel/octane && php artisan octane:install -q --server=frankenphp --no-interaction)
fi
for app in php octane; do
    (cd $app && php_env bench_$app && php artisan config:clear -q && composer install -q --no-dev --optimize-autoloader --no-interaction &&
        php artisan migrate -q --force && php artisan optimize -q)
done

echo "== Rust"
if [ ! -d rust ]; then
    git clone -q https://github.com/laravel/rust rust
    git -C rust checkout -q "$RUST_STARTER"
    git -C rust apply "$here/apps/rust.patch"
fi
cp rust/.env.example rust/.env && production rust/.env bench_rust
(cd rust && time cargo build --release --quiet && ./target/release/laravel-rust-skeleton key:generate --force && ./target/release/laravel-rust-skeleton migrate --force)

echo "== Blood"
if [ ! -d blood ]; then
    mkdir blood && git -C "$here/.." archive HEAD | tar x -C blood
    (cd blood/skeleton && patch -s -p1 < "$here/apps/blood.patch")
fi
cp blood/skeleton/.env.example blood/skeleton/.env && production blood/skeleton/.env bench_blood
(cd blood/skeleton && time blood build . --release -o ../app && ../app key:generate --force && ../app migrate --force)

for app in php octane rust blood; do psql -q -d bench_$app -f "$here/config/seed.sql"; done
echo "ready: python3 $here/run.py"
