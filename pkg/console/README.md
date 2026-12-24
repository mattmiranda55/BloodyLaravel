# laravel.console

Console commands: arguments and options, output, prompts, progress, and tests for all of them.

```blood
namespace app

/// Publish a draft post.
@derive(cli.Command)
struct PublishPost {
    /// The ID of the post to publish.
    @cli.Command(positional)
    id: u64,
    /// Publish the post again if it's already published.
    force: bool,
}

layer AppCommands: laravel.console.Commands needs { laravel.console.Commands, laravel.console.Console } {
    fn all() -> Vec<laravel.console.Definition> {
        let all = laravel.console.Commands.all()
        all.push(laravel.console.command<PublishPost>("posts:publish").alias("publish").isolatable())
        all
    }

    fn run(input: laravel.console.Input) -> u8 fails { laravel.Error } {
        match input.command {
            "posts:publish" => {
                let post = input.decode<PublishPost>()?
                if !post.force && !laravel.console.confirm("Publish it?").default(true).answer()? { return 1 }
                laravel.console.success("Post `${post.id}` published.")
                0
            }
            _ => laravel.console.Commands.run(input)?
        }
    }
}
```

`laravel.console.run(args)` runs a command line and returns the exit status. Provide `Commands.None`
before the application's commands, `Console.Terminal` for the terminal, and a cache store and an error
reporter. `cli.Command`'s attributes are those of Blood's `std.cli`.

In a test, provide `Console.Fake([])` instead of the terminal:

```blood
let result = laravel.console.call_with("posts:publish 42", [laravel.console.expect_confirmation("Publish it?", true)])
result.assert_successful()
result.assert_error_output_contains("Post `42` published.")
```

## Ported

- Commands: names, aliases, hidden commands, replacing a command, exit statuses, usage errors, and the
  `list`, `help` and `--version` output. `serve` runs when no command is named.
- `-q`, `-v` to `-vvv` and `-n` on both sides of the command, and an error when a command defines them.
- `isolatable` and `isolated` commands with `--isolated[=CODE]`, over a cache lock.
- Output: status lines, notes, tables, listings, markup, Tailwind colors, `NO_COLOR`, closed pipes.
- Prompts: text, password, confirmation, choice, multiselect and search, with defaults, validation,
  autocompletion and multiline input, on a terminal, scripted or unattended. `confirm_to_proceed`.
- Progress bars, spinners and groups, `spin` and `progress_each`.
- Signals: `trap` and `trap_shutdown`.
- Testing: `call`, `call_with`, the `expect_*` answers and the result's assertions.

## Left out of the proof of concept

- Command functions and their injected parameters. `std.cli` derives a whole program from a function, not
  one command of several, so a command's arguments are a struct, and services come from the `needs` of
  the `Commands` layer.
- Discovering commands. Blood has no registry of definitions, so `all()` lists them.
- Signal callbacks. Closures can't be stored, so a command asks its `Trap` whether a signal arrived.
  Only the six signals that `std.sys.Signals` watches can be trapped.
- A spinner that turns by itself. It turns when the display changes, because nothing runs beside the command.
- Cancelling a display that is dropped. Values have no destructor, so end it with `cancel` or `fail`,
  or use `spin` and `progress_each`, which do that.
- `isolatable_id` and `isolated_for` as methods: `isolated_by(["team"])` names the arguments that scope the
  lock, and `isolated_for(..)` takes a fixed duration.
- An async search's spinner and debounce. The search runs on every change.
- `long_running`, `with_ticks`, command spans and command monitoring, which belong to `laravel.foundation`.
- Running a command from a command. A layer can't call the layers that wrap it, so share a function instead.
- Arguments that aren't UTF-8, which `std.cli` reads from bytes but `run` doesn't take.
- Options that require `=`, and at least a number of values, which `std.cli` doesn't have.
- Color in a command's own `--help` page, and the choices in the error of an option without its value:
  `std.cli` renders the first and keeps the second private.
