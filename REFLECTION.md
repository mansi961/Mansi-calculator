# Module 13 Reflection: JWT Authentication with Playwright E2E Testing

## What I built

For this module I added JWT-based authentication to my Module 8 FastAPI
calculator project. This meant adding a SQLite database with SQLAlchemy to
store users, a password hashing and JWT layer with `passlib` and `PyJWT`,
`/register` and `/login` API routes with Pydantic validation, front-end pages
with client-side validation, a full suite of Playwright end-to-end tests
covering both success and failure cases, and an extended CI/CD pipeline that
builds and pushes a Docker image to Docker Hub once all tests pass.

## Challenges I ran into

The first real obstacle was environment-related rather than code-related: my
local Python was version 3.14, which is too new for several of the pinned
dependencies (`pydantic-core` and `greenlet` in particular) to compile from
source. Recreating my virtual environment with Python 3.12 — matching the
version my GitHub Actions workflow already used — fixed it immediately. This
was a good reminder that pinning dependency versions is only half the story;
the interpreter version they're built against matters just as much, and
matching my local environment to CI would have saved me the detour.

The second issue was subtler: registering a user threw a `password cannot be
longer than 72 bytes` error even with a normal 8-character password. It
turned out to be a compatibility bug between `passlib` 1.7.4 and `bcrypt` 5.x
— a newer `bcrypt` removed an internal attribute that `passlib` checks for,
which broke its version-detection logic and triggered a false error message.
Pinning `bcrypt==4.0.1` resolved it. This taught me that dependency
version bugs can produce error messages that look like they're about my
input data, when the real cause is a library incompatibility one level down.

The last set of issues was around the CI/CD pipeline itself. My first attempt
at the Docker push step failed with "Username and password required" — the
GitHub Actions secrets I'd created were attached to the wrong repository
entirely. Once I moved them to the correct repo, the build succeeded but the
push still failed, this time with "insufficient scopes" — my Docker Hub
access token had been generated with "Public Repo Read-only" permissions
instead of "Read & Write". Both were reminders that CI/CD debugging often
isn't about the application code at all — it's about permissions,
scoping, and making sure credentials are configured in exactly the place the
automation expects them to be.

## What I learned

Beyond the specific fixes, this assignment reinforced how many moving pieces
a "simple" login feature actually has: hashing, token signing and expiry,
client-side and server-side validation working together rather than
duplicating each other, and end-to-end tests that exercise the real
browser rather than just the API. Writing the Playwright tests also pushed
me to add `data-testid` attributes to my forms up front, which made the
tests far more reliable than relying on CSS selectors that could break if I
restyled the page later — a pattern I plan to carry into future projects.

Getting the CI/CD pipeline fully green — tests passing and the Docker image
successfully published — was satisfying because it validated that the whole
chain, from a git push to a deployed image, worked end to end without any
manual intervention.
