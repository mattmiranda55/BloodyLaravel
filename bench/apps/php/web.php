<?php

use App\Models\User;
use Illuminate\Support\Facades\Route;

Route::get('/page', fn () => view('users', ['users' => User::query()->orderBy('id')->limit(50)->get()]));
