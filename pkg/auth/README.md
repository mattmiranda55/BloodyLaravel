# laravel.auth

Signs users in with sessions and access tokens, and decides what they may do.

The user model says it can sign in, and a `Users` layer names it:

```blood
impl laravel.auth.Authenticatable for User {}

layer AppUsers: laravel.auth.Users needs { sql.Db, laravel.model.Events, std.sys.Clock } {
    fn find(id: std.json.Value) -> Option<laravel.auth.Account> fails { laravel.Error } { laravel.auth.model.find<User>(id)? }
    fn find_for_login(login: str) -> Option<laravel.auth.Account> fails { laravel.Error } { laravel.auth.model.find_for_login<User>(login)? }
    fn find_by_email(email: str) -> Option<laravel.auth.Account> fails { laravel.Error } { laravel.auth.model.find_by_email<User>(email)? }
    fn update_password(user: laravel.auth.Account, password: laravel.hash.PasswordHash) fails { laravel.Error } { laravel.auth.model.update_password<User>(user, password)? }
    fn update_remember_token(user: laravel.auth.Account, token: str) fails { laravel.Error } { laravel.auth.model.update_remember_token<User>(user, token)? }
    fn mark_email_as_verified(user: laravel.auth.Account) fails { laravel.Error } { laravel.auth.model.mark_email_as_verified<User>(user)? }
}
```

Handlers then sign in and read the user:

```blood
"login.store" => {
    let password = laravel.hash.Password.new(request.text("password") ?? "")
    let _user = laravel.auth.attempt(mut request, request.text("email") ?? "", password, request.text("remember") is .Some(_))?
    laravel.auth.intended(mut request, "/dashboard")
}
"dashboard" => laravel.http.Response.text("Hi, ${laravel.auth.user_or_fail<User>(mut request)?.name}")
```

`attempt` fails with a validation error on wrong credentials, and with a 429 after too many. The whole application is in `readme_tests.blood`, which runs. Its layers, from the handlers outwards:

```blood
laravel.auth.AccessTokens.Database("acme_"), laravel.auth.Guard.Session(laravel.auth.SessionGuard {}), laravel.auth.Guard.Tokens,
AppRoutes, AppHandlers, laravel.errors.Errors.Live(app), laravel.http.Kernel.Dispatch,
laravel.auth.Middleware(app, session, laravel.auth.Pages { login: .Some("login"), home: .Some("dashboard") }),
laravel.session.StartSession(app, session), laravel.http.EncryptCookies([]), laravel.http.Kernel.Routing
```

Routes name the middleware: `auth`, `guest`, `verified`, `password.confirm`, `scopes:a,b`, `scope:a,b`, and `can:ability,param` when `laravel.auth.Authorize` is listed right before `laravel.auth.Middleware`.

## Ported

- The session guard: `attempt`, `validate`, `once`, `login`, `logout`, `logout_current_device`, `logout_other_devices`, `user`, `user_or_fail`, `account`, `id`, `check`, `guest`. The session gets a new ID at login and is emptied at logout, old hashes are replaced, and an unknown user costs as much time as a wrong password.
- Remember cookies, login throttling, password confirmation, and signing other devices out when the password changes.
- Authorization: the application writes a `Gate` layer with a `match` on the ability. `Access` allows, denies with a message or a status, or denies as not found. `Gate.before` decides ahead of it. `allows`, `denies`, `inspect` and `authorize` ask it.
- `Passwords`: reset links that work once, for an hour, and for the address they were sent to, at most one a minute.
- `EmailVerification`: signed links that work for an hour.
- `AccessTokens`: scopes, expiry, last use, and only a SHA-256 hash stored. Create the table with `create_tokens_table()`. `Commands.Auth` adds `auth:prune-tokens`.
- For tests: `ActingAs(acting_as<User>(user)?)`, with `.with_scopes(..)` and `.with_confirmed_password()`, and `Mailer.Fake`.

## Sending the emails

Write a layer for `laravel.auth.Mailer`. Its `send` gets a `Mail` with `to`, `subject`, `view`, `url` and `minutes`. Queue the email: a response that waits for the mail server tells visitors which addresses have an account.

## Differences

- Routes with a session take only the session, and routes without one only a token.
- Policies are functions that the `Gate` layer calls. `can:update,post` passes the route's parameters as text, so the policy loads the model.
- `ActingAs` signs in every request of a test, as a layer.

## Not ported

Left out of the proof of concept:

- Two-factor authentication and social login.
- Several guards or user types in one application, and guards that only read a request.
- Session cookies on API routes (`stateful_api`).
- Events such as `Login` and `PasswordReset`.
- Translated messages.
- `create_tokens_table` for users whose key is a UUID. The tokens themselves accept one, with a migration of your own.
