# Social Media Web Apps

**Generate a connected social-media dataset with Python and SQLite.**

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white)
![uv](https://img.shields.io/badge/Package_Manager-uv-DE5FE9?logo=uv&logoColor=white)

A lightweight, configurable pipeline that creates synthetic users, posts, authorship relationships, and reactions in a local database. It provides sample data for application prototyping, SQL practice, and engagement analysis without requiring real user information.

> **Current scope:** The runnable implementation is the database-generation pipeline. `app.py` and the modules in `supportscripts/apibackend/` are comment-only placeholders; a web interface, API, and authentication system are not implemented yet.

## Contents

- [Features](#features)
- [Quick start](#quick-start)
- [Configuration](#configuration)
- [How it works](#how-it-works)
- [Database model](#database-model)
- [Explore the data](#explore-the-data)
- [Project structure](#project-structure)
- [Behavior and limitations](#behavior-and-limitations)
- [License](#license)

## Features

- **Synthetic user profiles** — Generate names, ages, email addresses, and address details with Faker.
- **Generated post content** — Create titles and multi-paragraph bodies with unique post IDs.
- **Random authorship** — Assign each generated post to a randomly selected user.
- **Simulated reactions** — Populate user–post interactions with `Like` or `DisLiKe` statuses.
- **Configurable volume** — Control user, post, and reaction counts through environment variables.
- **Local storage** — Store all records in a single SQLite database; no database server is required.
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

The project depends on `faker`, `flask`, and `python-dotenv`. The data-generation pipeline uses Faker and python-dotenv; Flask is declared as a dependency but is not yet used by the placeholder application. SQLite support is included in Python's standard library.

### 3. Configure generation

```bash
cp .env.example .env
```

The supplied example requests **1,000,000 reaction records**. For a smaller first run, edit `.env` to use:

```dotenv
USER_COUNT=10
POST_COUNT=100
POST_LIKE_COUNT=1000
```

### 4. Run the pipeline

> [!WARNING]
> Each run deletes the existing `database/DummySocialMedia.db` before generating a new dataset. Back up any data you want to keep before running the script.

Run from the repository root:

```bash
uv run dummydatacreate.py
```

The pipeline prints progress messages and writes the generated data to:

```text
database/DummySocialMedia.db
```

To override the pinned Python version, use the same supported interpreter for both commands. For example:

```bash
uv sync --python 3.11
uv run --python 3.11 dummydatacreate.py
```

## Configuration

`dummydatacreate.py` loads `.env` with `python-dotenv`. Environment variables already set in the process take precedence over values in `.env`.

| Variable | Controls | `.env.example` value | Fallback when unset |
| --- | --- | ---: | ---: |
| `USER_COUNT` | Number of user profiles | `10` | `10` |
| `POST_COUNT` | Number of posts | `1000` | `100` |
| `POST_LIKE_COUNT` | Number of reaction records, across both statuses | `1000000` | `100000` |

Use integer values. For a complete dataset with posts and reactions, keep `USER_COUNT` and `POST_COUNT` greater than zero and `POST_LIKE_COUNT` non-negative. Counts are not explicitly validated by the scripts.

The generated database and local `.env` file are excluded from Git through `.gitignore`.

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

## Database model

| Table | Purpose | Main fields |
| --- | --- | --- |
| `user_details` | User profiles | `user_id`, `user_name`, `user_age`, `user_email`, address fields, `row_inserted_at` |
| `post_details` | Post content | `post_id`, `post_title`, `post_body`, `post_inserted_at` |
| `post_to_user_map` | Post authorship | `post_id`, `user_id`, `row_inserted_at` |
| `post_like_map` | User reactions to posts | `post_id`, `user_id`, `like_status` |

Every table also has an auto-incrementing integer `id` primary key.

### Relationships and generated values

- Users and posts receive **unique eight-character IDs** composed of uppercase letters and digits.
- User ages range from **18 to 60**.
- Post titles contain **10–20 words**; bodies contain **3–5 paragraphs**, each with **50–100 words**.
- During a fresh pipeline run, every post receives one author; a user may author multiple posts.
- Both mapping tables declare foreign keys to `user_details` and `post_details`.
- Reaction status values are exactly `Like` and `DisLiKe`.
- User, post, and authorship timestamps use ISO 8601 formatting with the **Asia/Kolkata** timezone. Reaction records do not have timestamps.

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

## Project structure

```text
Social-Media-Web-Apps/
├── app.py                               # Application entry point placeholder
├── dummydatacreate.py                   # Pipeline entry point
├── supportscripts/
│   ├── apibackend/
│   │   ├── dbstatus.py                  # Database status placeholder
│   │   └── homeroute.py                 # Home route placeholder
│   └── dummydatageneration/
│       ├── dbtablecreate.py             # Database schema creation
│       ├── randomusergenerator.py       # Synthetic user generation
│       ├── randompostgenerator.py       # Synthetic post generation
│       ├── posttousermapping.py         # Random author assignment
│       └── postlikemap.py               # Random reaction generation
├── database/
│   └── DummySocialMedia.db              # Generated at runtime; Git-ignored
├── .env.example                         # Sample generation settings
├── .python-version                      # Pinned Python interpreter
├── pyproject.toml                       # Project metadata and dependencies
├── uv.lock                              # Dependency lockfile
├── LICENSE                              # MIT license
└── README.md
```

## Behavior and limitations

- **Fresh datasets only:** The entry point replaces the database rather than updating or preserving existing records.
- **Random, non-reproducible data:** Generation has no configurable seed. Profiles and post content are synthetic, not real social-media data.
- **Repeated reactions are allowed:** The same user can have multiple records, including different statuses, for the same post. The table does not represent one current reaction per user and post.
- **Foreign keys are declared but not enabled:** The scripts do not turn on SQLite's connection-level foreign-key enforcement.
- **Authorship uniqueness is not enforced by the schema:** The pipeline creates one mapping per post on a fresh run, but rerunning the mapping function independently can add duplicates.
- **Run from the repository root:** The database location is resolved from the current working directory.
- **No runnable web application yet:** `app.py`, `supportscripts/apibackend/dbstatus.py`, and `supportscripts/apibackend/homeroute.py` contain only comments. There are no implemented HTTP routes, frontend components, authentication flows, or user-facing CRUD operations.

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
