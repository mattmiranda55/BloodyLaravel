# laravel.crypt

Encrypts values with the application's key, in the payload format that Laravel for PHP and Laravel for Rust use.

> **Blood's `std.crypto` and the AES-CBC in `aes.blood` are unaudited.** They match published vectors, `openssl` and Laravel's own payloads, but nobody has reviewed them independently. Don't rely on them for real secrets yet.

```blood
namespace app

fn store(token: str) -> str needs { laravel.crypt.Crypt, std.sys.Random } fails { laravel.Error } {
    laravel.crypt.encrypt_string(token)?
}

pub fn main() -> u8 needs { std.sys.Random, std.sys.Stdio } {
    try {
        let key = laravel.crypt.Encrypter.generate_key(.Aes256Cbc)?
        let encrypter = laravel.crypt.Encrypter.from_keys(.Some(key), [], .Aes256Cbc)?
        provide { laravel.crypt.Crypt.Live(move encrypter) } {
            let payload = store("github-token")?
            std.sys.Stdio.eprintln(laravel.crypt.decrypt_string(payload)?)
        }
        0
    } catch { _ => 1 }
}
```

## Ported

- `AES-256-CBC` (the default), `AES-128-CBC`, `AES-128-GCM` and `AES-256-GCM`, with the same payload bytes for the same key and IV
- `APP_KEY` as raw bytes or `base64:...`, previous keys, and the position of the key that decrypted a value
- `Encrypter.generate_key` for `key:generate`
- `encrypt_string`, `decrypt_string`, and `encrypt` and `decrypt` for any `std.Json` type
- `laravel.crypt.hmac`: hex HMAC-SHA256 signatures, compared in constant time, for signed URLs

## Not ported

- Wiping keys from memory when the last encrypter goes away: Blood has no destructor for a type that can be cloned.
- `Encrypted<T>` model columns: they belong with `laravel.model`, on top of `encrypt` and `decrypt`.
