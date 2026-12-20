# Python structures

From the `structures` directory, run `docker compose up --build -d` and open
http://127.0.0.1:8173. Repeat after editing the examples or page.
Stop with `docker compose down`.

The local teaching server serves static files. During the image build,
build_lessons.py runs all demo_ functions in source order and records
their title and p calls. It also copies the hand-authored append complexity
page into the generated site. Examples can start with fresh values.

Run the original CLI selection with
`docker compose run --rm structures python structures.py`.

## Vercel

The teaching-structures project tracks lvc0107/teaching with structures as
its root directory. Push to a feature branch for a preview. Merge into main
to update production. The Git integration handles both deployments.

Vercel installs uv and runs build_lessons.py with Python 3.14. Docker runs
the same script using its own Python image. Both serve public/index.html
and public/lessons.json. Generated files stay out of Git.

To check a build locally with Python 3.14, run `python3 build_lessons.py`
from this directory. Check the topic and example counts in the build log.
After deployment, verify that /lessons.json returns JSON and the page
shows the first list lesson.
