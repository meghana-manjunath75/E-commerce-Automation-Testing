# PowerPoint Preparation Guide

This guide proposes 14 slides for a professional college presentation about the Morrow Market/VerityQA project.

## Slide 1 - Project Title

**Title:** Automated E-Commerce Website Testing Using Selenium

**Key points:**
- Morrow Market demo storefront
- VerityQA testing dashboard
- Python, Selenium, Pytest, FastAPI
- Mini-project presentation

**Suggested screenshot/diagram:**
- Project title graphic with Morrow Market and VerityQA logos/text

**Technical explanation:**
- This is both a local application-under-test and an automation framework.

**Speaker notes:**
- Introduce that the project is browser automation rather than unit testing alone.
- Mention that it combines a demo website, Selenium tests, reporting, and a dashboard.

## Slide 2 - Problem and Objective

**Title:** Why Automation Is Needed

**Key points:**
- E-commerce workflows are repetitive.
- Manual testing can miss regressions.
- Login, cart, checkout, sorting, and logout need repeated verification.
- Objective: automate important workflows with real browser interactions.

**Suggested screenshot/diagram:**
- Manual testing vs automated testing comparison.

**Technical explanation:**
- Tests execute in real Chrome and verify observable UI behavior.

**Speaker notes:**
- Explain why test data and locators should not be embedded in test scripts.

## Slide 3 - Scope and Implemented Features

**Title:** What the Project Covers

**Key points:**
- Registration and login
- Product browsing/search/filter/sort
- Cart and quantity updates
- Checkout validation and confirmation
- Logout
- One atomic end-to-end test with 12 reported stages
- Same customer journey in visible demo mode

**Suggested screenshot/diagram:**
- End-to-end workflow arrows.

**Technical explanation:**
- Distinguish implemented features from proposed future enhancements.

**Speaker notes:**
- Be explicit that checkout is a demo and no real payment occurs.

## Slide 4 - Technology Stack

**Title:** Tools and Technologies

**Key points:**
- Python
- Selenium WebDriver
- Pytest
- FastAPI/Uvicorn
- HTML/CSS/JavaScript
- openpyxl
- pytest-html
- Chrome
- Git/GitHub

**Suggested screenshot/diagram:**
- Technology stack pyramid or four-layer stack.

**Technical explanation:**
- Python coordinates the application and automation.
- FastAPI serves local HTTP pages and dashboard APIs.

**Speaker notes:**
- Explain the role of every technology briefly.

## Slide 5 - System Architecture

**Title:** Overall System Architecture

**Key points:**
- Morrow Market on port 3000
- VerityQA dashboard on port 8000
- Selenium/Chrome executes tests
- Pytest organizes and reports tests
- Reports and screenshots persist to disk

**Suggested screenshot/diagram:**
- Mermaid architecture diagram from `PROJECT_HANDOVER.md`

**Technical explanation:**
- Browser interaction crosses the Selenium and HTTP boundaries.

**Speaker notes:**
- Walk left to right from UI to FastAPI to Selenium to reports.

## Slide 6 - Demo Store and Backend

**Title:** Morrow Market Demo Store

**Key points:**
- Server-rendered HTML
- Eight demo products
- Session cookie and in-memory state
- Registration, login, cart, wishlist, checkout
- Local FastAPI routes

**Suggested screenshot/diagram:**
- Homepage plus inventory/cart screenshots

**Technical explanation:**
- `demo_app/server.py` is both the page renderer and backend route handler.

**Speaker notes:**
- Clarify that state is intentionally in memory and clears on server restart.

## Slide 7 - Page Object Model

**Title:** Automation Framework and Page Objects

**Key points:**
- `BasePage` shared waiting/actions
- Separate page classes
- Stable locators
- External JSON data
- Reusable scenario functions

**Suggested screenshot/diagram:**
- Class/module relationship diagram.

**Technical explanation:**
- Test scripts call scenario/page methods instead of embedding many locators.

**Speaker notes:**
- Explain one example, such as `LoginPage.login()` calling username/password/login methods.

