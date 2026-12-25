<?php

use App\Models\User;
use Illuminate\Support\Facades\Route;

Route::get('/json', fn () => response()->json(['message' => 'Hello, World!']));
Route::get('/users/{user}', fn (User $user) => $user);
Route::get('/users', fn () => User::query()->orderBy('id')->limit(50)->get());
