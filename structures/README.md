# Python structures

From the `structures` directory, run `./build.sh`. It runs the Python/browser
tests and visual screenshot comparisons first, then starts the site at
http://127.0.0.1:8173 only if every test passes. Stop with `docker compose down`.

To run tests without starting the site, use
`docker compose --profile test run --build --rm tests` and
`docker compose --profile test run --build --rm visual-tests`.
The default test platform is Linux ARM64; set
`DOCKER_DEFAULT_PLATFORM=linux/amd64` when using an Intel/AMD machine.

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

## Regression tests

Install the browser test dependency with `python3 -m pip install -r
tests/requirements.txt`, then run `python3 -m playwright install chromium` and
`python3 -m unittest discover -s tests -v` from this directory. The suite
rebuilds the production assets, compiles all project Python files, runs every
demo independently, checks generated examples, and exercises every topic and
key navigation interaction in Chromium. It requires Python 3.14, Node.js, and
Playwright. GitHub Actions installs these dependencies and runs the suite on
every pull request to `main` and every push to `main`.

The workflow compares 104 screenshots against committed visual baselines in
`tests/visual_baselines/`: initial, execution, and result screens for each of
the 29 topics, plus the key slice, dictionary, list-copy, mobile, and append
complexity screens, and list pop success/error states. It runs in a pinned
Linux Playwright image so local macOS font rendering does not produce noisy
baseline diffs. To review a change locally, run:

```sh
docker run --rm --platform linux/arm64 \
  -v "$(git rev-parse --show-toplevel):/workspace" \
  -w /workspace/structures \
  -e RUN_VISUAL_TESTS=1 \
  mcr.microsoft.com/playwright/python:v1.66.1-noble \
  bash -lc "python -m pip install -r tests/requirements.txt && python -m unittest tests.test_visual_regression -v"
```

For intentional visual changes, regenerate baselines in that same image:

```sh
docker run --rm --platform linux/arm64 -e RUN_VISUAL_TESTS=1 \
  -e UPDATE_VISUAL_BASELINES=1 \
  -v "$(git rev-parse --show-toplevel):/workspace" \
  -w /workspace/structures \
  mcr.microsoft.com/playwright/python:v1.66.1-noble \
  bash -lc "python -m pip install -r tests/requirements.txt && python -m unittest tests.test_visual_regression -v"
```

Review the changed PNGs in `tests/visual_baselines/` before committing them.
CI uploads actual screenshots as an artifact when the visual comparison fails.

## Require tests before merging

After this workflow has run once, a repository administrator must protect the
`main` branch in GitHub Settings → Branches (or add a ruleset targeting
`main`). Require a pull request before merging and require both status checks:
**Production regression tests** and **Visual regression tests**. Without this
repository setting, GitHub does not block merges when a workflow fails.
