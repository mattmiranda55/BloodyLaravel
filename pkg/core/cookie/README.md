# laravel.cookie

Builds cookies, and reads and writes the `Cookie` and `Set-Cookie` headers.

```blood
namespace app

fn theme_cookie() -> Option<str> needs { std.sys.Clock } {
    laravel.cookie.Cookie.new("theme", "dark")
        .max_age(laravel.time.days(30))
        .http_only(false)
        .with_defaults(laravel.cookie.Defaults { secure: true })
        .to_header()
}

pub fn main() needs { std.sys.Clock, std.sys.Stdio } {
    std.sys.Stdio.eprintln(theme_cookie() ?? "invalid")
}
```

## Ported

- `Cookie` with every attribute of the Rust builder, and `Cookie.removal` to delete one
- `Defaults` for the attributes a cookie doesn't set. The caller fills it from the session's configuration.
- `parse`, `parse_set_cookie` and `Cookie.to_header`, with the same percent-encoding and attribute order as the Rust framework
- `Cookie.replaces`, for a response that sets the same cookie twice

## Differences

- A removal expires at the Unix epoch, not a year before now, so it needs no clock.
- `to_header` also refuses a `;` in a path or domain, which would add attributes to the cookie.

## Not ported

- `EncryptCookies`: it's middleware, which belongs to `laravel.http`, on top of `laravel.crypt`.