## Slide 8 - Pytest and Test Fixtures

**Title:** How Test Execution Works

**Key points:**
- Session-scoped Chrome fixture
- Function-scoped reset fixture
- Authenticated fixture
- Presentation fixture
- Failure hook
- JSON/Excel/HTML export

**Suggested screenshot/diagram:**
- Pytest lifecycle sequence.

**Technical explanation:**
- One browser process is shared but independent tests reset navigation/cookies.

**Speaker notes:**
- Explain that Selenium waits and hooks separate setup/reporting from test logic.

## Slide 9 - Ordered Customer Journey

**Title:** One Customer Journey, 12 Reported Stages

**Key points:**
- TC01 Registration → TC02 Login
- TC03 Browse → TC04 Category → TC05 Search → TC06 Sort
- TC07 Add to cart → TC08 Update cart
- TC09 Checkout details → TC10 Validation → TC11 Order → TC12 Logout

**Suggested screenshot/diagram:**
- A 12-stage horizontal journey map in customer sequence.

**Technical explanation:**
- Pytest runs one stateful end-to-end test; the dashboard and reports retain stage-level results.

**Speaker notes:**
- Explain the single browser/account session and why dependent stages cannot run alone.

## Slide 10 - Continuous Demo Journey

**Title:** Continuous 12-Stage Presentation Demo

**Key points:**
- Registration first; one successful login
- Browse, category, search, price sorting
- Add/update/remove cart products
- Checkout validation, review, order confirmation
- Logout last; one browser throughout

**Suggested screenshot/diagram:**
- Storyline with all 12 stages in order.

**Technical explanation:**
- Demo and automated suite call the same customer journey implementation.

**Speaker notes:**
- Demonstrate visible Chrome and explain pacing options.

## Slide 11 - Testing Dashboard

**Title:** VerityQA Dashboard

**Key points:**
- AST test discovery
- Full/single/demo execution
- Live counts and polling
- Current action and actual/expected results
- Screenshots and HTML reports
- Execution history

**Suggested screenshot/diagram:**
- Screenshot of Test Runner or Overview.

**Technical explanation:**
- `TestRunManager` runs Pytest in a subprocess and persists live status to JSON.

**Speaker notes:**
- Show the dashboard workflow: select test, run, monitor, open report.

## Slide 12 - Optional AI Testing Agent

**Title:** Natural-Language Testing Agent

**Key points:**
- Pydantic-validated action plan
- Configurable OpenAI-compatible provider
- Clearly labeled rule-based fallback
- Restricted safe action types
- SSE status, logs, screenshots, HTML report

**Suggested screenshot/diagram:**
- Screenshot of AI Testing Agent section.

**Technical explanation:**
- The agent does not execute arbitrary LLM-generated code.

**Speaker notes:**
- Keep this slide at concept level; it is additional functionality.

## Slide 13 - Reports and Verified Results

**Title:** Evidence and Execution Results

**Key points:**
- HTML, JSON, Excel
- Failure screenshots
- Current per-stage results from `test-results/latest.json`
- Historical failures remain visible in dashboard history
- Historical dashboard runs also include failures/errors

**Suggested screenshot/diagram:**
- Screenshots of pytest HTML summary and latest JSON/Excel

**Technical explanation:**
- Results are generated from assertions; never present historical pass counts as the current run.

**Speaker notes:**
- Do not claim every historical run passed.
- Say the latest stored independent JSON recorded 13 pass.

## Slide 14 - Challenges, Future Work, and Conclusion

**Title:** Learning Outcomes and Improvements

**Key points:**
- Challenges: flaky waits, repeat account data, stale documentation, reporting, concurrency
- Solutions: explicit waits, UUID registration, POM, hooks, locks
- Future: CI/CD, cross-browser support, database state, parallel execution
- Conclusion: practical browser automation platform

**Suggested screenshot/diagram:**
- Before/after maintainability diagram or key results summary

**Technical explanation:**
- The project demonstrates test architecture, not only test scripts.

**Speaker notes:**
- End with the professional value: maintainability, repeatability, evidence, and reporting.
