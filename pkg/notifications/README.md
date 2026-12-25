# notifications

Laravel's mail in `namespace laravel.mail`, and notifications by email and in the database in `namespace laravel.notification`.

```blood
@derive(Copy, std.Json, laravel.mail.Mailable)
@laravel.mail.Mailable(subject: "Order {order_id} shipped", view: "mail.order-shipped")
pub struct OrderShipped { pub order_id: i64 }

@derive(Copy, std.Json)
pub struct InvoicePaid { pub invoice_id: i64 }

impl laravel.notification.Notification<User> for InvoicePaid {
    fn notification_name(_paid: InvoicePaid) -> str { "invoice-paid" }
    fn mail(paid: InvoicePaid, to: User) -> Option<laravel.mail.Message> fails { laravel.Error } {
        .Some(
            laravel.notification.MailMessage.new()
                .line("Invoice #${paid.invoice_id} is paid.")
                .action("View Invoice", "https://example.com/invoices/${paid.invoice_id}")
                .build(),
        )
    }
    fn database(paid: InvoicePaid, to: User) -> Option<std.json.Value> fails { laravel.Error } {
        .Some(laravel.queue.encode_data(paid)?)
    }
}

laravel.mail.to("taylor@laravel.com").cc("sales@example.com").queue(OrderShipped { order_id: 42 })?
laravel.notification.send(user, InvoicePaid { invoice_id: 7 })?
```

`User` implements `laravel.notification.Notifiable`, whose `mail_address` and `database_key` say where each channel reaches them. Provide `Mailer.Configured(config.mail)` with `laravel.view.Renderer`, call `laravel.mail.add_views(mut views)` on the view configuration, and give the worker the `MailJobs` layer for queued email. `Notifications.Database` stores notifications, and `Notifications.MailOnly` is for an application that has none to store.

In tests, provide `Mailer.Fake(config)` or `Notifications.Fake`. Both still build and render every message.

## Ported

- **Messages.** Sender, recipients, copies, reply-to, subject, HTML and text from views or strings, headers, tags, attachments and inline images. A view's plain text body is made from its HTML.
- **Mailables.** `@derive(laravel.mail.Mailable)` with a subject that names fields, views, recipients and attachments, or an `impl` with `build`.
- **Refusals.** A line break or control character in an address, name, subject, header, tag or file name fails the send, as do headers that the message writes itself, no recipients and more than 25 MiB of attachments.
- **Mailers.** Resend with the email's ID as its idempotency key, `log`, and `failover`.
- **Queued email.** Rendered when it's queued, encrypted with the application's key, and sent by a worker with `MAIL_QUEUE_TRIES` and its waits. An email that the provider refuses fails without more tries.
- **Fakes.** `sent`, `queued`, `assert_sent`, `assert_sent_to`, `assert_queued`, `assert_nothing_sent` and the rest.
- **The mail design.** `laravel::mail.message`, `laravel::mail.layout` and `laravel::mail.components`.

## Added

Laravel for Rust has neither of these. Names and wording follow Laravel for PHP.

- **`MailMessage`** and the `database` channel: `create_table`, `all`, `unread`, `mark_as_read` and `mark_all_as_read`.
- **`Email.to_mime()`** writes the raw message, for a mailer of your own.

## Different

- A channel is used when its method returns a message, so there's no `via`.
- `laravel.notification.queue` queues only the email. It stores the database row at once.
- In a transaction, email goes to the `database` queue on the same connection with the transaction. Another queue gets it at once, before the commit.

## Not ported

- **SMTP.** Laravel for Rust has no SMTP mailer or configuration for one.
- **Amazon SES.** Its request signing is left out of the proof of concept. A `ses` mailer fails with an error that says so.
- **SMS, Slack, and channels from packages.** Left out of the proof of concept.
- **Resend templates and topics, a receiver's own locale, email previews as responses, and sending in the background.** Left out of the proof of concept.
- **Attachments from storage or a URL.** Pass the bytes to `Attachment.from_bytes`.
