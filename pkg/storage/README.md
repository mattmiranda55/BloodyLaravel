# laravel.storage

Files on named disks: directories on the server, or memory in tests.

```blood
provide { laravel.storage.Disks.Local(config.filesystems), std.sys.SystemFs } {
    laravel.storage.put("reports/may.csv", "name,total\n")?
    let text = laravel.storage.get_text("reports/may.csv")?

    let avatars = laravel.storage.disk("public")
    let path = avatars.put_file("avatars", avatar)?       // an UploadedFile
    let url = avatars.url(path)?                          // http://localhost/storage/avatars/...
}
```

In a handler, `laravel.storage.download("invoices/1.pdf", "Invoice.pdf")?` sends a file. To serve the
disks' files at their URLs, provide `ServeStorage` after `Kernel.Routing`:

```blood
provide { .., Kernel.Dispatch, Kernel.Routing, laravel.storage.ServeStorage, .. } { .. }
```

A test provides `Disks.Fake` instead, and checks what was stored:

```blood
laravel.storage.disk("public").assert_exists("avatars/chosen.png")?
```

When the client names the file, turn a missing one into a 404:
`laravel.storage.get(path) catch { e => fail laravel.storage.or_404(e) }`.

## Ported

- `get`, `get_text`, `json`, `put`, `append`, `exists`, `missing`, `size`, `last_modified`, `mime_type`,
  `delete`, `delete_many`, `copy_to`, `move_to`, and copies and moves between disks.
- `files`, `all_files`, `directories`, `all_directories`, `make_directory`, `delete_directory`.
- `put_file` and `put_file_as` for uploads. The extension comes from the file's contents.
- `url`, `temporary_url`, `temporary_download_url` and `temporary_upload_url`, signed with `APP_KEY`.
- `download` and `response`, with ranges and `HEAD`, and headers that keep an uploaded page's scripts
  from running.
- `ServeStorage`: mounts for public and private disks, nested mounts, and signed uploads.
- `Disks.Fake`, with `assert_exists`, `assert_missing` and `assert_contents`.
- Paths with `..`, absolute paths, backslashes and control characters are refused, and so are links that
  lead outside the disk's root.

## Not ported

- S3, Laravel Cloud and read-through disks: left out of the proof of concept. Using one fails with an
  error that names the disk.
- Streamed reads and writes: left out of the proof of concept. Copies, appends and uploads hold the
  file in memory. Downloads from a local disk are read by the HTTP server.
- `avatar.store("avatars")`: a Blood package can't add methods to another package's type. Use
  `disk.put_file("avatars", avatar)`.
- `storage:link`: Laravel for Rust doesn't have it either. It serves public files from their mount.
- Disks built at run time (`storage::build`): left out of the proof of concept.
- `copy` is `copy_to`, and `move` is `move_to`, because Blood reserves the shorter names.
