truncate users restart identity cascade;
insert into users (name, email, email_verified_at, password, remember_token, created_at, updated_at)
select 'User Number ' || i, 'user' || i || '@example.com', '2026-01-02 03:04:05', '$2y$12$abcdefghijklmnopqrstuuJ9m1V0c1Yq8b5n7l2wZ3x4y5z6a7b8c', null, '2026-01-02 03:04:05', '2026-01-02 03:04:05' from generate_series(1, 1000) i;
analyze users;
