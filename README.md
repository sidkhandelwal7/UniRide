# UniRide

[![CI](https://github.com/sidkhandelwal7/UniRide/actions/workflows/ci.yml/badge.svg)](https://github.com/sidkhandelwal7/UniRide/actions/workflows/ci.yml)

- **Team name:** UniRide
- **Course:** CS 1530 Software Engineering, University of Pittsburgh, Fall 2026
- **Customer:** Jay Patel, a Pitt senior who flies in and out of Pittsburgh International Airport a few times every semester

## Project overview

UniRide helps Pitt students find other students going to the same place, like Pittsburgh International Airport, the Greyhound station, or a concert, so they can share one Uber or Lyft and split the fare instead of each paying for their own ride. Only students who verify an @pitt.edu email can post, search for, or join rides.

The idea came from our customer, Jay. He paid about $70 for an Uber from the airport back to campus by himself, and he said he would have split it with another student if he could have found one. He also told us he would only feel okay riding with strangers if he knew they were actually Pitt students, which is why verifying your Pitt email is required.

How it works: one student posts a trip before they book it. Other students search for it and see what their share of the fare would be. The organizer books the Uber or Lyft in the Uber or Lyft app like normal, and everyone pays them back outside UniRide.

**What works right now:** creating an account, verifying your Pitt email, signing in and out, posting a ride, finding a ride, and seeing a ride's details with an estimated fare and your share. Asking to join a ride and accepting riders are next. See [What's not built yet](#whats-not-built-yet).

## Team members and contributions

| Member | Scrum role | GitHub | What they worked on |
| ------ | ---------- | ------ | ------------------- |
| Siddhant Khandelwal | Product Owner | sidkhandelwal7 | Interviewed Jay with Hayden and kept our backlog in priority order. Set up the Django project (#24) and our CI (#40), built posting a ride (US4, #42), and prepared the Sprint 6 cleanup, bug fixes, demo data, and README. Checked acceptance criteria and approved PRs. |
| Terrick Wright | Scrum Master | TLW94-git | Ran our check-ins and kept each sprint on track. Built the ride details page with the fare estimate (US8, #43), reviewed PRs, and is assigned the final repository check for Sprint 6. |
| Jianghui Chen | Developer | EkkoZero | Wrote our first draft of the functional requirements and built Pitt email verification (US2, #41). Caught a search bug while reviewing #44, reviewed PRs, and is assigned the fresh-clone test on a Mac. |
| Hayden Gilmer | Developer | hmg66 | Took notes in our interview with Jay and built Find a ride (US7, #44), including the fix from its code review. Reviewed PRs and is assigned the fresh-clone test on Windows. |

## Tech stack

| Layer | Technology | Why we chose it |
| ----- | ---------- | --------------- |
| Language(s) | Python 3.12 or newer, HTML, CSS | Django is a Python framework, so the server code and the tests are in one language. The pages are made on the server, so we don't need JavaScript. |
| Frontend | Django templates and one CSS file | This is our Web UI subsystem from Sprint 3. Most pages are forms and lists, so a separate front-end app would just add a second thing to build and run. One shared base template keeps the pages consistent (DG4). |
| Backend | Django 6.1.3 | It comes with accounts, sessions, forms, and an admin site. Each of our five application subsystems is one Django app. It also has an Argon2id password hasher, which we need for DG1 and NFR6. |
| Database | SQLite 3 through the Django ORM | This is our Data Storage subsystem. SQLite comes with Python, so nobody has to install a database server to run the app. If we hosted UniRide for real, we would switch to PostgreSQL, because lots of students would be writing at the same time. |
| APIs / external services | Any SMTP email server (optional) | Emails are printed in the terminal unless SMTP settings are in `.env`. We didn't pick a map service because the map (US9) is outside our MVP. |
| Deployment / hosting | None. Django's development server on each laptop | We spent our time on the main ride features instead of hosting, so UniRide only runs locally for now. |

Other tools: `venv` and `pip` for packages, `python-dotenv` for the `.env` file, Django's test runner for tests, and GitHub Actions for CI.

## Architecture

### Subsystem decomposition (Sprint 3)

![UniRide subsystem decomposition](docs/sprint3/uniride-subsystems-sprint3.png)

### Deployment diagram (Sprint 4)

This is still how UniRide runs: the whole app and its database on one laptop. Our deployment didn't change in Sprints 5 or 6.

![UniRide deployment diagram](docs/sprint4/uniride-deployment-sprint4.png)

### Which folder has which subsystem

All of the code is in the `uniride/` folder.

| Subsystem (Sprint 3) | Folder | What's built |
| -------------------- | ------ | ------------ |
| Web UI | `uniride/templates/` and `uniride/static/` for the shared layout, plus the `views.py`, `forms.py`, and `templates/` inside each app | Home, create account, sign in, verification, post a ride, find a ride, and ride details pages |
| Accounts & Verification | `uniride/accounts/` | Create account, email verification, sign in, and sign out |
| Ride Management | `uniride/rides/` | Post a ride, find a ride, ride details with the fare estimate, and the demo data command |
| Ride Coordination | `uniride/coordination/` | Not built yet (asking to join and accepting riders) |
| Notifications | `uniride/notifications/` | Sends the verification email |
| Places & Maps | `uniride/places/` | List of Pitt places and the distance between them |
| Data Storage | The `models.py` and `migrations/` in each app (Django ORM), and the database file `uniride/db.sqlite3` | User, University, Location, RideOption, and Ride tables |

`uniride/config/` has the Django settings and the main list of URLs. It isn't a subsystem.

The file `db.sqlite3` gets created on your own computer when you run the migrate step below. It isn't in the repo.

## How to run UniRide

### What you need

- Git
- Python 3.12 or newer (we use 3.13). Check with `python3 --version` on a Mac or `py -3.13 --version` on Windows. If it shows 3.11 or older, see [If something goes wrong](#if-something-goes-wrong) before you start.
- A web browser

Django 6.1.3 and python-dotenv 1.2.4 get installed in step 3.

### Steps

Run these in Terminal on a Mac or in PowerShell on Windows. When the commands are different, both are shown.

1. Get the code and go into the `uniride` folder.

   ```
   git clone https://github.com/sidkhandelwal7/UniRide.git
   cd UniRide/uniride
   ```

2. Make a virtual environment. Activate it on a Mac.

   Mac:

   ```
   python3 -m venv .venv
   source .venv/bin/activate
   ```

   Windows:

   ```
   py -3.13 -m venv .venv
   .\.venv\Scripts\python.exe --version
   ```

   On a Mac, the prompt should now start with `(.venv)`. On Windows, use `.\.venv\Scripts\python.exe` in place of `python` for the rest of the commands below.

3. Install the packages.

   ```
   python -m pip install -r requirements.txt
   ```

4. Make your own `.env` file from the example.

   Mac:

   ```
   cp .env.example .env
   ```

   Windows:

   ```
   Copy-Item .env.example .env
   ```

5. Create the database.

   ```
   python manage.py migrate
   ```

   Run this again every time you pull new code, because new features can add new tables.

6. (Optional) Add the demo accounts.

   ```
   python manage.py add_demo_data
   ```

   This makes two verified students you can sign in as right away, Dev Shah (`dev.demo@pitt.edu`) and Maya Lee (`maya.demo@pitt.edu`), with the password `uniride-demo-1530`. It also adds one ride Dev planned for tomorrow, from the Greyhound station to the Cathedral of Learning. It only works on your own computer (`DJANGO_DEBUG=True`), and running it again just resets the demo accounts.

7. Start the server.

   ```
   python manage.py runserver
   ```

8. Open http://127.0.0.1:8000/ in your browser. Press Control-C in the terminal to stop the server.

### How to check that it works

1. The home page shows "Share an Uber or Lyft with other Pitt students".
2. Click **Create account**. Enter a name, an email that ends in `@pitt.edu`, and a password with at least 8 characters. Emails are printed in the terminal (see [Features](#features)), so a made-up `@pitt.edu` address works.
3. Try an email that doesn't end in `@pitt.edu`. You should see "Only @pitt.edu email addresses can sign up."
4. Sign in with the account you made. The home page should say "Hi," and your name, and ask you to verify your Pitt email.
5. Look in the terminal where the server is running. Copy the link from the "Verify your UniRide account" email and open it. You should see "Your Pitt email is verified" and a **Verified Pitt student** badge.
6. Click **Post a ride**. Pick a meeting point, a destination, and a ride option, then click **Post ride**. You should see "Your ride is posted" and the ride's page with its estimated fare.
7. To see your ride the way another student would, open a private window and sign in as Maya (from setup step 6). If you skipped the demo accounts, make and verify a second account there instead. Click **Find a ride**, pick the same two places and the same date you posted, leave the times blank, and click **Search**. Your ride should show up with Maya's estimated share.
8. Click **Sign out**. You should see "You are signed out."
9. Stop the server and run the tests:

   ```
   python manage.py test
   ```

   The last line should say `OK`.

To look at the saved accounts and rides, make an admin user with `python manage.py createsuperuser`, start the server again, and open http://127.0.0.1:8000/admin/.

### Sending real emails (optional)

By default UniRide prints emails in the terminal. To send real emails, for example to test delivery to Pitt inboxes (issue #38), copy the `EMAIL_` lines from `.env.example` into your `.env` and fill them in. With Gmail you need 2-Step Verification turned on and an app password, which you use as `EMAIL_HOST_PASSWORD`. Restart the server after changing `.env`. Never commit `.env`.

### If something goes wrong

**`No matching distribution found for Django[argon2]==6.1.3`**

Your virtual environment was made with a Python older than 3.12. On a Mac this happens a lot with Anaconda: if your prompt starts with `(base)`, `python3` is Anaconda's Python, which can be older. Move the old virtual environment out of the way and make a new one with a newer Python. Run these in the `uniride` folder. If your prompt shows `(.venv)`, run `deactivate` first.

With Anaconda:

```
mv .venv .venv-old
conda create -n py313 python=3.13 -y
conda run -n py313 python -m venv .venv
source .venv/bin/activate
python --version
```

Without Anaconda: install Python 3.13 from [python.org](https://www.python.org/downloads/), then:

```
mv .venv .venv-old
python3.13 -m venv .venv
source .venv/bin/activate
python --version
```

On Windows, install Python 3.13 from [python.org](https://www.python.org/downloads/), close and reopen PowerShell, use a fresh clone and run step 2 again.

`python --version` should show 3.12 or newer. Then continue from step 3.

**Windows: PowerShell blocks activation**

The steps above call the virtual environment’s Python directly. No activation or change to the execution policy is needed.

**Windows: `python` isn't found or opens the Microsoft Store**

Python isn't installed yet, or PowerShell can't find it. Install Python 3.13 from [python.org](https://www.python.org/downloads/), then close and reopen PowerShell and try `python --version` again.

**`ModuleNotFoundError: No module named 'django'`**

Run step 3 again in the `uniride` folder. On macOS, activate the virtual environment first. On Windows, use `.\.venv\Scripts\python.exe` to install and run the packages.

**`Error: That port is already in use.`**

Run `python manage.py runserver 8001` and open http://127.0.0.1:8001/ instead.

## Features

### Create an account (US1)

A Pitt student makes an account with their name, @pitt.edu email, and a password. Other email addresses, and emails that already have an account, are rejected. The password is stored as an Argon2id hash (NFR6). New accounts start as unverified.

**How to use it:** click **Create account** on the home page and fill in the form.

### Verify your Pitt email (US2)

Right after sign-up, UniRide emails the student a one-time verification link. Opening the link verifies the account. A link stops working once it has been used, after 1 hour, or when a newer link is sent. Students who aren't verified can't post, find, or join rides. They see a message asking them to verify first, with a **Send me a new link** button.

**How to use it:** after creating an account, open the link in the email. While we develop, the email is printed in the terminal where `runserver` is running, so copy the link from there. To get a new link, sign in and click **Send me a new link**.

### Sign in and out (US19)

A student signs in with their Pitt email and password. A wrong email or password shows one message that doesn't say which one was wrong. After signing in, the student goes back to the page they were trying to open, or to the home page. Every page has a **Sign out** button. Pages that need a verified student tell the browser not to keep a copy, so the back button can't show them again after signing out.

**How to use it:** click **Sign in** at the top of any page.

### Post a ride (US4)

A verified student posts a ride before booking the Uber or Lyft, so other students going the same way can join and split the fare. They pick a meeting point and destination from our list of public places (airports, bus and train stations, event venues, and campus spots, never a home address) and a ride option: UberX, UberXL, Lyft Standard, or Lyft XL. Everything else has a default they can change: the date is today, the time window is from now until 30 minutes from now, open seats are 3 for UberX or Lyft Standard and 5 for the XL options, and luggage space is one bag per open seat. UniRide shows an error if the two places are the same, the time window is wrong or already over, there are too many or too few seats for the ride option, or the luggage space is negative. The ride is saved as "open". Nobody books or pays anything in UniRide.

**How to use it:** sign in with a verified account and click **Post a ride** on the home page.

### See a ride's details (US8)

The ride page shows the meeting point, destination, date, departure window, ride option, open seats, luggage space, and the organizer's name with a **Verified Pitt student** badge. It also shows the trip distance and an estimated fare: the ride option's base fare plus its per-mile rate times the distance, rounded to the nearest dollar. The estimated share is the estimated fare divided by everyone who would be in the ride, including the person looking at it. For example, an $84 estimate with the organizer and 2 accepted riders is $21.00 for a new rider.

Two things to know: the distance is a straight line between the two places, because we don't have a map service (US9), and the base fares and per-mile rates are our own estimates, not real Uber or Lyft prices. Accepting riders (US13) isn't built yet, so for now the share is split between the organizer and the person looking.

**How to use it:** after you post a ride, UniRide opens its page. You can also open a ride from the search results.

### Find a ride (US7)

A verified student searches for rides by starting place, destination, and date, and can also give a time range. The places come from the same list used for posting. The results only show open rides with the same places and date whose departure window overlaps the searched times. Rides whose window already ended today are left out, and you can't search for a date that already passed. Each result shows the departure window, the open seats, and the estimated share per person, and opens the ride's page. If nothing matches, the page says that no rides were found.

**How to use it:** sign in with a verified account, click **Find a ride** on the home page, fill in the form, and click **Search**. Leave both times blank to see every ride that day.

### Demo data

`python manage.py add_demo_data` makes two verified demo students and one ride, so you can try UniRide (or practice a demo) without waiting for verification emails. See step 6 of [How to run UniRide](#steps).

### Admin site

The Django admin site shows the saved tables. Make an admin user with `python manage.py createsuperuser` and open http://127.0.0.1:8000/admin/.

## What's not built yet

- Asking to join a ride (US10) and accepting or declining requests (US13). The **Ask to join** button is turned off, and the `coordination` app is empty.
- Because of that, the estimated share and the open seats don't change when riders are accepted yet (US8, US14).
- The My Rides page (US12). US19 says students should land there after signing in, so for now they go to the page they were trying to open, or the home page.
- Cancelling or changing a ride (US5, US18) and splitting the final fare after the trip (US17).
- Ride emails (join requests, cancellations, reminders). Only the verification email is built.
- Editing your profile (US3), the map (US9), and opening Uber or Lyft from UniRide (US6).
- Hosting. UniRide only runs on a laptop with SQLite.
- We haven't confirmed that our emails always reach Pitt inboxes quickly (issue #38).

## Backlog

Our user stories are in `user-stories.md` and on the [issues page](https://github.com/sidkhandelwal7/UniRide/issues). The work for each sprint is grouped in milestones (Sprint 5 and Sprint 6).

## How we use Git

We follow GitHub Flow. `main` always has working code, and every change goes through a pull request.

| Branch type | Naming convention | Example |
| ----------- | ----------------- | ------- |
| Feature | `feature/<description>` | `feature/verify-email` |
| Bugfix | `bugfix/<description>` | `bugfix/login-redirect` |
| Cleanup | `cleanup/<description>` | `cleanup/old-comments` |
| Docs | `docs/<description>` | `docs/final-readme` |
| Main | `main` | `main` |

Our rules:

1. Nobody commits directly to `main`. Make a new branch from the newest `main` for each story or task. Since Sprint 5, `main` is protected on GitHub, so a PR can only be merged after a teammate approves it and CI passes.
2. Branch descriptions are short, lowercase, and use dashes, for example `feature/post-ride`.
3. Commit messages start with a type: `feat:`, `fix:`, `test:`, `docs:`, `ci:`, or `refactor:`. Example: `feat: add the post a ride page (US4)`.
4. Open a pull request into `main` and link its issue in the description. Use `Closes #12` if the PR finishes the issue and `Refs #12` if it only does part of it. Work that isn't a user story, like cleanup, gets a task issue first.
5. At least one teammate who didn't write the PR reviews it and leaves a comment on a specific line: a question, a suggestion, or something they noticed.
6. The Product Owner checks the acceptance criteria on the issue and approves the PR from the requirements side.
7. CI has to pass before we merge. We merge with **Create a merge commit** and keep the branch, so the history stays visible.

## Continuous integration

Our CI is a GitHub Actions workflow in `.github/workflows/ci.yml`. It runs on every pull request into `main`, when the PR is opened and each time new commits are pushed to it. It also runs after each merge into `main`. It:

1. installs Python 3.13 and our packages from `requirements.txt`,
2. runs `python manage.py check` to look for problems in the Django project,
3. runs `python manage.py makemigrations --check --dry-run` to make sure no model change is missing a migration,
4. runs all of our tests with `python manage.py test`.

The results are on the [Actions page](https://github.com/sidkhandelwal7/UniRide/actions). To run the same checks on your laptop before you push, run these in the `uniride` folder:

```
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

If we kept going, we'd add a linter (like Ruff) and a test coverage report next.
