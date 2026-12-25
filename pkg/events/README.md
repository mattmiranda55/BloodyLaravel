# laravel.events

Events with synchronous and queued listeners (`laravel.event`), and broadcasting them to browsers through a
Reverb server (`laravel.broadcast`).

```blood
@derive(std.Json, laravel.event.Event)
@laravel.event.Event(private: "orders.{order_id}")
pub struct OrderShipped { pub order_id: i64, pub tracking: str }

pub layer Listeners.App: laravel.event.Listeners needs { laravel.mail.Mailer } {
    fn registered() -> Vec<laravel.event.Listener> { [laravel.event.listen<OrderShipped>("send_tracking").queued()] }

    fn handle(mut call: laravel.event.Call) fails { laravel.Error } {
        match call.listener {
            "send_tracking" => send_tracking(call.event<OrderShipped>()?)?
            _ => fail call.unknown()
        }
    }
}

// In a handler, which `needs { laravel.event.Events }`
laravel.event.dispatch(OrderShipped { order_id: 42, tracking: "TRACK-123" })?

// In a test
provide { laravel.event.Events.Fake } {
    ship_order(42)?
    laravel.event.assert_dispatched_where<OrderShipped> { e => e.order_id == 42 }?
}
```

`Events.Live` needs the application's `Listeners`, a `Broadcaster`, a `Queue`, and the request's `Context`. The
queue worker's process adds `EventJobs` after the application's own `Jobs` layer, which runs queued listeners and
publishes broadcasts.

A transaction holds events until it commits when `Events.Transactional` is beside its connection. What runs after
the commit is delivered by the layers around the connection, so those go in an outer `provide`:

```blood
provide { Database, Listeners.App, laravel.event.Events.Live, laravel.db.AfterCommit.None, laravel.event.AfterCommitEvents, .. } {
    provide { laravel.db.Connection, laravel.event.Events.Transactional } { .. }
}
```

Echo authorizes channels at `POST /broadcasting/auth`: route it, answer it with
`laravel.broadcast.authenticate(mut request)`, and write a `laravel.broadcast.Channels` layer that decides.

## Ported

- `@derive(laravel.event.Event)` with `at_dispatch`, and channels with `{field}` placeholders. `priv` fields and
  `skip` ones aren't broadcast. An `impl` by hand chooses channels, name and payload, or `.None` to skip.
- Listeners in registration order, `at_dispatch` and queued ones with a connection, queue, delay, tries, backoff and
  timeout, `should_queue`, `failed` and releasing. `has_listeners`, and `listing` for `event:list`.
- `dispatch`, `dispatch_with` for broadcast options, and holding events, broadcasts and jobs until a commit.
- `Events.Fake` and `Events.FakeOnly` with their assertions.
- Public, private and presence channels, `Broadcaster.Configured` for the `reverb`, `log` and `discard` connections,
  signed requests in groups of 100 channels, and no retries for what Reverb refuses.
- `send` and `send_now` for messages that aren't events, `Options.to_others`, `except_socket`, `via`, and queues.
- Subscription authorization with patterns, members and signed answers.
- `Broadcaster.Fake` with its assertions.

## Different from Laravel for Rust

- Events need `std.Json`, because listeners get them by name. A listener that dispatches another event calls
  `call.dispatch(event)`, and that event is delivered as soon as the listener returns.
- A broadcast's payload is always taken when the event is dispatched, not at the commit.
- `Events.Fake` drops the messages of `send`. Check those with `Broadcaster.Fake`.

## Not ported (left out of the proof of concept)

- `dispatch_background`: queue the listener.
- Debounced listeners, job middleware on listeners, and faking all events except some.
- Inertia's `broadcast_props`.
- The `event:list` command itself, which belongs to the package with the framework's commands.
- The Reverb server.
- Discovering listeners: Blood has no registry that a compiled function can add itself to.
