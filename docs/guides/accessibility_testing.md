# Accessibility Testing

Automated accessibility tests using [pytest-playwright](https://playwright.dev/python/docs/test-runners) and [axe-playwright-python](https://pypi.org/project/axe-playwright-python/).

## Setup

```bash
mise run web:install:playwright           # First time only
```

## Usage

```bash
mise run web:test:a11y                    # Run a11y tests
mise run web:test:a11y -- --headed        # Run with visible browser
mise run web:test:a11y -- --slowmo 500    # Run with slow-motion
```

## How it works

- **pytest-playwright** provides `page`, `context`, and `browser` fixtures automatically
- **axe-playwright-python** runs [axe-core](https://github.com/dequelabs/axe-core) accessibility checks on the rendered page
- **pytest-django** `live_server` fixture spins up a real Django server for Playwright to hit
- Tests are marked with `@pytest.mark.accessibility` so they can be run selectively
- Every axe test calls `assert_no_axe_violations(page)` (`tests/utils/axe.py`), which runs the WCAG 2.1 A and AA rules of axe, without its best-practice rules

## ATS pages

`src/web/tests/presentation/ats/accessibility/` runs axe (WCAG 2.1 A and AA rules) on the pages of the ATS: organisme pages, recrutement pages, the tabs of the candidature panel, the étape change and refus dialogs. They run on every PR in the `test-web-a11y` job, whose failure does not block the merge ([ADR-001](../architecture-decisions/ADR-001-testing-strategy.md)).

```bash
mise run web:test:a11y -- tests/presentation/ats
```

- The task builds the frontend, and the tests serve it through `live_server`.
- `seeded_recruteur` loads the demo dataset and `sign_in(SUPERVISEUR)` opens a page signed in as the superviseur of the dataset (`tests/presentation/ats/seed.py`).
- The browser asks for reduced motion, so a dialog is at full opacity when axe reads its contrast.
- The contrast check of `assert_no_axe_violations` leaves out the labels of disabled controls, which WCAG 1.4.3 exempts.
- When you add a page or a dialog to the ATS, add a case to `test_ats_a11y.py`.

## Weekly report

The `Web accessibility report` workflow runs every accessibility test each Monday with `AXE_REPORT_PATH` set, and writes the report in its job summary. It can also be started by hand from the Actions tab. With this variable, each axe test also runs the default axe rules, best practices included, and records the results axe leaves to a human check. The job stays green when a test fails, and the summary then ends with a warning that names the two causes: a violation of the strict test, or an error that leaves the report incomplete.

```bash
rm -f axe-report.md && AXE_REPORT_PATH=$PWD/axe-report.md mise run web:test:a11y
```

The workflow also sets `AXE_SUMMARY_PATH`, where the tests write as JSON the number of rules in violation and of rules to check by hand. Outside a pull request, it ends by posting `{"rules": …, "runUrl": …, "testsFailed": …}` to the webhook whose address is in the `A11Y_REPORT_WEBHOOK_URL` secret, with the `N8N_WEBHOOK_TOKEN` secret in the `X-Webhook-Token` header and `rules` empty when the tests wrote no summary. An n8n workflow writes the message from these values and posts it in the team's Tchap room.
