# laravel.inertia

Renders React, Vue and Svelte pages from handlers, with Inertia's protocol.

```blood
layer AppInertia: laravel.inertia.Middleware {
    fn share(request: laravel.http.Request, move page: laravel.inertia.Page) -> laravel.inertia.Page fails { laravel.Error } {
        page.with("name", "Acme").with("status", request.session.get<str>("status"))
    }
    fn error_page() -> Option<str> { .Some("Error") }
}

layer Pages: laravel.http.Handlers needs { laravel.inertia.Middleware, laravel.url.Urls } {
    fn call(action: str, mut request: laravel.http.Request) -> laravel.http.Response fails { laravel.Error } {
        match action {
            "show" => laravel.inertia.render(request, "Posts/Show")?
                .with("title", "Hello")
                .defer("reviews", { => "Great" })?
                .response()?
            "store" => {
                laravel.inertia.flash(mut request, "toast", "Saved!")?
                laravel.http.Redirect.to("/posts/1")
            }
            _ => fail laravel.abort(404)
        }
    }
}
```

Provide `laravel.inertia.HandleInertiaRequests` right after `laravel.http.Kernel.Dispatch`, before the session's middleware. `web_tests.blood` has the whole list of layers. The root view is `resources/views/app.html`, which shows `{{ inertia_head }}` and `{{ inertia }}` and knows `page.component`.

A prop's callback runs while the page is built, and only when the response has the prop. So put `?` after `lazy`, `optional` and `defer` when their callback can fail.

## Ported

- The page object, first visits through the root view, and JSON for Inertia visits, with `Vary`.
- Props: plain, dotted, `lazy`, `optional`, `defer` with `group`, `defer_rescued`, `always`, `merge`, `prepend`, `deep_merge` and `match_on`, with partial reloads (`only`, `except`, `reset`).
- `Middleware`: shared props, the asset version (Vite's manifest by default), the error component, history encryption, head defaults and the root view.
- A 409 for outdated assets, 303 after `PUT`, `PATCH` and `DELETE`, redirects to a fragment, `location` for other sites, and going back after an empty response.
- Validation errors with error bags, `flash`, `share`, `clear_history`, `encrypt_history` and `preserve_fragment`.
- The page's head as the `head` prop, from `with_head`.
- `route(mut router, uri, component)` for pages without a handler, answered by the `InertiaRoutes` layer.
- Test assertions: `assert_inertia(body)` and the `AssertablePage` checks.

## Not ported

- Server-side rendering, DevTools, and live, once and scroll props, big integers: left out of the proof of concept.
- `append_at` and `prepend_at`, which merge a list inside a prop: left out of the proof of concept.
- `props!`: Blood has no macros. Chain `with`, or pass a struct to `with_all`.
- `defer(..).rescue()`: the callback has already run by then, so it's `defer_rescued(key, { => try .. })`.
- `route.inertia(..)`: Blood can't add methods to another package's type.
- A shared prop that fails takes the other shared props of the error page with it, since `share` fails as a whole.
