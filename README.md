# Software Testing Portfolio

**Subject:** Software Testing  
**Project:** T20 Cricket Match Management System

## Student details

| Name | Roll number |
| --- | --- |
| Nithin S N | 1MS23IS084 |
| Nischal Jayaprakash Genikehal | 1MS23IS081 |
| Nishantha H O | 1MS23IS083 |
| Nihal N Shetty | 1MS23IS076 |

## Project description

The T20 Cricket Match Management System tracks tournaments, teams, players, match progression, scoring, and standings. The testing scope includes authentication and access control, team and player validation, match state transitions, scoring and bowling rules, and points and net run rate calculations.

## Run the project

These commands use Windows PowerShell and Python 3.12. Run them from the repository root.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\cricket-match-system\requirements.txt
Set-Location .\cricket-match-system
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

For a fresh local SQLite setup, set `DATABASE_URL=sqlite:///./cricket_dev.db` in `cricket-match-system/.env`. Set `SECRET_KEY`, `ADMIN_USERNAME`, `ADMIN_EMAIL`, and `ADMIN_PASSWORD` for your local instance before creating the Admin account.

From `cricket-match-system`, seed the Admin account and start the server.

```powershell
..\.venv\Scripts\python.exe -m app.seed_admin
..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Open the [Pitchside dashboard](http://127.0.0.1:8000/dashboard) or the [interactive API documentation](http://127.0.0.1:8000/docs).

| Role | What to do |
| --- | --- |
| Admin | Sign in with the seeded account. Create a tournament, add two teams with at least 11 players each, then schedule a match. |
| Scorer | Create a Scorer account or sign in. Open a fixture, save both playing XIs, record the toss, then start and score each innings. Admins can also perform these steps. |
| Viewer | Open fixtures, scorecards, results, and standings. |

## Testing objectives

- Verify that the system accepts valid inputs and rejects invalid inputs and actions.
- Apply equivalence partitioning, boundary value analysis, decision tables, and state transition testing to T20 workflows.
- Record expected and actual results, document defects and fixes, and keep repeatable tests in pytest and Postman.

## Run the test cases

### Pytest

From the repository root, open a separate PowerShell window for the tests. Pytest runs without an app server and uses an isolated SQLite database.

```powershell
Set-Location .\cricket-match-system
$env:DATABASE_URL = 'sqlite:///:memory:'
$env:TEST_DATABASE_URL = 'sqlite:///:memory:'
..\.venv\Scripts\python.exe -m pytest tests -v
```

To run individual black-box suites, use one of these commands from the same directory.

```powershell
..\.venv\Scripts\python.exe -m pytest tests\test_suite_ep.py -v
..\.venv\Scripts\python.exe -m pytest tests\test_suite_bva.py -v
..\.venv\Scripts\python.exe -m pytest tests\test_suite_decision_tables.py -v
..\.venv\Scripts\python.exe -m pytest tests\test_suite_state_machine.py -v
```

### Coverage

In the same test window, run pytest with `pytest-cov` to get file-by-file statement coverage and a browser report.

```powershell
..\.venv\Scripts\python.exe -m pytest tests -q --cov=app --cov-report=term-missing --cov-report=html:htmlcov
```

Read the `TOTAL` row in the terminal for overall coverage. Open `cricket-match-system/htmlcov/index.html` to see the lines the suite reached in each file.

### Postman collection with Newman

Install Newman with `npm.cmd install --global newman` if it is unavailable. Newman requires Node.js and a running API.

From the repository root, open a new PowerShell window and start a server backed by a separate SQLite file. The collection creates a tournament, team, and player in this database.

```powershell
Set-Location .\cricket-match-system
$env:DATABASE_URL = 'sqlite:///./newman-test.db'
..\.venv\Scripts\python.exe -m app.seed_admin
..\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8013
```

Keep the server running. From the repository root in another PowerShell window, run the collection.

```powershell
Set-Location .\software-testing-portfolio\04_Automated_Test_Scripts\postman
newman.cmd run .\Cricket_T20_API.postman_collection.json -e .\Local_Test.postman_environment.json --env-var 'base_url=http://127.0.0.1:8013'
```

If you customized the Admin account, use a local copy of the environment file with `admin_user` and `admin_pass` set to the test server’s credentials. A successful run shows **8 requests, 9 assertions, and 0 failures**. Press **Ctrl+C** in the test server window when you are done.

## Screenshots

### Pitchside overview

The dashboard shows tournament and team counts, the scheduled Royal vs Chennai fixture, and the standings before play starts.

![Pitchside overview showing the scheduled RCB versus CSK fixture and the standings table](software-testing-portfolio/07_Screenshots/pitchside-overview.png)

### Add a team

The Admin selects a tournament and enters the team name, a three-letter uppercase code, and its home ground.

![Admin Add team dialog with tournament, team name, three-letter code, and home ground fields](software-testing-portfolio/07_Screenshots/pitchside-add-team.png)

### Schedule a match

The Admin selects two teams from the same tournament, sets the venue, and enters the start date and time.

![Schedule match dialog showing Royal and Chennai selected as the participating teams](software-testing-portfolio/07_Screenshots/pitchside-schedule-match.png)

### Create an account

The public form accepts Viewer and Scorer registrations. Admin accounts are created with the seed command above.

![Public Create account dialog with username, email, password, and a role selector showing Viewer](software-testing-portfolio/07_Screenshots/pitchside-create-account.png)

### Archived pytest coverage

This screenshot records an earlier run at **84% statement coverage**, with 1,180 statements measured and 194 missed. A later run on the updated backend measured **83%**, with all 39 tests passing.

![Archived pytest terminal coverage table showing 84 percent total statement coverage](software-testing-portfolio/07_Screenshots/pytest-coverage-archived.png)

## Portfolio deliverables

| Deliverable | Location |
| --- | --- |
| Test plan and scope | [Test plan](software-testing-portfolio/01_Test_Plan/IEEE_829_Test_Plan.md) |
| Requirements traceability | [Traceability matrix](software-testing-portfolio/02_Requirements_Traceability_Matrix/RTM_T20.md) |
| Test case design | [Black-box test specifications](software-testing-portfolio/03_Black_Box_Test_Specifications) |
| Automation | [Pytest suite](cricket-match-system/tests) and [Postman collection](software-testing-portfolio/04_Automated_Test_Scripts/postman) |
| Execution results | [Pytest output](software-testing-portfolio/05_Test_Execution_Reports/pytest_run_output.txt) and [Newman output](software-testing-portfolio/05_Test_Execution_Reports/newman_run_output.txt) |
| Defect reports | [Defect log](software-testing-portfolio/06_Defect_Reports/Defect_Log.md) |
| Execution evidence | [Evidence folder](software-testing-portfolio/07_Screenshots) |
| Final results | [Final testing summary](software-testing-portfolio/08_Final_Testing_Summary/Final_Testing_Summary_Report.md) and [conclusion](Conclusion.md) |
