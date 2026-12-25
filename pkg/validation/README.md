# laravel.validation

Turns a request's JSON, form or query input into a typed value, or into Laravel's error messages for each field.

```blood
@derive(laravel.validation.Input)
@laravel.validation.Input(anyone: true)
pub struct StorePost {
    @laravel.validation.Input(required: true, max_length: 255)
    title: str
    body: Option<str>
    @laravel.validation.Input(each: "exists:tags,id")
    tag_ids: Vec<i64> = []
}

fn store(body: str) -> StorePost needs { laravel.validation.Validator } fails { laravel.validation.Invalid, laravel.Error } {
    laravel.validation.receive<StorePost>(laravel.validation.Value.from_form(body))?
}
```

`Invalid` holds the errors, and its `into_error()` is the 422 response. A `laravel.Error` is a refusal (401, 403) or a rule that couldn't run.

| To | Call |
| --- | --- |
| build the input | `Value.from_json(text)`, `Value.from_json_bytes(bytes)`, `Value.from_form(text)`, `Object.add_text`, `Object.add_file` |
| clean it, as the middleware does | `input.trim_strings(except)`, then `input.empty_strings_to_null(except)` |
| check who may send it, then read it | `receive<T>(input)` |
| only read it | `validate<T>(input)`, or `validate_with<T>(input, more_rules)` |
| read filters that ignore bad values | `validate_query<T>(input)`; `Invalid` is a 400 here |
| check the fields a form names (Precognition) | `precheck<T>(input, header)` |
| check input without a type | `Rules.new().field("name", "required\|max_length:20").validate(input)` |
| fill the form again after an error | `old_input<T>(input)`, without passwords and files |

Provide `Validator.Live` over `sql.Db`, `Clock`, `Fs` and `CustomRules`. Without a database, provide `Validator.WithoutDatabase`. `CustomRules.None` is for an application without rules of its own.

## Custom rules

A rule of the application is a name on the field, such as `custom: "slug"`, and a branch in its `CustomRules` layer:

```blood
pub layer AppRules: laravel.validation.CustomRules {
    fn check(name: str, _args: [str], field: laravel.validation.Field) -> Vec<laravel.validation.Message> fails { laravel.Error } {
        match name {
            "slug" => if field.text() is .Some(text) && text.contains(" ") {
                [laravel.validation.Message.new("The :attribute field must be a slug.")]
            } else { [] }
            _ => fail laravel.validation.unknown_rule(name)
        }
    }
}
```

The same layer answers `authorize: "ability"` (`allows`), `authenticated: true` (`is_logged_in`), `current_password`, the default `password` requirements, the rules that depend on the request (`rules`), and `{name}` in database rules (`context`), as in `unique: "users,email,{user}"`.

For a check of the whole value, `check: my_check` names a function that takes the value and a `mut Invalid`. It runs once every rule passed.

## Ported

- The input tree: JSON, forms and files as one type, dot paths, wildcards, missing versus null versus blank, `Sometimes<T>`.
- The error bag with its limits, default messages in Laravel's English, custom messages, labels and positions.
- Rules: presence and conditions, strings, numbers and decimals of any size, dates, date formats and time zones, comparisons between fields, membership, `distinct`, formats, passwords, files by size, type and extension, `exists` and `unique` with an ignored row and filters.
- The derive: nested structs, lists, maps, enums as choices, defaults, aliases, renamed fields, `lowercase` and `uppercase` transforms, `bail`, and who may send the input.
- Custom rules, rules per request, checks of the whole value, lenient queries, Precognition, and trimming.

## Left out of the proof of concept

- The rest of the variations in the Rust tests, such as `distinct_by` in lists of lists.
- Tests of database rules on MySQL, which Blood has no driver for. `postgres_tests.blood` runs them on the disposable PostgreSQL database of `LARAVEL_TEST_POSTGRES_URL` when it's set.
- Messages in other languages: they aren't read from `laravel.lang` yet.

## Not ported

- Time zone names in another case: `timezone` takes `America/Chicago` and not `america/chicago`, as in classic Laravel.
- Input structs that contain themselves, or that have type parameters: the derive builds the whole definition at once.
- `exists` and `unique` on a model's own connection: they use the `sql.Db` in scope.

A datetime in the last two days of the year 9999 follows classic Laravel, where the Rust framework refuses it.
