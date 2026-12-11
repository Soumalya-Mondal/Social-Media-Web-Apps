# Social Media Web Apps

**Generate a connected social-media dataset with Python and SQLite, and explore synthetic users, posts, and reactions through a Flask API.**

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/API-Flask-000000?logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white)
![uv](https://img.shields.io/badge/Package_Manager-uv-DE5FE9?logo=uv&logoColor=white)

A lightweight, configurable pipeline that creates synthetic users with demo password hashes, posts, authorship relationships, and reactions in a local database. It provides sample data for application prototyping, SQL practice, and engagement analysis without requiring real user information. A separate Flask application returns JSON samples of user profiles and posts, including author names, reaction counts, and the names of users who reacted.

> **Current scope:** The project implements a database-generation pipeline and three read-only API endpoints: `GET /`, `GET /api/users`, and `GET /api/posts`. The list endpoints each return at most 100 randomly selected records; they are not paginated feeds. The `templates/` directory contains a standalone sample page, stylesheet, and JavaScript file, but they are not connected to Flask. There is no integrated social-media frontend, authentication, or API for creating, updating, or deleting records.

## Contents

- [Features](#features)
- [Quick start](#quick-start)
- [Configuration](#configuration)
- [API reference](#api-reference)
- [How it works](#how-it-works)
- [Python script reference](#python-script-reference)
- [Database model](#database-model)
- [Explore the data](#explore-the-data)
- [Sample page](#sample-page)
- [Project structure](#project-structure)
- [Behavior and limitations](#behavior-and-limitations)
- [Troubleshooting](#troubleshooting)
- [License](#license)

## Features

- **Synthetic user profiles** — Generate names, ages, email addresses, and address details with Faker.
- **Demo password hashes** — Store a separately salted Argon2id hash of each user's own generated `user_id` as their demo password; this does not implement authentication.
- **Generated post content** — Create titles and multi-paragraph bodies with unique post IDs.
- **Random authorship** — Assign each generated post to a randomly selected user.
- **Simulated reactions** — Populate user–post interactions with `Like` or `DisLiKe` statuses.
- **Configurable volume** — Control user, post, and reaction counts through environment variables.
- **Local storage** — Store all records in a single SQLite database; no database server is required.
- **User profiles API** — Retrieve up to 100 random profiles through `GET /api/users`, without exposing user IDs, password hashes, or timestamps.
- **Posts and reactions API** — Retrieve up to 100 random posts through `GET /api/posts`, with author names, like/dislike counts, and lists of reacting users' names.
- **Stage-level reporting** — Receive success messages or errors identifying the script and processing step.

## Quick start

### Prerequisites

- Python **3.11 or newer**. The repository's `.python-version` currently pins **3.15**.
- [uv](https://docs.astral.sh/uv/getting-started/installation/) for dependency and environment management.

### 1. Clone the repository

```bash
git clone https://github.com/Soumalya-Mondal/Social-Media-Web-Apps.git
cd Social-Media-Web-Apps
```

### 2. Install dependencies

```bash
uv sync
```

`uv sync` creates the local `.venv` environment and installs dependencies from `uv.lock`.

| Dependency | Minimum declared version | Purpose |
| --- | --- | --- |
| `argon2-cffi` | `25.1.0` | Argon2 password hashing for generated users |
| `faker` | `40.69.0` | Synthetic profile and post content |
| `flask` | `3.1.3` | JSON API and development server |
| `python-dotenv` | `1.2.4` | Load generation settings from `.env` |

SQLite support is included in Python's standard library. The generators also use `zoneinfo` and require timezone data for `Asia/Kolkata`.

### 3. Configure generation

```bash
cp -n .env.example .env
```

Copy the example only if you do not already have a `.env` file; the command above preserves an existing file. On Windows, copy `.env.example` to `.env` with your file manager or shell.

The supplied example requests **1,000,000 reaction records**. For a smaller first run, edit `.env` to use:

```dotenv
USER_COUNT=10
POST_COUNT=100
POST_LIKE_COUNT=1000
```

### 4. Run the pipeline

> [!WARNING]
> Each run deletes the existing `database/DummySocialMedia.db` before generating a new dataset. Back up any data you want to keep before running the script.
> Stop the API and close other database connections before regenerating data.

Run from the repository root:

```bash
uv run dummydatacreate.py
```

The pipeline creates the `database/` directory if needed, prints stage-level success or error messages, and writes the generated data to:

```text
database/DummySocialMedia.db
```

With the smaller configuration above, a successful run creates **10 users, 100 posts, 100 authorship mappings, and 1,000 reaction records**.

Check the output for errors before starting the API. A helper-reported failure exits with code `1`, but some exceptions caught by the entry point only print an error and allow later stages to run; the exit code alone is not a reliable success check.

### 5. Start the API

Run from the repository root:

```bash
uv run app.py
```

In another terminal, check the endpoints:

```bash
curl http://127.0.0.1:5000/
curl http://127.0.0.1:5000/api/users
curl http://127.0.0.1:5000/api/posts
```

The application listens on `0.0.0.0:5000`; use `http://127.0.0.1:5000` to access it locally. Press `Ctrl+C` to stop it. Starting the API does not generate data. The home endpoint works without a database, but the two list endpoints currently fail with HTTP `500` if the database file is missing; generate the dataset before requesting them.

> [!WARNING]
> `app.py` enables Flask's debug mode and binds to all network interfaces. Use it only for development on a trusted network, not as a production deployment.

### Use a different Python version

To override the pinned Python version, use the same supported interpreter for synchronization and execution. For example:

```bash
uv sync --python 3.11
uv run --python 3.11 dummydatacreate.py
uv run --python 3.11 app.py
```

## Configuration

`dummydatacreate.py` loads `.env` with `python-dotenv`. Environment variables already set in the process take precedence over values in `.env`.

| Variable | Controls | `.env.example` value | Fallback when unset |
| --- | --- | ---: | ---: |
| `USER_COUNT` | Number of user profiles | `10` | `10` |
| `POST_COUNT` | Number of posts | `1000` | `100` |
| `POST_LIKE_COUNT` | Number of reaction records, across both statuses | `1000000` | `100000` |

Use integer values. For a complete dataset with posts and reactions, keep `USER_COUNT` and `POST_COUNT` greater than zero and `POST_LIKE_COUNT` non-negative. Counts are not explicitly validated by the scripts:

- Zero or negative counts skip that generator's insertion loop; negative counts are not rejected and may still appear in its success message.
- With posts but no users, authorship assignment fails when choosing a random user ID.
- A positive reaction count requires both users and posts; otherwise reaction generation fails when choosing a random ID from an empty list.
- Non-integer values cause a configuration error, but the entry point can continue into later stages, including database deletion, and finish with exit code `0` despite errors. Validate `.env` before running and back up existing data first.

These settings control generation counts only; they do not change the API host, port, or debug mode, which are fixed in `app.py`. The demo password source and Argon2 parameters are fixed in `randomusergenerator.py`; see [Demo password hashes](#demo-password-hashes). There is no command-line count option or configurable database path.

The generated database and local `.env` file are excluded from Git through `.gitignore`.

## API reference

All three routes use `GET`. The home response contains `status` and `message`; successful list responses contain `status` and a `users` or `posts` array. Handled helper errors return JSON with `status` and `message` and HTTP `500`. The HTTP handlers do not expose the helpers' internal `file_name` or `step` fields.

Flask also supplies the usual automatic `HEAD` and `OPTIONS` handling for these routes; no application routes for `POST`, `PUT`, `PATCH`, or `DELETE` are defined. The former `/status` route is not registered and returns HTTP `404`.

| Method | Path | Purpose | HTTP status |
| --- | --- | --- | --- |
| `GET` | `/` | Confirm that the home handler responds | `200` on success; `500` if the helper reports an error |
| `GET` | `/api/users` | Return up to 100 randomly selected user profiles | `200` on success; `500` on a database query error or missing database |
| `GET` | `/api/posts` | Return up to 100 randomly selected posts with authors and reactions | `200` on success; `500` on a database query error or missing database |

### Home response

```json
{
  "status": "SUCCESS",
  "message": "Home Route Executed Successfully"
}
```

### User profiles: `GET /api/users`

The helper queries `user_details` using `ORDER BY RANDOM() LIMIT 100`. Each user object includes exactly these fields:

| Field | JSON type | Description |
| --- | --- | --- |
| `user_name` | string | Generated full name |
| `user_age` | integer | Age between 18 and 60 |
| `user_email` | string | Generated email address |
| `user_address` | string | Generated street address |
| `user_city` | string | Generated city |
| `user_country` | string | Generated country |

Illustrative response; values vary on every dataset generation:

```json
{
  "status": "SUCCESS",
  "users": [
    {
      "user_name": "Alice Morgan",
      "user_age": 28,
      "user_email": "alice@example.com",
      "user_address": "123 Example Street",
      "user_city": "Example City",
      "user_country": "Example Country"
    }
  ]
}
```

User IDs, password hashes, database row IDs, and insertion timestamps are not returned.

### Posts with reactions: `GET /api/posts`

The helper samples `post_details` using `ORDER BY RANDOM() LIMIT 100`, looks up author names through `post_to_user_map` and `user_details`, and collects reaction names through `post_like_map` and `user_details`.

| Field | JSON type | Description |
| --- | --- | --- |
| `author_name` | string | Mapped author's name, or `Unknown` if no joined author is found |
| `post_title` | string | Generated post title |
| `post_body` | string | Generated multi-paragraph body |
| `like_count` | integer | Length of `liked_users_list` |
| `dislike_count` | integer | Length of `disliked_users_list` |
| `liked_users_list` | array of strings | User names from joined `Like` reaction records |
| `disliked_users_list` | array of strings | User names from joined `DisLiKe` reaction records |

Illustrative response with shortened title/body text:

```json
{
  "status": "SUCCESS",
  "posts": [
    {
      "author_name": "Alice Morgan",
      "post_title": "An example generated post title",
      "post_body": "An example paragraph.\n\nAnother example paragraph.",
      "like_count": 2,
      "dislike_count": 1,
      "liked_users_list": ["Jordan Lee", "Jordan Lee"],
      "disliked_users_list": ["Casey Taylor"]
    }
  ]
}
```

Post IDs, author IDs, database row IDs, and timestamps are not returned. A post with no joined reactions has zero counts and empty reaction lists. Repeated user–post reaction records produce repeated names and are counted separately; these are **record counts**, not counts of distinct users. Reactions referencing nonexistent users are omitted by the join.

### Sampling and empty results

- Each list request returns **at most 100 records** in random order. Repeated requests can return different records or a different order.
- There is no pagination, filtering, search, configurable limit, total-record count, or individual-user/post endpoint. Query parameters do not change the implemented queries.
- The user and post samples are independent: the users returned by `/api/users` are not necessarily the authors or reacting users in `/api/posts`.
- Existing tables with no records return HTTP `200` with `{"status": "SUCCESS", "users": []}` or `{"status": "SUCCESS", "posts": []}`.
- Reaction lists are not capped at 100; the posts endpoint includes all joined reaction records for the sampled posts.

### Errors and missing databases

An existing database with a missing required table returns HTTP `500` with a JSON error. For example, requesting `/api/users` against an empty SQLite database produces:

```json
{
  "status": "ERROR",
  "message": "no such table: user_details"
}
```

Other handled database errors are returned in `message` as reported by SQLite. `/api/users` requires `user_details`; `/api/posts` requires all four project tables. `/` does not check the database.

> [!WARNING]
> A missing database file currently follows a different error path. Both list helpers return `status: SUCCESS` with the plain-text message `Database File Does Not Exist`, but their HTTP handlers attempt to parse that message with `json.loads()`. This raises an unhandled `JSONDecodeError` and produces HTTP `500` with an HTML error/debug page rather than the JSON error format above. Run `dummydatacreate.py` successfully and start both entry points from the repository root.

## How it works

```mermaid
flowchart LR
    A[Load configuration] --> B[Reset database]
    B --> C[Create tables]
    C --> D[Generate users]
    D --> E[Generate posts]
    E --> F[Assign authors]
    F --> G[Generate reactions]
```

`dummydatacreate.py` orchestrates the stages in order using the five helper functions in `supportscripts/dummydatageneration/`. Each helper function returns a dictionary containing `status`, `file_name`, `step`, and `message`. When a function returns an `ERROR` status, the entry point reports the failure and exits with code `1`.

`app.py` is a separate entry point. It registers three Flask routes and delegates to `home_route()`, `users_api_endpoint(database_file_path)`, and `posts_api_endpoint(database_file_path)`. The two list helpers serialize their results as JSON strings in the internal `message` field; the route handlers decode those strings and return structured `users` or `posts` arrays. Starting the API does not run the generator, create tables, or reset the database. Both entry points resolve `database/DummySocialMedia.db` relative to the current working directory.

## Python script reference

The project contains **10 Python scripts**: two entry points, five generation helpers, and three API helpers.

| Script | Entry point or function | Responsibility |
| --- | --- | --- |
| `app.py` | `uv run app.py` | Construct the Flask app, register `/`, `/api/users`, and `/api/posts`, and start the development server |
| `dummydatacreate.py` | `uv run dummydatacreate.py` | Load counts, create the database directory, delete any existing database, and call the generation helpers in order |
| `supportscripts/dummydatageneration/dbtablecreate.py` | `db_table_create(database_file_path)` | Create the four SQLite tables if they do not already exist |
| `supportscripts/dummydatageneration/randomusergenerator.py` | `random_user_generator(database_file_path, user_count)` | Generate unique user IDs, Faker profiles, Argon2id demo password hashes, and timestamps |
| `supportscripts/dummydatageneration/randompostgenerator.py` | `random_post_generator(database_file_path, post_count)` | Generate unique post IDs, titles, bodies, and timestamps |
| `supportscripts/dummydatageneration/posttousermapping.py` | `post_to_user_mapping(database_file_path)` | Load all user and post IDs, choose one random author for each post, and insert authorship rows |
| `supportscripts/dummydatageneration/postlikemap.py` | `post_like_map(database_file_path, post_like_count)` | Load all user and post IDs and insert randomly selected user–post–status combinations |
| `supportscripts/apibackend/homeroute.py` | `home_route()` | Return the home-route success message without accessing the database |
| `supportscripts/apibackend/usersapiendpoint.py` | `users_api_endpoint(database_file_path)` | Return a JSON-string sample of up to 100 random user profiles without IDs or password hashes |
| `supportscripts/apibackend/postsapiendpoint.py` | `posts_api_endpoint(database_file_path)` | Return a JSON-string sample of up to 100 random posts enriched with author names and reaction details |

The generation helpers and both list API helpers accept the database path explicitly; `home_route()` takes no arguments. All helpers return a dictionary with `status`, `file_name`, `step`, and `message`, and do not load `.env` themselves. Running a helper file directly does not generate data or start a server—it only defines its function. Call the two entry-point scripts for the normal workflow.

## Database model

| Table | Purpose | Main fields |
| --- | --- | --- |
| `user_details` | User profiles and demo password hashes | `user_id`, `user_name`, `user_age`, `user_email`, `user_password_hash`, `user_address`, `user_city`, `user_country`, `row_inserted_at` |
| `post_details` | Post content | `post_id`, `post_title`, `post_body`, `post_inserted_at` |
| `post_to_user_map` | Post authorship | `post_id`, `user_id`, `row_inserted_at` |
| `post_like_map` | User reactions to posts | `post_id`, `user_id`, `like_status` |

Every table also has an auto-incrementing integer `id` primary key. All listed fields are `NOT NULL`; `user_age` is an `INTEGER`, and the remaining fields are `TEXT`. The three address fields default to `'Unknown'` in the schema, although the generator supplies Faker values for them.

The schema requires unique user and post IDs, checks that IDs are eight characters long, constrains user ages to 18–60, checks that email values contain `@`, and restricts reaction statuses to `Like` or `DisLiKe`. `user_password_hash` is a required `TEXT NOT NULL` field; the schema does not validate the hash format or require unique email addresses.

### Relationships and generated values

- Users and posts receive **unique eight-character IDs** composed of uppercase letters and digits.
- IDs and mapping choices use Python's `secrets` module; Faker supplies profile and post text. Neither source has a project-level seed setting.
- User ages range from **18 to 60**.
- Post titles contain **10–20 words**; bodies contain **3–5 paragraphs**, each with **50–100 words**.
- During a fresh pipeline run, every post receives one author; a user may author multiple posts.
- Both mapping tables declare foreign keys to `user_details` and `post_details`.
- Reaction status values are exactly `Like` and `DisLiKe`.
- User, post, and authorship timestamps use ISO 8601 formatting with the **Asia/Kolkata** timezone. Reaction records do not have timestamps.

### Demo password hashes

`random_user_generator()` creates an `argon2.PasswordHasher` and calls `password_hasher.hash(generated_user_id)` for every user, using each user's unique eight-character `user_id` as the demo password. Only the resulting encoded hash is stored in `user_password_hash`; there is no plaintext password column. The hasher uses Argon2id by default and generates a fresh random salt for each hash, so hashing the same demo password again normally produces a different encoded hash.

The generator explicitly sets these parameters:

| Parameter | Value | Meaning |
| --- | --- | --- |
| `time_cost` | `3` | Number of iterations |
| `memory_cost` | `65536` | Memory cost in KiB: **64 MiB per hash** |
| `parallelism` | `4` | Number of parallel lanes |
| `hash_len` | `32` | Hash length in bytes |
| `salt_len` | `16` | Salt length in bytes |

> [!WARNING]
> The demo password is derived from each user's generated `user_id` for synthetic data only, not a secure credential policy. The plaintext password is never stored, but knowing the `user_id` lets you reconstruct the input that was hashed. The project has no login, password-verification, registration, or password-management endpoints. Do not use these generated credentials for real accounts.

## Explore the data

Open `database/DummySocialMedia.db` with a SQLite-compatible database viewer. If the optional SQLite command-line client is installed, you can also use:

```bash
sqlite3 database/DummySocialMedia.db
```

### Check record counts

```sql
SELECT 'users' AS dataset, COUNT(*) AS total FROM user_details
UNION ALL
SELECT 'posts', COUNT(*) FROM post_details
UNION ALL
SELECT 'authorships', COUNT(*) FROM post_to_user_map
UNION ALL
SELECT 'reactions', COUNT(*) FROM post_like_map;
```

### View posts with their authors

```sql
SELECT
    p.post_id,
    p.post_title,
    u.user_name AS author
FROM post_details AS p
JOIN post_to_user_map AS m ON m.post_id = p.post_id
JOIN user_details AS u ON u.user_id = m.user_id
LIMIT 10;
```

### Find posts with the most like records

```sql
SELECT
    p.post_id,
    p.post_title,
    SUM(CASE WHEN r.like_status = 'Like' THEN 1 ELSE 0 END) AS like_count,
    SUM(CASE WHEN r.like_status = 'DisLiKe' THEN 1 ELSE 0 END) AS dislike_count
FROM post_details AS p
LEFT JOIN post_like_map AS r ON r.post_id = p.post_id
GROUP BY p.post_id, p.post_title
ORDER BY like_count DESC
LIMIT 10;
```

These totals count reaction **records**, not distinct users; the generator permits repeated user–post pairs.

## Sample page

`templates/index.html` is a standalone **Hello, World!** page that loads `templates/style/style.css` and `templates/script/script.js`. You can open the HTML file directly in a browser to view the sample styling; the JavaScript only logs a message when the page loads.

This is a placeholder, not a feed or dashboard. `app.py` does not call `render_template()`, serve these assets through a configured route, or connect the page to the API. Visiting `/` returns the JSON home response, not this HTML page.

## Project structure

```text
Social-Media-Web-Apps/
├── app.py                               # Flask API entry point
├── dummydatacreate.py                   # Pipeline entry point
├── supportscripts/
│   ├── apibackend/
│   │   ├── homeroute.py                 # Home response helper
│   │   ├── usersapiendpoint.py          # Random user profile sample
│   │   └── postsapiendpoint.py          # Random posts, authors, and reactions
│   └── dummydatageneration/
│       ├── dbtablecreate.py             # Database schema creation
│       ├── randomusergenerator.py       # Synthetic users and Argon2 password hashes
│       ├── randompostgenerator.py       # Synthetic post generation
│       ├── posttousermapping.py         # Random author assignment
│       └── postlikemap.py               # Random reaction generation
├── templates/                           # Standalone sample; not wired to Flask
│   ├── index.html                       # Hello, World! page
│   ├── style/style.css                  # Sample page styles
│   └── script/script.js                 # DOM-ready console message
├── database/
│   └── DummySocialMedia.db              # Generated at runtime; Git-ignored
├── sample.txt                           # Reference snippets for Argon2 hashing/verification
├── .env.example                         # Sample generation settings
├── .env                                 # Local settings; user-created, Git-ignored
├── .gitignore                           # Excludes local data, environments, caches
├── .python-version                      # Pinned Python interpreter
├── pyproject.toml                       # Project metadata and dependencies
├── uv.lock                              # Dependency lockfile
├── LICENSE                              # MIT license
└── README.md
```

## Behavior and limitations

- **Fresh datasets only:** The entry point attempts to delete the database before creating a new dataset. If deletion fails, it prints an error and can continue against the old database; do not assume a clean reset after an error.
- **No schema migrations:** `db_table_create()` uses `CREATE TABLE IF NOT EXISTS`, so it does not add `user_password_hash` to an older `user_details` table. Back up any existing data before regenerating through `dummydatacreate.py`; calling table creation alone does not upgrade an existing database.
- **Random, non-reproducible data:** Generation has no configurable seed. Profiles and post content are synthetic, not real social-media data.
- **Repeated reactions are allowed:** The same user can have multiple records, including different statuses, for the same post. The table does not represent one current reaction per user and post.
- **Foreign keys are declared but not enabled:** The scripts do not turn on SQLite's connection-level foreign-key enforcement.
- **Authorship uniqueness is not enforced by the schema:** The pipeline creates one mapping per post on a fresh run, but rerunning the mapping function independently can add duplicates.
- **Run from the repository root:** The database location is resolved from the current working directory.
- **Large counts take time:** Records are inserted one at a time. Mapping helpers load all user and post IDs into memory, and the schema has no additional indexes on the mapping columns. Start small before requesting millions of reactions.
- **Password hashing adds cost:** Each user requires a separate Argon2 hash with a 64 MiB memory cost. Increasing `USER_COUNT` adds hashing work; the user-generation loop processes users sequentially.
- **Generation is not atomic:** Tables and generation stages commit separately. A failed run can leave a partially populated database. Some entry-point exceptions are printed without immediately terminating, so inspect the console for `ERROR` messages as well as the exit code.
- **Read-only random samples:** The API exposes profiles and enriched posts, not complete or paginated datasets. It does not expose stable IDs, accept filters, or implement write operations.
- **Potentially large post responses:** Sampling limits the number of posts, not the size of their bodies or reaction lists. Duplicate reactions are retained, so high reaction counts can produce large responses and expensive queries.
- **Missing-database error handling:** The list routes currently attempt to decode a plain-text missing-file message as JSON, causing an unhandled HTTP `500` error. Generate the database before using them.
- **Development-only API:** Debug mode is enabled, database errors are returned directly, and there is no authentication or authorization. Generated emails and addresses are available through `/api/users`, while `/api/posts` includes authors' and reacting users' names. Keep this API restricted to synthetic data and trusted development environments; the sample page is not integrated.
- **Reference snippets are not application features:** `sample.txt` contains interactive Argon2 hashing and password-verification examples. Neither entry point uses it; it does not add login or verification endpoints.
- **Script-based startup:** The Flask application is created inside `if __name__ == '__main__'`. Use `uv run app.py`; simply importing `app` or using `flask --app app run` does not construct the application.
- **No automated test suite is included:** The repository does not currently contain tests or test-tool configuration.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| `uv` cannot locate the pinned Python interpreter | Select an available Python version satisfying `>=3.11` with `--python` for both synchronization and execution. |
| A Python module cannot be imported | Run `uv sync`, then use `uv run` from the repository root so the installed dependencies are available. |
| User generation reports `No module named 'argon2'` | Run `uv sync` to install the declared `argon2-cffi` dependency, then rerun using `uv run`. |
| User generation reports `table user_details has no column named user_password_hash` | An older schema is being reused. Table creation alone does not migrate it; back up the data before running `dummydatacreate.py`, which replaces the database with the current schema. |
| A list endpoint returns an HTML HTTP `500` page or `JSONDecodeError` | Check that `database/DummySocialMedia.db` exists and both scripts were launched from the same repository root. A missing database currently triggers a decoding error in the route handler; generate the dataset first. |
| `/api/users` or `/api/posts` returns JSON with `no such table: ...` | The database exists but lacks a required table. Review generation errors; back up any existing data before rerunning the generator. |
| A list endpoint returns an empty array | The required tables exist but contain no users or posts. Check configured counts and generation errors. |
| API results change between requests or stop at 100 records | This is expected: both list helpers use `ORDER BY RANDOM() LIMIT 100`. Use SQL to inspect the complete dataset. |
| Reaction lists repeat a name or counts exceed the number of users | Reactions are separate records, not unique user–post pairs, and names are not unique identifiers. Counts match the lengths of the returned lists. |
| Generation fails while choosing a random ID | Check that users exist before assigning authors, and that both users and posts exist before generating reactions. |
| Counts do not match `.env` | Check for process-level environment variables overriding `.env`, and inspect the generation output for errors. |
| Generation reports an invalid integer or a negative count | Set all counts to valid non-negative integers; use positive user and post counts when generating authorships and reactions. The scripts do not reject negative values or reliably stop after configuration errors. |
| Visiting `/` shows JSON instead of the sample page | This is expected: the home route returns JSON. Open `templates/index.html` directly to view the standalone sample. |
| `No time zone found with key Asia/Kolkata` | Ensure IANA timezone data is available to Python's `zoneinfo`, through the system timezone database or the `tzdata` package in the running environment. |
| Port `5000` is already in use | Stop the process already using the port before starting `app.py`; the script's port is not configurable through `.env`. |

## License

This project is licensed under the [MIT License](LICENSE).

```text
MIT License

Copyright (c) 2026 Soumalya Mondal

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
