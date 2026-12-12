# Social Media Web Apps

**Generate a connected social-media dataset with Python and SQLite, then browse it in the DummySocial web feed or explore it through a Flask API.**

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Web_App-Flask-000000?logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white)
![uv](https://img.shields.io/badge/Package_Manager-uv-DE5FE9?logo=uv&logoColor=white)

A configurable pipeline creates synthetic users with demo password hashes, posts, authorship relationships, and reactions in a local database. It provides sample data for application prototyping, SQL practice, and engagement analysis without requiring real user information. A separate Flask application serves **DummySocial**, a browser feed with server-rendered post cards, page navigation, and expandable lists of reacting users. JSON endpoints also expose random samples of profiles and enriched posts.

> **Current scope:** The application serves the web feed at `GET /` and provides four read-only API routes: `GET /api/users`, `GET /api/posts`, `GET /api/posts_page`, and `GET /api/reactions/<post_id>/<status>`. The feed loads **50 posts per page**, while the two sample endpoints each return at most **100 random records**. Like/dislike buttons **show existing reaction records**; they do not cast a vote or modify the database. There is no authentication or API for creating, updating, or deleting records.

## Contents

- [Features](#features)
- [Quick start](#quick-start)
- [Configuration](#configuration)
- [API reference](#api-reference)
- [How it works](#how-it-works)
- [Python script reference](#python-script-reference)
- [Database model](#database-model)
- [Explore the data](#explore-the-data)
- [Browser feed](#browser-feed)
- [Project structure](#project-structure)
- [Behavior and limitations](#behavior-and-limitations)
- [Troubleshooting](#troubleshooting)
- [License](#license)

## Features

- **Synthetic user profiles** — Generate names, ages, email addresses, and address details with Faker.
- **Demo password hashes** — Store a separately salted Argon2id hash of each user's own generated `user_id` as their demo password; this does not implement authentication.
- **Generated post content** — Create titles and multi-paragraph bodies with unique post IDs.
- **Random authorship** — Assign each generated post to a randomly selected user.
- **Unique simulated reactions** — Create one reaction for every user–post pair, randomly choosing `Like` or `DisLiKe` for each pair.
- **Configurable volume** — Set user and post counts through environment variables; the reaction count is derived automatically as users × posts.
- **Local storage** — Store all records in a single SQLite database; no database server is required.
- **Integrated browser feed** — Browse author names, post bodies, and reaction counts at `/`, using Flask/Jinja templates, CSS, and vanilla JavaScript.
- **Ordered pagination** — Load 50 posts at a time in database insertion order, with previous/next controls and the current page number.
- **Expandable reaction lists** — Click a thumbs-up or thumbs-down button to fetch the names of users with matching reaction records; click the same button again to collapse the list.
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
| `flask` | `3.1.3` | Web routes, Jinja templates, JSON API, and development server |
| `python-dotenv` | `1.2.4` | Load generation settings from `.env` |

SQLite support is included in Python's standard library. The generators also use `zoneinfo` and require timezone data for `Asia/Kolkata`.
The frontend uses plain HTML, CSS, and JavaScript; no Node.js installation, frontend package manager, or asset build is required.

### 3. Configure generation

```bash
cp -n .env.example .env
```

Copy the example only if you do not already have a `.env` file; the command above preserves an existing file. On Windows, copy `.env.example` to `.env` with your file manager or shell.

The supplied example creates **10 users, 1,000 posts, 1,000 authorship mappings, and 10,000 unique reaction records**. For a smaller first run, edit `.env` to use:

```dotenv
USER_COUNT=10
POST_COUNT=100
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

With the smaller configuration above, a successful run creates **10 users, 100 posts, 100 authorship mappings, and 1,000 unique reaction records**. Every post has exactly 10 reactions in total, split randomly between likes and dislikes.

Check the output for errors before starting the API. A helper-reported failure exits with code `1`, but some exceptions caught by the entry point only print an error and allow later stages to run; the exit code alone is not a reliable success check.

### 5. Start the web application

Run from the repository root:

```bash
uv run app.py
```

Open **http://127.0.0.1:5000/** in a browser with JavaScript enabled. The page automatically loads the first 50 posts. Use the `<` and `>` controls below the feed to move between pages, or click a reaction button to view the corresponding users.

In another terminal, check the HTML page and JSON endpoints:

```bash
curl http://127.0.0.1:5000/
curl http://127.0.0.1:5000/api/users
curl http://127.0.0.1:5000/api/posts
curl 'http://127.0.0.1:5000/api/posts_page?page=1'
```

The application listens on `0.0.0.0:5000`; use `http://127.0.0.1:5000` to access it locally. Press `Ctrl+C` to stop it. Starting the application does not generate data. `/` returns the HTML shell even without a database, but loading posts and reactions requires a successfully generated dataset. See [Errors and missing databases](#errors-and-missing-databases) for the current failure behavior.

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

`POST_LIKE_COUNT` is no longer read by the pipeline; remove it from older `.env` files to avoid confusion. `post_like_map()` takes only the database path and calculates the maximum number of unique user–post combinations from the actual table contents: `number of users × number of posts`. On a successful fresh run with positive counts, this equals `USER_COUNT × POST_COUNT`.

| Configuration | Users | Posts | Authorship mappings | Reactions |
| --- | ---: | ---: | ---: | ---: |
| Supplied `.env.example` | 10 | 1,000 | 1,000 | 10,000 |
| Smaller quick-start example / unset-variable fallbacks | 10 | 100 | 100 | 1,000 |

There is no separate reaction-count or reaction-density setting: every user reacts to every post. Use integer values. For a complete dataset with posts and reactions, keep `USER_COUNT` and `POST_COUNT` greater than zero. Counts are not explicitly validated by the scripts:

- Zero or negative counts skip that generator's insertion loop; negative counts are not rejected and may still appear in its success message.
- With posts but no users, authorship assignment fails when choosing a random user ID.
- With no posts, authorship mapping inserts no rows and reaction generation succeeds with zero reactions, even if users exist.
- When either table is empty, calling `post_like_map()` directly succeeds with zero reactions; its insertion loop does not run. In the full pipeline, posts without users fail at the earlier authorship stage.
- Non-integer values cause a configuration error, but the entry point can continue into later stages, including database deletion, and finish with exit code `0` despite errors. Validate `.env` before running and back up existing data first.

These settings control generation counts only; they do not change the server host, port, debug mode, or 50-post page size, which are fixed in `app.py`. The demo password source and Argon2 parameters are fixed in `randomusergenerator.py`; see [Demo password hashes](#demo-password-hashes). There is no command-line count option or configurable database path.

The generated database and local `.env` file are excluded from Git through `.gitignore`.

## API reference

The home route returns **HTML**, not JSON. All four API routes use `GET` and return JSON on success. The sample and reaction routes contain `status` and a `users` or `posts` array; the paginated route returns rendered HTML inside a JSON envelope. Handled helper errors return JSON with `status` and `message` and HTTP `500`. The HTTP handlers do not expose the helpers' internal `file_name` or `step` fields.

Flask also supplies automatic `HEAD` and `OPTIONS` handling; no application routes for `POST`, `PUT`, `PATCH`, or `DELETE` are defined. There is no `/status` or dedicated health-check route.

| Method | Path | Purpose | HTTP status |
| --- | --- | --- | --- |
| `GET` | `/` | Render the DummySocial feed shell from `index.html` | `200` when the template renders |
| `GET` | `/api/users` | Return up to 100 randomly selected user profiles | `200` on success; `500` on a database query error or missing database |
| `GET` | `/api/posts` | Return up to 100 randomly selected posts with authors and reactions | `200` on success; `500` on a database query error or missing database |
| `GET` | `/api/posts_page?page=<number>` | Return up to 50 ordered post cards and pagination metadata | `200` on success; `500` on an invalid range or database error |
| `GET` | `/api/reactions/<post_id>/<status>` | Return names from matching reaction records | `200` on success; `500` on an invalid status or database error |

Stylesheets and scripts are served from `templates/static/` under `/static/`, including `/static/style/style.css` and `/static/script/script.js`.

### Web feed: `GET /`

The response is the HTML document in `templates/index.html`, titled **DummySocial**. It initially contains empty feed and pagination containers. `script.js` fetches `/api/posts_page?page=1` after the DOM loads and inserts the returned post cards. This route does not query the database itself; a successful HTML response does not confirm that the dataset is available.

Use the Flask-served URL rather than opening `templates/index.html` directly: the page depends on `/static/...` assets and same-origin API requests.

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
      "liked_users_list": ["Jordan Lee", "Riley Chen"],
      "disliked_users_list": ["Casey Taylor"]
    }
  ]
}
```

Post IDs, author IDs, database row IDs, and timestamps are not returned. A post with no joined reactions has zero counts and empty reaction lists. Counts are the lengths of the returned name lists. The current schema allows only one reaction per user–post pair, so each user contributes to only one of the two lists for a post. Different users can share a display name; repeated names alone do not imply duplicate reaction records. Reactions referencing nonexistent users are omitted by the join.

### Paginated post cards: `GET /api/posts_page`

```bash
curl 'http://127.0.0.1:5000/api/posts_page?page=2'
```

`page` is **1-based** and defaults to `1`. Each page contains at most **50 posts**, selected with `ORDER BY id LIMIT 50 OFFSET (page - 1) * 50`. Unlike `/api/posts`, this route has a stable insertion-order traversal for an unchanged database.

`page_builder()` retrieves post IDs, titles, bodies, author names, and aggregated like/dislike record counts. Flask renders `posts_page.html`, which includes `post_card.html` for each post. The card currently displays the **author name, body, and reaction counts**, not the title; the post ID appears in its `data-post-id` attribute.

| Field | JSON type | Description |
| --- | --- | --- |
| `status` | string | `SUCCESS` on a successful request |
| `posts_html` | string | Rendered post-card HTML, not an array of post objects |
| `current_page` | integer | Parsed page number requested by the client |
| `total_pages` | integer | Total post count divided by 50, rounded up |
| `total_posts` | integer | Count of all rows in `post_details` |

Illustrative response for 101 posts, with shortened HTML:

```json
{
  "status": "SUCCESS",
  "posts_html": "<article class=\"post card\" data-post-id=\"AB12CD34\">...</article>",
  "current_page": 2,
  "total_pages": 3,
  "total_posts": 101
}
```

- A non-integer `page` value falls back to page `1` through Flask's typed query-parameter parsing.
- `page=0` or a negative page produces HTTP `500` with the helper's non-negative-range error, rather than HTTP `400`.
- A page beyond the last page returns HTTP `200` with empty `posts_html` and the actual totals; the page number is not clamped.
- An existing, empty schema returns empty `posts_html`, `current_page: 1`, `total_pages: 0`, and `total_posts: 0` for the default request.
- Page size is fixed; there is no implemented `limit`, search, or filter parameter.

### Reaction users: `GET /api/reactions/<post_id>/<status>`

The `post_id` is the generated eight-character ID, available in a feed card's `data-post-id` attribute or through SQL. The random `/api/posts` response does not include it. Replace the illustrative ID below with one from your dataset:

```bash
curl http://127.0.0.1:5000/api/reactions/AB12CD34/Like
curl http://127.0.0.1:5000/api/reactions/AB12CD34/DisLiKe
```

`status` must be exactly **`Like`** or **`DisLiKe`**, including capitalization. The helper joins `post_like_map` to `user_details` and returns all matching names, without pagination, deduplication, or a guaranteed order.

```json
{
  "status": "SUCCESS",
  "users": ["Jordan Lee", "Riley Chen", "Casey Taylor"]
}
```

The current schema prevents duplicate user–post pairs, but different users may have the same name. The endpoint returns names, not user IDs. No matching records, including an unknown post ID with a valid status, return HTTP `200` with an empty `users` array. With an existing database, an unsupported status returns HTTP `500` with:

```json
{
  "status": "ERROR",
  "message": "Invalid Reaction Status. Allowed Values Are \"Like\" Or \"DisLiKe\""
}
```

This endpoint **only reads reactions**. Clicking a feed button fetches this list; it does not insert a like/dislike, change counts, or authenticate a user.

### Random samples and empty results

- Each `/api/users` or `/api/posts` request returns **at most 100 records** in random order. Repeated requests can return different records or a different order.
- These two sample endpoints have no pagination, filtering, search, configurable limit, or total-record count. Query parameters do not change their queries. Use `/api/posts_page` for the ordered, paginated feed.
- There is no individual-user or individual-post details endpoint; the per-post route only lists reaction users.
- The user and post samples are independent: the users returned by `/api/users` are not necessarily the authors or reacting users in `/api/posts`.
- Existing tables with no records return HTTP `200` with `{"status": "SUCCESS", "users": []}` or `{"status": "SUCCESS", "posts": []}`.
- Reaction lists are not capped at 100; `/api/posts` includes all joined reaction records for the sampled posts, and `/api/reactions` returns all names matching its post/status pair.

### Errors and missing databases

An existing database with a missing required table returns HTTP `500` with a JSON error. For example, requesting `/api/users` against an empty SQLite database produces:

```json
{
  "status": "ERROR",
  "message": "no such table: user_details"
}
```

Other handled database errors are returned in `message` as reported by SQLite. `/api/users` requires `user_details`; `/api/posts` needs all four tables for its queries. The feed uses all four tables to populate cards and totals, and the reaction-user query needs `post_like_map` and `user_details`. `/` does not check the database.

> [!WARNING]
> A missing database file currently follows a different error path. The user, post, and reaction helpers return `status: SUCCESS` with the plain-text message `Database File Does Not Exist`, but their HTTP handlers try to parse that message with `json.loads()`. This raises an unhandled `JSONDecodeError` and produces HTTP `500` with an HTML error/debug page rather than a JSON error. The paginated route instead attempts its total-count query: if the database directory exists, SQLite can create an empty database file, then return a JSON HTTP `500` error such as `no such table: post_details`. A missing directory produces a database-open error. Generate the dataset successfully before using these routes.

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

`app.py` is a separate entry point. It configures the `templates/` and `templates/static/` directories, renders the home page, and delegates API work to `users_api_endpoint()`, `posts_api_endpoint()`, `page_builder()`, and `reactions_api_endpoint()`. The sample/reaction helpers serialize arrays as JSON strings in their internal `message` field; the HTTP handlers decode those strings. `page_builder()` returns a Python list of post dictionaries, which the paginated handler renders into HTML before returning JSON.

```mermaid
flowchart LR
    A[Browser requests /] --> B[index.html and static assets]
    B --> C[JavaScript requests /api/posts_page]
    C --> D[page_builder reads SQLite]
    D --> E[Jinja renders post cards]
    E --> F[Browser inserts cards and page controls]
    F --> G[Reaction button requests /api/reactions]
    G --> H[Browser shows matching user names]
```

Starting the web application does not run the generator, intentionally create tables, or reset the database. Both entry points resolve `database/DummySocialMedia.db` relative to the current working directory; template and asset paths also depend on that directory. The missing-database pagination behavior described above is an exception to normal read-only operation.

## Python script reference

The project contains **11 Python scripts**: two entry points, five generation helpers, three API helpers, and one page-building helper.

| Script | Entry point or function | Responsibility |
| --- | --- | --- |
| `app.py` | `uv run app.py` | Construct the Flask app, register the home, static, and four API routes, and start the development server |
| `dummydatacreate.py` | `uv run dummydatacreate.py` | Load counts, create the database directory, delete any existing database, and call the generation helpers in order |
| `supportscripts/dummydatageneration/dbtablecreate.py` | `db_table_create(database_file_path)` | Create the four SQLite tables, including the unique user–post reaction constraint, if they do not already exist |
| `supportscripts/dummydatageneration/randomusergenerator.py` | `random_user_generator(database_file_path, user_count)` | Generate unique user IDs, Faker profiles, Argon2id demo password hashes, and timestamps |
| `supportscripts/dummydatageneration/randompostgenerator.py` | `random_post_generator(database_file_path, post_count)` | Generate unique post IDs, titles, bodies, and timestamps |
| `supportscripts/dummydatageneration/posttousermapping.py` | `post_to_user_mapping(database_file_path)` | Load all user and post IDs, choose one random author for each post, and insert authorship rows |
| `supportscripts/dummydatageneration/postlikemap.py` | `post_like_map(database_file_path)` | Load all user and post IDs and generate one randomly chosen reaction status for every unique user–post pair |
| `supportscripts/apibackend/usersapiendpoint.py` | `users_api_endpoint(database_file_path)` | Return a JSON-string sample of up to 100 random user profiles without IDs or password hashes |
| `supportscripts/apibackend/postsapiendpoint.py` | `posts_api_endpoint(database_file_path)` | Return a JSON-string sample of up to 100 random posts enriched with author names and reaction details |
| `supportscripts/apibackend/reactionsapiendpoint.py` | `reactions_api_endpoint(database_file_path, post_id, reaction_status)` | Validate the status and return a JSON-string list of matching users' names |
| `supportscripts/pagebuilder.py` | `page_builder(database_file_path, start_post, end_post)` | Return an ordered post list for an offset range, with post IDs, authors, and aggregated reaction counts |

All helpers accept the database path explicitly and return a dictionary with `status`, `file_name`, `step`, and `message`. They do not load `.env` themselves. The page builder uses a half-open offset range: for example, `start_post=0, end_post=50` selects the first 50 posts. Running a helper file directly does not generate data or start a server—it only defines its function. Call the two entry-point scripts for the normal workflow.

## Database model

| Table | Purpose | Main fields |
| --- | --- | --- |
| `user_details` | User profiles and demo password hashes | `user_id`, `user_name`, `user_age`, `user_email`, `user_password_hash`, `user_address`, `user_city`, `user_country`, `row_inserted_at` |
| `post_details` | Post content | `post_id`, `post_title`, `post_body`, `post_inserted_at` |
| `post_to_user_map` | Post authorship | `post_id`, `user_id`, `row_inserted_at` |
| `post_like_map` | One reaction per unique user–post pair | `post_id`, `user_id`, `like_status`; `UNIQUE (post_id, user_id)` |

Every table also has an auto-incrementing integer `id` primary key. All listed fields are `NOT NULL`; `user_age` is an `INTEGER`, and the remaining fields are `TEXT`. The three address fields default to `'Unknown'` in the schema, although the generator supplies Faker values for them.

The schema requires unique user and post IDs, checks that IDs are eight characters long, constrains user ages to 18–60, checks that email values contain `@`, and restricts reaction statuses to `Like` or `DisLiKe`. `post_like_map` also enforces `UNIQUE (post_id, user_id)`: the same user cannot have multiple reactions, even with different statuses, for the same post. `user_password_hash` is a required `TEXT NOT NULL` field; the schema does not validate the hash format or require unique email addresses.

### Relationships and generated values

- Users and posts receive **unique eight-character IDs** composed of uppercase letters and digits.
- IDs and mapping choices use Python's `secrets` module; Faker supplies profile and post text. Neither source has a project-level seed setting.
- User ages range from **18 to 60**.
- Post titles contain **10–20 words**; bodies contain **3–5 paragraphs**, each with **50–100 words**.
- During a fresh pipeline run, every post receives one author; a user may author multiple posts.
- Both mapping tables declare foreign keys to `user_details` and `post_details`.
- Reaction status values are exactly `Like` and `DisLiKe`.
- Every user–post combination receives exactly one reaction during a successful fresh run. Each post's like and dislike counts add up to the number of generated users; each user has one reaction for every generated post.
- User, post, and authorship timestamps use ISO 8601 formatting with the **Asia/Kolkata** timezone. Reaction records do not have timestamps.

### Reaction generation

`post_like_map(database_file_path)` reads all post and user IDs, sets its target to the product of their counts, and repeatedly selects a random post and user with `secrets.choice()`. An in-memory set tracks pairs already selected during that call. Repeated selections are skipped; each new pair is inserted with a randomly chosen `Like` or `DisLiKe` status until every combination is covered.

- The result is **complete user–post coverage**, not a sparse sample of interactions. Like/dislike totals are random, not guaranteed to be balanced.
- The in-memory set prevents repeated pairs within a call, and the SQLite unique constraint independently rejects duplicate pairs in the current schema.
- The helper does not load existing reaction pairs into that set and does not update or skip conflicting database rows. Calling it again on an already populated current-schema database fails with a unique-constraint error; use the normal fresh-dataset pipeline after backing up any data you want to retain.
- If either users or posts are absent, the target is zero and the helper succeeds without selecting any IDs.
- Memory use grows with the number of pairs. As the set fills, more random selections hit existing pairs, so generation can slow down noticeably near completion. Increasing both counts multiplies the work and database size.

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

These totals count reaction **records**. With the current unique-pair schema, each row represents a distinct reacting user for that post. On a successful fresh run, `like_count + dislike_count` equals `USER_COUNT` for every post. Older databases without the constraint can contain duplicate pairs; these queries do not deduplicate them.

## Browser feed

The **DummySocial** frontend is integrated with Flask, not a standalone placeholder:

| File | Role |
| --- | --- |
| `templates/index.html` | Page shell with the DummySocial header, empty feed/pagination containers, footer, and static asset links |
| `templates/posts_page.html` | Loop over a page of posts and include the post-card template |
| `templates/post_card.html` | Render author name, body, reaction counts, post-ID data attribute, and a hidden reaction-list container |
| `templates/static/style/style.css` | Feed/card styling, sticky header, page controls, errors, and reaction-list visibility |
| `templates/static/script/script.js` | Fetch pages, insert rendered HTML, create pagination controls, and fetch/toggle reaction lists |

The JavaScript initially loads page `1` and replaces the feed contents on each navigation request. Controls show the previous button, current page number, and next button; previous/next buttons are disabled at the corresponding boundaries. There is no infinite scrolling or full numbered-page selector.

Only one reaction list is shown at a time. Clicking the same active reaction button collapses it; choosing another button hides the previous list and fetches the new names. The list shows `Loading...`, comma-separated names, `No users found.`, or `Failed to load users.` as appropriate. A page-request error displays `Failed to load posts.`.

Post titles are generated and exposed by `/api/posts`, but are not currently shown in feed cards. Post bodies are rendered as a single `<p>` with normal HTML whitespace handling, so the generated blank-line paragraph separators are not preserved visually. The feed is a read-only viewer, not a posting, voting, login, or profile-management interface.

## Project structure

```text
Social-Media-Web-Apps/
├── app.py                               # Flask web application and API entry point
├── dummydatacreate.py                   # Pipeline entry point
├── supportscripts/
│   ├── apibackend/
│   │   ├── usersapiendpoint.py          # Random user profile sample
│   │   ├── postsapiendpoint.py          # Random posts, authors, and reactions
│   │   └── reactionsapiendpoint.py      # Per-post reaction-user lists
│   ├── dummydatageneration/
│   │   ├── dbtablecreate.py             # Database schema creation
│   │   ├── randomusergenerator.py       # Synthetic users and Argon2 password hashes
│   │   ├── randompostgenerator.py       # Synthetic post generation
│   │   ├── posttousermapping.py         # Random author assignment
│   │   └── postlikemap.py               # Complete unique user–post reactions
│   └── pagebuilder.py                   # Ordered posts and aggregated reaction counts
├── templates/
│   ├── index.html                       # DummySocial feed shell
│   ├── posts_page.html                  # Page fragment: loop over post cards
│   ├── post_card.html                   # Author, body, counts, and reaction controls
│   └── static/
│       ├── style/style.css              # Feed styles
│       └── script/script.js             # Pagination and reaction-list requests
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
- **No schema migrations:** `db_table_create()` uses `CREATE TABLE IF NOT EXISTS`, so it does not add `user_password_hash` to an older `user_details` table or the unique-pair constraint to an older `post_like_map` table. Back up any existing data before regenerating through `dummydatacreate.py`; calling table creation alone does not upgrade an existing database.
- **Random, non-reproducible data:** Generation has no configurable seed. Profiles and post content are synthetic, not real social-media data.
- **One reaction per user–post pair:** The current schema rejects duplicate pairs, and a fresh successful pipeline fills every possible pair with one randomly chosen status. This is complete synthetic coverage, not a realistic sparse engagement model. Older databases without the constraint may still contain duplicates; API helpers do not deduplicate those legacy records.
- **Reaction generation is not append-safe:** The helper tracks pairs from its current call only. Running it independently against existing reactions can fail with `UNIQUE constraint failed: post_like_map.post_id, post_like_map.user_id`; it does not perform an upsert or replace statuses.
- **Foreign keys are declared but not enabled:** The scripts do not turn on SQLite's connection-level foreign-key enforcement.
- **Authorship uniqueness is not enforced by the schema:** The pipeline creates one mapping per post on a fresh run, but rerunning the mapping function independently can add duplicates.
- **Run from the repository root:** The database location is resolved from the current working directory.
- **Large counts take time and memory:** Records are inserted one at a time. Mapping helpers load all user and post IDs into memory; reaction generation also stores up to users × posts pairs in a set and retries repeated random selections. The reaction unique constraint creates a composite index, but there are no separately declared query-tuning indexes. Start small before generating millions of pairs.
- **Password hashing adds cost:** Each user requires a separate Argon2 hash with a 64 MiB memory cost. Increasing `USER_COUNT` adds hashing work; the user-generation loop processes users sequentially.
- **Generation is not atomic:** Tables and generation stages commit separately. A failed run can leave a partially populated database. Some entry-point exceptions are printed without immediately terminating, so inspect the console for `ERROR` messages as well as the exit code.
- **Different retrieval modes:** `/api/users` and `/api/posts` return random samples capped at 100 records. `/api/posts_page` traverses posts in insertion order, 50 per page, and embeds post IDs in HTML. There is no paginated user listing, filtering/search, or write API.
- **Read-only reaction controls:** The buttons display existing names, not votes. Reaction status matching is case-sensitive; invalid statuses and non-positive page numbers currently return HTTP `500` rather than client-error statuses.
- **Counts and names use different queries:** Feed counts aggregate all matching `post_like_map` records, while `/api/posts` counts and `/api/reactions` names require a joined user. Orphaned reactions can therefore cause counts and name-list lengths to differ in a manually modified database; a fresh successful pipeline uses existing IDs.
- **Potentially large post responses:** Sampling limits the number of posts, not the size of their bodies or reaction lists. Every sampled post has one reaction per generated user in a fresh dataset, so increasing `USER_COUNT` can produce large responses and expensive queries.
- **Missing-database error handling:** The sample/reaction routes decode a plain-text missing-file message as JSON, causing an unhandled HTTP `500` error. The pagination count query can create an empty SQLite file and then fail if the directory exists. Generate the database before loading the feed.
- **JavaScript-dependent feed:** `/` renders only the shell; posts and pagination require successful JavaScript/API requests. Generated titles are omitted from the cards, and body paragraph breaks are collapsed by normal HTML rendering.
- **Development-only application:** Debug mode and the reloader are enabled, database errors are returned directly, and there is no authentication or authorization. Generated emails and addresses are available through `/api/users`; the feed and post/reaction endpoints expose author and reacting-user names. Keep the application restricted to synthetic data and trusted development environments.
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
| Reaction generation reports `UNIQUE constraint failed: post_like_map.post_id, post_like_map.user_id` | The helper is being run against existing reaction pairs, possibly after a failed database reset. It does not skip existing database rows. Back up the data and use the fresh-dataset pipeline; check that database deletion succeeded. |
| An older database still allows repeated user–post reactions | `CREATE TABLE IF NOT EXISTS` does not add the new unique constraint to existing tables. Back up the data before regenerating the database through `dummydatacreate.py`. |
| `/api/users`, `/api/posts`, or `/api/reactions/...` returns an HTML HTTP `500` page or `JSONDecodeError` | Check that `database/DummySocialMedia.db` exists and both scripts were launched from the same repository root. A missing database currently triggers a decoding error in these handlers; generate the dataset first. |
| `/api/users` or `/api/posts` returns JSON with `no such table: ...` | The database exists but lacks a required table. Review generation errors; back up any existing data before rerunning the generator. |
| `/api/users` or `/api/posts` returns an empty array | The required tables exist but contain no users or posts, respectively. Check configured counts and generation errors. |
| `/api/reactions/...` returns an empty `users` array | No joined reaction records match that post ID and status. The post may have no matching reactions, the ID may be unknown, or reaction rows may reference missing users; populated user/post tables alone do not guarantee a match. |
| `/api/users` or `/api/posts` results change between requests or stop at 100 records | This is expected: both sample helpers use `ORDER BY RANDOM() LIMIT 100`. Use `/api/posts_page` for ordered post pagination or SQL to inspect the complete dataset. |
| Reaction lists repeat a name or counts exceed the number of users | Different users can share a name. The current schema prevents duplicate pairs, so a fresh dataset's per-post like/dislike sum equals its user count. Excess totals suggest a legacy schema or manually modified data; orphaned reactions can also make feed counts differ from returned name-list lengths. |
| Authorship generation fails while choosing a random ID | Posts exist but no users are available. Use a positive `USER_COUNT` when `POST_COUNT` is positive. With no posts, mapping and reaction generation succeed with zero rows. |
| Counts do not match `.env` | Check for process-level environment variables overriding `.env`, and inspect the generation output for errors. |
| Changing `POST_LIKE_COUNT` has no effect | This setting is no longer read. Reactions are calculated automatically from the actual user and post counts; change `USER_COUNT` or `POST_COUNT` instead. |
| Reaction generation slows down near completion | The helper randomly selects pairs and skips those already seen, so retries increase as coverage approaches users × posts. Reduce user/post counts for a smaller dataset. |
| Generation reports an invalid integer or a negative count | Set all counts to valid non-negative integers; use positive user and post counts when generating authorships and reactions. The scripts do not reject negative values or reliably stop after configuration errors. |
| The home page shows `Failed to load posts.` | Check `/api/posts_page?page=1` and the browser console/network panel. Ensure the dataset was generated successfully and the app was launched from the repository root. |
| Opening `templates/index.html` directly shows no posts or styles | Start `uv run app.py` and visit `http://127.0.0.1:5000/`; assets and API calls use server-relative URLs. |
| `/api/posts_page` reports a non-negative-range error | Use a positive, 1-based integer page number. Zero and negative pages currently return HTTP `500`; non-integer values fall back to page `1`. |
| A later page is empty | The requested page may exceed `total_pages`. The API returns an empty HTML fragment instead of clamping the page number. |
| `/api/reactions/...` reports an invalid status | Use exactly `Like` or `DisLiKe`; capitalization matters. |
| Clicking a reaction button does not change its count | Expected: the button only shows/hides the names from existing reaction records; voting is not implemented. |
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
