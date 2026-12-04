# Book Catalog API

A FastAPI service for adding authors, recording books with ratings, and listing the catalog. Each book references an existing author. This project was developed for Computer Workshop II at Ferdowsi University of Mashhad. [Course project brief](https://fum-cs.github.io/cw2/pages/final-project/)

## Run locally

Install Docker with the Compose plugin. From this project directory, start the API, PostgreSQL, and pgAdmin:

```bash
docker compose up --build -d
docker compose logs -f app
```

The app container runs Alembic migrations before starting Uvicorn. Once it starts, open one of these pages:

| Service | Address |
| --- | --- |
| API welcome response | [localhost:8000](http://localhost:8000/) |
| Interactive Swagger UI | [localhost:8000/docs](http://localhost:8000/docs) |
| OpenAPI schema | [localhost:8000/openapi.json](http://localhost:8000/openapi.json) |
| pgAdmin | [localhost:5050](http://localhost:5050/) |

Compose, the API, and Alembic read the project’s `.env` file. `DB_USER`, `DB_PASSWORD`, and `DB_NAME` configure PostgreSQL. `DATABASE_URL` must use matching credentials and the Compose hostname `db`. `PGADMIN_EMAIL` and `PGADMIN_PASSWORD` configure pgAdmin. Treat the bundled values as local development defaults.

If the API is still unavailable, check `docker compose ps` and `docker compose logs db app`. Stop the stack with `docker compose down`.

## API endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/` | Return the welcome response |
| `POST` | `/add-author/` | Create an author with a name and age |
| `POST` | `/add-book/` | Add a book with a title, integer rating, and existing author ID |
| `GET` | `/books/` | List books in the catalog |

Create an author first:

```bash
curl -fsS http://localhost:8000/add-author/ \
  -H 'Content-Type: application/json' \
  -d '{"name":"Sam Taylor","age":34}'
```

The author response contains the name and age. Look up the generated ID in PostgreSQL:

```bash
docker compose exec db sh -c \
  'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT id, name FROM author ORDER BY id DESC;"'
```

Replace `1` with that ID when you add a book:

```bash
curl -fsS http://localhost:8000/add-book/ \
  -H 'Content-Type: application/json' \
  -d '{"title":"A Sample Book","rating":5,"author_id":1}'

curl -fsS http://localhost:8000/books/
```

## Tests

With the Compose stack running and using its bundled database settings, run the pytest suite inside the app container:

```bash
docker compose exec app python -m pytest -q src/tests
```

The suite checks the welcome endpoint, author creation, and rejection of an invalid book request. It uses the Compose PostgreSQL database and writes test records, so run it against a disposable development database.

## Project layout

- [`src/api/`](src/api/) contains the FastAPI routes.
- [`src/db/`](src/db/) contains the SQLAlchemy models and Pydantic schemas.
- [`alembic/`](alembic/) contains the database migrations.
- [`src/tests/`](src/tests/) contains the API tests.
- [`src/docs/`](src/docs/) contains the Sphinx documentation.

[MIT License](LICENSE)
