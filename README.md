# FastAPI Calculator with JWT Authentication

A FastAPI calculator application extended with JWT-based user registration and
login, client-side and server-side validation, SQLite persistence, Playwright
end-to-end tests, and an automated CI/CD pipeline that builds and pushes a
Docker image on every passing test run.

**Docker Hub image:** https://hub.docker.com/r/is218/mansi-calculator

## Features

- Calculator API (`/add`, `/subtract`, `/multiply`, `/divide`) with a browser UI
- User registration (`/register`) and login (`/login`) issuing JWTs
- Passwords hashed with bcrypt; JWTs signed with a secret key (HS256)
- Client-side validation (email format, password length, confirm-password match)
- Server-side validation via Pydantic (duplicate email checks, password length)
- Playwright E2E tests covering positive and negative auth flows
- GitHub Actions CI: runs all tests, then builds/pushes a Docker image on success

## Project structure

## Running locally

1. **Clone the repo and set up a Python 3.12 virtual environment.**
   (Python 3.13/3.14 will fail to build some dependencies — use 3.12.)

```bash
   git clone https://github.com/mansi961/Mansi-calculator.git
   cd Mansi-calculator
   python3.12 -m venv venv
   source venv/bin/activate
   pip install --upgrade pip
   pip install -r requirements.txt
```

2. **Set up environment variables.** Create a `.env` file in the project root:
3. **Run the app:**

```bash
   uvicorn main:app --reload
```

   Visit:
   - http://127.0.0.1:8000 — calculator
   - http://127.0.0.1:8000/register — create an account
   - http://127.0.0.1:8000/login — log in

## Running the tests

Unit and integration tests (no server required):

```bash
pytest tests/test_operations.py tests/test_main.py -v
```

End-to-end tests (**server must be running** in a separate terminal first —
`uvicorn main:app --reload`):

```bash
pytest tests/test_e2e.py tests/test_auth_e2e.py -v
```

## CI/CD pipeline

On every push to `main`, GitHub Actions:
1. Installs dependencies and Playwright browsers
2. Runs unit and integration tests
3. Starts the FastAPI server and runs all E2E tests (calculator + auth)
4. If everything passes, logs in to Docker Hub, builds the image from the
   `Dockerfile`, and pushes it as `is218/mansi-calculator:latest`

Required GitHub Actions secrets (repo Settings → Secrets and variables → Actions):
- `DOCKERHUB_USERNAME`
- `DOCKERHUB_TOKEN` (a Docker Hub access token with **Read & Write** permission)
- `JWT_SECRET_KEY`

## Running the Docker image

```bash
docker pull is218/mansi-calculator:latest
docker run -p 8000:8000 -e JWT_SECRET_KEY=your-secret is218/mansi-calculator:latest
```
