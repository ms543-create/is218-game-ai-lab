# Ghosts in the Gym

Updated December 1, 2026. This record follows the individual project across all three reviews. The basketball concept was selected with the project owner on December 1. Earlier room experiments are superseded by this revision.

## Plan

**Question and audience.** Can recording your own basketball cut make timing a pass into an understandable puzzle? The audience is basketball fans who want a short browser challenge.

| Idea | Useful interaction | Choice |
| --- | --- | --- |
| Bank Shot | Adjust angle and power to solve a trick shot. | Would require tuning ball physics before checking whether the puzzle is enjoyable. |
| Ghosts in the Gym | Record five moves, then time a pass to that ghost teammate. | Selected. A fixed court and discrete beats make the rules reproducible and explainable. |

**Five stories.** A player can (1) register, sign in, and sign out, (2) record a route and time a pass, (3) save the server-calculated outcome once, (4) find their own history and replay after signing in again, and (5) change their display name and password using the current password.

**Tools and architecture.** HTML forms and a JavaScript Canvas display the half-court. Flask validates the request and session. A pure Python rule evaluates the route. SQLite stores users, expiring sessions, owned rounds, and results. Flask-Login handles the authenticated user, Flask-WTF checks CSRF tokens, Werkzeug hashes passwords, and pytest checks behavior. The server uses the signed-in owner when querying records. A unique round ID prevents repeated saves from creating extra results.

Browser actions → Flask access and input checks → rule evaluation → SQLite transaction → private history and replay.

**Story to feature to check.** “Find my play when I sign back in” becomes the private dashboard. Its test saves an assist, signs out, starts a new app instance against the same database, signs in, and finds the original result.

**Assumption.** Players will enjoy revising a route after a missed connection. A classmate should attempt the challenge and explain whether the outcome tells them what to change. Measure attempts to first assist and whether they can explain a failed pass. The dashboard counts saved plays and assists; the peer task remains pending.

**Creative experiment.** AI proposed the five-beat puzzle. Exhaustive enumeration tests whether it has legal solutions and whether successful timing is meaningful. Phone layout and a full keyboard-only journey remain planned. Forms have native controls, labels, and focus styling. All evidence uses synthetic accounts.

### Original sources and evidence

