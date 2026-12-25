# laravel.testing

Sends requests to an application without a server, and checks the responses and the database.

```blood
test "a signed-in user sees their dashboard" {
    provide { laravel.config.Settings.Of(testing_config()?), laravel.crypt.Crypt.Live(testing_encrypter()?), laravel.hash.Hasher.Bcrypt(4), Testing } {
        refresh_database()?
        let user = User.factory()?.create()?

        let page = laravel.testing.get("/dashboard").acting_as(user)?.send()?
        page.assert_ok()
        page.assert_authenticated_as(user)?
        page.assert_inertia().assert_component("Dashboard")

        laravel.testing.post("/logout").acting_as(user)?.send()?.assert_redirect_to("/")
        laravel.testing.assert_database_count("users", 1)?
    }
}
```

`Testing`, `testing_config` and `refresh_database` belong to the application. [`skeleton/tests/application_tests.blood`](../../skeleton/tests/application_tests.blood) has them to copy.

## Ported

- **Requests**: `get`, `post`, `put`, `patch`, `delete` and `request`, with `header`, `token`, `cookie`, `plain_cookie`, `with_cookies_from`, `json`, `accept_json`, `form`, `body`, `attach`, `with_session`, `acting_as`, `from_page` and `follow_redirects`. `send()?` runs the request through all of the middleware.
- **Responses**: `assert_status` and the named ones (`assert_ok`, `assert_not_found`, `assert_unprocessable`, ..), `assert_header`, `assert_cookie`, `assert_download`, `assert_redirect`, `assert_redirect_to`, `assert_redirect_back`, `assert_see`, `assert_see_html`, `assert_see_in_order`, `assert_dont_see` and `assert_inertia`.
- **JSON**: `assert_json`, `assert_exact_json`, `assert_json_path`, `assert_json_count`, `assert_json_fragment` and those for what's missing.
- **Sessions and validation**: `assert_session_has`, `assert_session_missing`, `assert_session_has_input`, `assert_authenticated`, `assert_authenticated_as`, `assert_guest`, `assert_invalid`, `assert_invalid_messages` and `assert_valid`.
- **The database**: `assert_database_has`, `assert_database_missing`, `assert_database_count`, `assert_database_empty`, `assert_model_exists` and `assert_model_missing`.
- `NoLogs`, a logger that drops everything.

Fakes for queues, events, mail, notifications, storage, the HTTP client and processes are in those packages. Commands are tested with `laravel.console.Console.Fake`.

## Not ported

- One global application that tests start and override. A test provides the layers it wants instead.
- `with_session` and the session checks with the `cookie` session driver, which keeps nothing on the server. `with_session` fails with a message that says so.
- `assert_json` with a closure, snapshots of responses, and tests in a browser: left out of the proof of concept.
