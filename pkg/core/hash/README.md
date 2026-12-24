# laravel.hash

Hashes and checks passwords with bcrypt or Argon2id.

> **The bcrypt in `bcrypt.blood` and Blood's `std.crypto` are unaudited.** They match PHP, OpenSSL and published vectors, but nobody has reviewed them independently. Don't protect real accounts with them yet.

```blood
namespace app

fn sign_up(password: laravel.hash.Password) -> laravel.hash.PasswordHash needs { laravel.hash.Hasher } fails { laravel.Error } {
    laravel.hash.make(password.text)?
}

pub fn main() -> u8 needs { std.sys.Random, std.sys.Stdio } {
    try {
        provide { laravel.hash.Hasher.Bcrypt(12) } {
            let hash = sign_up(laravel.hash.Password.new("correct horse battery staple"))?
            let matches = laravel.hash.check("correct horse battery staple", hash.text)
            std.sys.Stdio.eprintln("matches: $matches")
        }
        0
    } catch { _ => 1 }
}
```

## Ported

- `make`, `check`, `needs_rehash` and `check_login`, which takes as long whether or not the account exists
- Bcrypt: writes `$2y$` hashes, reads `$2y$`, `$2b$` and `$2a$`, accepts 4 to 31 rounds, and refuses passwords over 72 bytes with a 422
- `PasswordHash` and `Password`, which `Show` as `[redacted]`. A `PasswordHash` binds to a query and reads from a row as text, and has no JSON form.

## Added

- `Hasher.Argon2id`, with hashes that PHP's `password_verify` accepts. The Rust framework has only bcrypt. This layer still accepts bcrypt hashes and says to rehash them.

## Not ported

- Hashing on a blocking thread pool. Blood has no async runtime to block, so `make` runs on the calling thread.
- `Password` as a type that can't be written as JSON at all. Blood's `std.Json` reads and writes with one trait, so a `Password` writes `"[redacted]"`.