| Source | Date checked | Fact and project interpretation |
| --- | --- | --- |
| [Flask-Login documentation](https://flask-login.readthedocs.io/en/latest/) | November 12, 2026 | Session management leaves finer permissions to the application. The implementation checks round ownership and tests second-user access. |
| [SQLite uniqueness constraints](https://www.sqlite.org/lang_createtable.html#unique_constraints) | November 12, 2026 | A unique constraint prevents duplicate keys. The result table uses its required round ID as the primary key, checked with sequential and concurrent requests. |
| [Course local game example](https://keithwilliams.org/is218-studio/examples/full-game.html) | November 12, 2026 | The example runs its Flask backend locally. This project also supplies a local server and a public research site. |

The facts above informed the implementation. The enjoyment and accessibility assumptions still need human testing. Codex suggested the stories, implemented the app, and executed the checks. The project owner chose the basketball concept. The owner’s explanation and real peer feedback remain to be recorded.

[Research site](./index) · [Repository](https://github.com/ms543-create/is218-game-ai-lab) · [Career research/portfolio](https://ms543-create.github.io/career---portfolio/) · [Open peer task](https://github.com/ms543-create/is218-game-ai-lab/issues/1)

Changed — Replaced the room plan with the selected basketball puzzle and five account-to-history stories.

Checked — Compared the two concepts and linked source evidence to ownership and persistence decisions.

Next — Have a classmate inspect a source and explain one assumption; record the owner’s scope rationale.

## First Working Slice

**Review 2.** The runnable local app supports signup → sign-in → five-step ghost route → server-calculated result → sign-out. Run it using the [repository setup instructions](https://github.com/ms543-create/is218-game-ai-lab#run-the-basketball-app). After starting the server, open http://127.0.0.1:4190 on that computer. The public Pages site contains the research and evidence. The game requires the local Python server.

**Observed December 1.** Fifteen pytest cases passed, including rule outcomes, access checks, saved data, and replay consistency. An actual browser walkthrough created a synthetic account, signed in, opened an empty dashboard, recorded right/up/right/up/wait, passed on beat five, and displayed a saved two-point ghost assist. Sign-out and signing in again were verified through automated HTTP tests.

**Pattern comparison.** The app records movement commands as strings and interprets them through a movement table, a small Command-style approach. A separate simple conditional reference evaluates the same inputs. The experiment compared all 15,625 five-step route/timing pairs: 3,745 legal pairs, 30 scoring pairs, zero outcome differences. The table keeps each movement displacement visible in one place, while saved commands support replay. A class hierarchy was unnecessary for the current five actions. The comparison establishes equivalent outcomes within this challenge; human readability remains an owner review task.

**AI experiment outcome.** The proposed puzzle is solvable, but scoring is confined to beat five because the catch zone is four moves away and the lane is blocked on even beats. This limits timing variety in the first challenge. Next, ask a player whether the route revision is satisfying before adding another challenge.

[App and setup](https://github.com/ms543-create/is218-game-ai-lab#run-the-basketball-app) · [Rule and account tests](https://github.com/ms543-create/is218-game-ai-lab/blob/main/tests/test_gym.py) · [Pattern experiment](https://github.com/ms543-create/is218-game-ai-lab/blob/main/experiments/compare_rules.py) · [CI checks](https://github.com/ms543-create/is218-game-ai-lab/actions/workflows/app-tests.yml) · [Peer task](https://github.com/ms543-create/is218-game-ai-lab/issues/1)

Changed — Implemented registration, one basketball challenge, server-side scoring and saving, and sign-out.

Checked — Fifteen automated cases passed; the browser showed a saved assist; the pattern comparison matched across all inputs.

Next — A real classmate should play, record confusion in the issue, and retry any accepted fix.

## Integrated Build

**Review 3.** Sign in, create a play, save its outcome, sign out, and sign in again to find it in private history. Each result includes its route, pass beat, explanation, and replay. Account settings update the display name and change the password after verifying the current password. Password changes revoke every existing session for that account.

| Check executed December 1 | Observed outcome |
| --- | --- |
| Wrong password | HTTP 401 and a visible error; the private dashboard remained inaccessible. |
| Second account requests another account’s round | Read and write requests returned 404; the result was absent from the second account’s history. A forged user ID on name update affected only the signed-in account. |
| Expired session | The test moved the server-side expiry into the past. Dashboard and create requests redirected to login; zero rounds were created. Real-time 30-minute waiting remains unrun. |
| Duplicate save | Repeated requests retained the original result. Two concurrent finish requests also produced exactly one row. |
| Restart and sign in again | A new app instance using the same database returned the saved play after login. |
| Name and password update | Name persisted. Wrong current password was rejected. New password worked, old password failed, and both existing sessions lost access. |
| CSRF and invalid game inputs | Requests without tokens or with illegal moves were rejected; invalid input created no result. |

**Presentation choice.** Use a 2D half-court, text rules, native controls, and a replay. The screen can explain route timing with five steps and one defender. Audio and 3D research remain planned. No generated audio is included.

**Limits and next checks.** This is a local classroom application with synthetic data. Public backend deployment, phone layout checks, full keyboard-only review, and a real peer retry remain pending. The single challenge has limited replay variety. The career portfolio is cross-linked, while its separate research depth requires its own review.

[Working app setup](https://github.com/ms543-create/is218-game-ai-lab#run-the-basketball-app) · [Repository](https://github.com/ms543-create/is218-game-ai-lab) · [Relevant tests](https://github.com/ms543-create/is218-game-ai-lab/blob/main/tests/test_gym.py) · [CI](https://github.com/ms543-create/is218-game-ai-lab/actions/workflows/app-tests.yml) · [Change history](https://github.com/ms543-create/is218-game-ai-lab/commits/main/) · [Open peer task](https://github.com/ms543-create/is218-game-ai-lab/issues/1)

Changed — Connected saved plays to private history and replay, and added display-name and password updates.

Checked — Access isolation, session expiry, duplicate saves, restart persistence, and password revocation passed automated checks.

Next — Complete real peer review and phone/keyboard checks, then record the reviewer’s retry before closing the issue.


## Review 4

**December 3, 2026 — Demo preparation.** [Portfolio presentation](https://ms543-create.github.io/career---portfolio/demo.html) · [App setup](https://github.com/ms543-create/is218-game-ai-lab#run-the-basketball-app) · [Repository](https://github.com/ms543-create/is218-game-ai-lab) · [Tests](https://github.com/ms543-create/is218-game-ai-lab/blob/main/tests/test_gym.py) · [Open review issue](https://github.com/ms543-create/is218-game-ai-lab/issues/1)

Start the local app on port 4190 before class. Sign in with a synthetic account, record right/up/right/up/wait, pass on beat five, and save. Show two points, sign out, sign back in and open the same saved result from private history. Explain that the server computes the score and filters history by the signed-in account; browser animation does not authorize a score.

**Changed** — Added the presentation path and saved-result rehearsal steps. Game rules are unchanged.

**Checked** — Reran the full automated suite on December 3: 15 passed. These include persistence and sign-in-again checks; this rerun is not a new browser rehearsal.

**Next** — Personally rehearse the sign-out/sign-in demo, finish real peer review and phone/keyboard checks. Public backend hosting remains pending; GitHub Pages serves the research site only.

Momo chose the concept and direction; Codex implemented and tested the app. Independent explanation and real peer feedback are still pending. No extra AI/audio/3D capability or human contribution is claimed.

## Improve and Hand Off

[Run the app locally](https://github.com/ms543-create/is218-game-ai-lab#run-the-basketball-app) · [Repository](https://github.com/ms543-create/is218-game-ai-lab) · [Review issue and retry record](https://github.com/ms543-create/is218-game-ai-lab/issues/1) · [Pytest suite](https://github.com/ms543-create/is218-game-ai-lab/blob/main/tests/test_gym.py) · [GitHub Actions](https://github.com/ms543-create/is218-game-ai-lab/actions/workflows/app-tests.yml) · [Separate career research](https://ms543-create.github.io/career---portfolio/career-research.html)

**Setup.** Clone this repository and use Python 3.14. Create a virtual environment with `python -m venv .venv`, then activate it or use its Python executable. Run `python -m pip install -r requirements.txt` and `python -m flask --app gym run --host 127.0.0.1 --port 4190`. Open `http://127.0.0.1:4190` on that computer and use synthetic accounts. The `instance/` folder holds the saved data across server restarts.

**Classmate task.** “Sign in, play one round, and save the result. Sign out, sign back in, and find the same replay. Change your display name and confirm it persists after signing back in. Switch to a second test account and check whether the first account’s replay appears in history or opens from its saved URL.” Let the classmate choose the route and find the controls without coaching, then swap roles. Record where they paused, what they expected, what changed based on their feedback, and what happened when the same person retried in the [review issue](https://github.com/ms543-create/is218-game-ai-lab/issues/1).

**Changed.** An automated walkthrough of the save flow found that an out-of-bounds move cleared all five choices and the selected pass beat. The form now keeps those selections so the player can fix one move and try again. The server still validates the route before saving.

**Checked December 6.** The targeted regression test failed before the fix and passed afterward. `python -m pytest -q tests` passed 16 tests, including keeping form choices and saving after a correction, recovering a saved play after sign-out and app restart, isolating private history, and persisting account updates. `python -m experiments.compare_rules` compared 15,625 route and timing combinations with zero differences between implementations. The linked CI workflow runs pytest on pushes to `main`.

**Pattern and AI.** Each move is recorded as a command such as `right` or `wait`. A lookup table maps each command to a displacement, and the saved list can be replayed in order. The five actions fit in one table, so a class for each move would add setup without helping replay. Codex helped propose the puzzle, implement the app and route recovery, and write the regression test. The failing and passing test and the comparison against conditional rules are the checks for that work.

**Reviewer feedback and follow-up.** The reviewer reported finding the saved replay after signing back in, checking that a second account could not open it, and confirming that a display-name change persisted. They suggested naming the beat and move that went out of bounds. The game now reports both, for example, “Beat 1: Moving left takes your ghost off the court.” Automated checks cover invalid moves on beats 1 and 2, preservation of the other choices and pass beat, and saving the corrected play. All 17 tests passed.

**Still to check.** The same reviewer’s retry is pending. Ask them to submit an out-of-bounds move, use the message to correct that move, and save the play. Record their retry in the linked review issue. A phone layout check and a full keyboard-only walkthrough are also pending.
