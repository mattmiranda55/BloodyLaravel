# laravel.view

Server-rendered HTML: templates in `resources/views`, the page's `<head>`, and Vite's tags.

```html
{# resources/views/greeting.html #}
{% extends "layouts.app" %}
{% block content %}<h1>Hello, {{ name }}</h1>{% endblock %}
```

```blood
let config = laravel.view.Config { finder: laravel.view.Finder { directory: "resources/views" } }
config.share("year", 2026i64)?
provide {
    std.Log.Null, std.sys.Clock.Fixed, std.sys.MemFs,
    laravel.lang.Translator.English, laravel.context.Context.Scoped(laravel.context.Values {}),
    laravel.view.vite.Assets.Files(laravel.view.vite.Options { public_dir: "public" }),
    laravel.view.Engine.Plain, laravel.view.Views.Files(config),
    // These are new for each request...
    laravel.head.Document.Scoped(laravel.head.Config {}, laravel.head.Page {}),
    laravel.view.Site.Detached, laravel.view.Renderer.Scoped,
} {
    laravel.head.merge(laravel.head.Head.new().title("Welcome"))
    let page = laravel.view.View.page("greeting").with("name", "Taylor").render()?
}
```

`laravel.view.Config.for_app(config)` and `laravel.view.vite.Options.for_app(config.app)` take the
paths, the name and the debug mode from the application's configuration.

## Adding functions, filters and tests

Write a layer for `laravel.view.Engine`, whose `call`, `filter`, `check` and `render` get a name and
answer `.None` for the ones they don't have. `render` turns files with other extensions, such as
Markdown, into HTML. `Engine.Test` in `renderer_tests.blood` is an example of each.

## Ported

- MiniJinja's language, with autoescaping: expressions, `if`, `for`, `set`, `with`, `block`,
  `extends`, `include`, `macro`, `call`, `import`, `filter`, `raw` and whitespace control. Errors have
  the file and the line. Recursion and the size of the output are limited, so a template can't stop
  the server.
- MiniJinja's built-in filters, tests and functions, and Laravel's `attributes()`, `error()`, `date`,
  `for_humans`, `js`, `__()`, `url()`, `route()`, `csrf_field()`, `session()`, `old()`, `head()`,
  `vite()`, `vite_react_refresh()`, `csp_nonce()`, and `vite_ready()`, which says whether there's a build or a dev server. Without either, `vite()` fails as in PHP's Laravel, where Laravel for Rust only logs it.
- Views by dotted names, packages' views (`shop::cart`), shared data, form errors, fragments, plain
  text for emails, and a cache of templates outside debug mode.
- `laravel.head`: titles and their template, descriptions, canonical links, robots, Open Graph,
  Twitter cards, icons and any other `<meta>` or `<link>`, error pages, and Inertia's keys.
- `laravel.view.vite`: the hot file, the manifest, preloads, nonces and React Refresh.

## Left out of the proof of concept

- In `laravel.head`: schema.org data, `og:video` and `og:audio`, metadata on routes and route
  groups, metadata for one error status, and the testing helpers.

A render stops with an error after 2 million steps or 64 MiB of output, so a runaway template can't tie up the server. The Rust framework has no such limit.

## Not ported

- `feature()`: the feature package can add it with an `Engine` layer.
- Whole numbers outside 64 bits in arithmetic, which fails with an error. Blood has no 128-bit
  integers.
- `is filter` and `is test`.
- The source of a template on the debug error page. An error has the file and the line. An error
  about a view doesn't say where the view was made, because Blood doesn't tell a function its caller.
- Reading a package's embedded views from disk again in debug mode.
- Turning a view into a response, view routes and error views, which belong to the HTTP packages.
