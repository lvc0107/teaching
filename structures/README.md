# Python structures

From the `structures` directory, run `docker compose up --build -d` and open
http://127.0.0.1:8173. Repeat after editing the examples or page.
Stop with `docker compose down`.

The local teaching server serves static files. During the image build,
build_lessons.py runs all demo_ functions in source order and records
their title and p calls. Examples can start with fresh values.

Run the original CLI selection with
`docker compose run --rm structures python structures.py`.
