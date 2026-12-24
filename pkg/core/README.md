# laravel.core

What the other packages build on: errors, configuration, dates, strings, translations, encryption, hashing, context and logging.

```blood
namespace app

fn status(name: str, count: u64) -> str needs { laravel.lang.Translator, laravel.context.Context, std.sys.Clock } {
    let since = laravel.now().minus(laravel.time.minutes(5)).for_humans()
    let left = laravel.lang.choice(count, ":count comment", ":count comments")
    "${laravel.str.title(name)} left $left $since"
}

pub fn main() -> u8 needs { std.sys.Clock, std.sys.Stdio } {
    provide { laravel.lang.Translator.English, laravel.context.Context.Scoped(laravel.context.Values {}) } {
        // Taylor Otwell left 3 comments 5 minutes ago
        std.sys.Stdio.eprintln(status("taylor otwell", 3))
    }
    0
}
```

These folders have a README of their own: [config](config/README.md), [context](context/README.md), [cookie](cookie/README.md), [crypt](crypt/README.md), [errors](errors/README.md), [hash](hash/README.md) and [logging](logging/README.md). The rest of this page is about the others.

## Ported

- **`laravel.time`**: `laravel.now()`, `Timestamp`, `Date`, `Time`, `DateTime`, `Zoned` and `Zone`; `Span` (`days(3)`, `months(1).days(2)`), `ExactDuration` and `Moment`; comparisons such as `is_past` and `diff_in_days`; `for_humans`; `format` and `strptime` with strftime directives; RFC 3339, HTTP dates, JSON and SQL columns. `Travel.Clock` is a clock that tests move with `travel`, `travel_to`, `freeze_time`, `freeze_second` and `travel_back`.
- **`laravel.str`**: every method of the Strings page as a function that takes the string first, such as `snake(value)`, `slug(value)`, `limit(value, 100)` and `mask(value, "*", 3)`. Also `random`, `password`, `uuid`, `uuid7`, `ulid`, and the `Ulid` type with its JSON and SQL forms.
- **`laravel.inflector`**: English `plural` and `singular`, with Doctrine's rules, words and fixtures.
- **`laravel.numeric`**: `Decimal`, exact at any precision, with its JSON and SQL forms.
- **`laravel.Lottery`**: `odds` and `draw`. The `Draws.Decided` layer lets tests call `always_win`, `always_lose`, `fix` and `determine_results_normally`.
- **`laravel.html`**: `escape`, `escape_into`, `start_tag`, `decode` and `is_attribute_name`.
- **`laravel.lang`**: `get`, `choice`, `locale`, `set_locale` and `negotiate`; JSON files with plural forms for each language and exact numbers; the broader language and the fallback; package translations; and `publish`, the work of `lang:publish`. `Translator.Files` reads the `lang` directory.
- **`laravel.enums`**: `name`, `names`, `from_name`, and `to_val` and `from_val` for storing an enum by its JSON name.

## Differences

- `laravel.now()` returns a `Timestamp`, which is in UTC. Call `in_zone` or `in_tz` for another timezone.
- Times are exact to the microsecond, not the nanosecond.
- `plus` and `minus` stop at the first and last time a `Timestamp` holds, and `format` fails with an error. The Rust framework panics in both cases.
- `Zone.named` reads `/usr/share/zoneinfo`, because no timezone database is built in. UTC and fixed offsets need no files.
- `random`, `password`, `uuid`, `uuid7` and `ulid` fail with an error when the machine has no random bytes, and `Decimal.div` fails when dividing by zero. The Rust framework panics.
- `str.ascii` knows Latin, Greek and Cyrillic letters and common signs. Any other character, such as a Chinese one, becomes `[?]`.
- Values for placeholders are pairs: `get("Hi, :name", [("name", "Taylor")])`.
- Plural rules and parent languages are tables in this package. They give the same answers as ICU4X 2.4, which the Rust framework uses, and the tests take their samples from CLDR 49.
- As in the Rust framework, some languages that CLDR has a plural rule for get only `other`, because ICU4X leaves them out. There are 71, including the older codes `tl`, `mo` and `sh`, and languages such as Yiddish (`yi`), Swiss German (`gsw`), Malagasy (`mg`) and Cornish (`kw`). So do most languages in a script that isn't their usual one, such as `sr_Latn` and `pa_PK`.

## Not ported

- Spans of several units between two dates (`until` and `since`), and spans in JSON. Use `diff_in_days` and the others.
- Operators on dates, spans and decimals. Blood has no operator overloading, so call `plus`, `add` and so on.
- `#[derive(laravel::Enum)]`. Blood's `@derive(std.Variants)` already lists an enum's variants. A deriver can't add `sql.ToVal` and `sql.FromVal`, so a column's enum implements each in one line, as `enums/enums.blood` shows.
- The `lang:publish` command itself, which needs the console package. It calls `laravel.lang.publish` with the validation messages.
- `request.preferred_locale()`, and translated validation messages, mail and views, which belong to those packages. They call `laravel.lang`.
