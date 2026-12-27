# laravel.process

Runs programs such as `git` or `ffmpeg`, and fakes them in tests.

```blood
namespace app

/// The branch that a repository is on.
fn branch(directory: str) -> str needs { laravel.process.Runner } fails { laravel.Error } {
    let shown = laravel.process.process(["git", "branch", "--show-current"]).path(directory).run()?
    shown.ensure_successful()?.output.trim().clone()
}

test "it reads the branch" {
    let rules: Vec<laravel.process.Rule> = [laravel.process.when("git branch *", laravel.process.result("main\n"))]
    provide { laravel.process.Runner.Fake(rules) } {
        assert branch("site")? == "main"
        laravel.process.assert_ran("git branch --show-current")
    }
}
```

An application provides `Runner.System(base_path, std.sys.Env.snapshot())`, which runs processes in its base path and gives them that environment.

## Ported

- **Commands**: `run(["git", "status"])`, `process([..])` and `shell("cat *.log | wc -l")`. Arguments never pass through a shell unless you call `shell`.
- **Options**: `path`, `timeout` (60 seconds by default), `forever`, `env`, `remove_env`, `without_inheriting_env` and `input`.
- **Results**: `output`, `error_output`, `exit_code`, `successful`, `failed` and `ensure_successful`, which fails with the end of the output.
- **Errors**: a missing program (`has_failed_to_start`) and a process that ran out of time (`has_timed_out`), with what it wrote before it was killed.
- **Fakes**: `Runner.Fake(rules)` with `when`, `sequence` and `stray`; `result(..)` with `error_output`, `exit_code`, `timed_out` and `failed_to_start`; `ran`, `assert_ran`, `assert_ran_times`, `assert_ran_in_order`, `assert_ran_where`, `assert_not_ran` and `assert_nothing_ran`.

## Left out of the proof of concept

- Processes in the background (`start`, `wait`, `signal`), and reading output while a process runs (`on_output`, `chunks`).
- `idle_timeout` and `quietly`.
- Output as bytes. Invalid UTF-8 is replaced.
- Fakes that compute their result from the process. Blood can't store closures, so give a rule for each command, or write a `Runner` layer with a `match`.
