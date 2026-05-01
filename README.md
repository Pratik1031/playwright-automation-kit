# 🎭 Playwright Automation Starter Kit

A production-ready, BDD-based automation framework built with **Python + Playwright + PyTest-BDD**.  
Designed as a scaffold for SDET teams — plug in your app's URLs, selectors, and credentials and go.

---

## ✨ Features

| Feature | Details |
|---|---|
| **BDD with Gherkin** | PyTest-BDD feature files — human-readable, stakeholder-friendly |
| **Page Object Model** | Modular, maintainable page classes with a shared `BasePage` |
| **SSO / Auth support** | Token injection bypass — avoids live SSO redirects in test envs |
| **API mocking strategy** | Document pattern that cut E2E suite from 40+ min → <15 min |
| **PDF validation** | Extract text, tables, metadata from downloaded PDFs |
| **Config-driven execution** | Single `config.yaml` drives all environments (dev/qa/staging/prod) |
| **CI/CD ready** | GitHub Actions + GitLab CI pipelines included |
| **HTML + Video reports** | Auto-generated per run; videos/traces retained on failure |
| **Parallel execution** | `pytest-xdist` support with `-n auto` |
| **Smart waits** | Condition-based waits — eliminates `time.sleep()` flakiness |
| **Auto retry** | Configurable reruns for flaky tests |

---

## 📁 Project Structure

```
playwright-automation-kit/
│
├── config/
│   ├── config.yaml          # All environment config (URLs, timeouts, browser)
│   └── settings.py          # Settings loader (singleton)
│
├── tests/
│   ├── features/            # Gherkin .feature files
│   │   ├── login.feature
│   │   ├── api_validation.feature
│   │   └── pdf_validation.feature
│   │
│   ├── step_definitions/    # PyTest-BDD step implementations
│   │   ├── login_steps.py
│   │   ├── api_steps.py
│   │   └── pdf_steps.py
│   │
│   ├── pages/               # Page Object Model
│   │   ├── base_page.py     # All reusable Playwright actions
│   │   ├── login_page.py    # Login + SSO token injection
│   │   └── dashboard_page.py
│   │
│   ├── fixtures/            # Shared test data / fixture files
│   └── conftest.py          # Pytest fixtures (browser, page, auth, API client)
│
├── utils/
│   ├── api/
│   │   ├── api_client.py    # Reusable REST client with retry
│   │   └── sso_helper.py    # SSO token fetcher (real + mock)
│   ├── pdf/
│   │   └── pdf_validator.py # PDF text, table, metadata validation
│   └── helpers/
│       ├── data_generator.py # Faker-based test data factory
│       └── wait_helper.py    # Smart condition-based waits
│
├── scripts/
│   └── run_tests.sh         # CLI runner with presets
│
├── reports/                 # Generated at runtime (gitignored)
├── .github/workflows/ci.yml # GitHub Actions pipeline
├── .gitlab-ci.yml           # GitLab CI pipeline
├── pytest.ini               # Pytest configuration
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🚀 Quick Start

### 1. Clone & install

```bash
git clone https://github.com/YOUR_USERNAME/playwright-automation-kit.git
cd playwright-automation-kit

python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate

pip install -r requirements.txt
playwright install chromium
```

### 2. Configure

```bash
cp .env.example .env
# Edit .env with your credentials and URLs
```

Update `config/config.yaml` with your application's base URLs.

### 3. Run tests

```bash
# Smoke tests (fastest)
./scripts/run_tests.sh smoke

# Full regression
./scripts/run_tests.sh regression

# API tests only
./scripts/run_tests.sh api

# PDF validation tests
./scripts/run_tests.sh pdf

# Parallel regression (uses all available CPUs)
./scripts/run_tests.sh parallel

# Debug mode (headed browser, no retry)
./scripts/run_tests.sh debug
```

Or directly with pytest:

```bash
# Run by marker
pytest -m smoke -v

# Run specific feature
pytest tests/step_definitions/login_steps.py -v

# Run with specific env
ENV=staging pytest -m regression
```

---

## ⚙️ Configuration

All configuration lives in `config/config.yaml`. No hardcoded values in test code.

```yaml
environments:
  qa:
    base_url: "https://qa.yourapp.com"
    api_base_url: "https://qa-api.yourapp.com"
    timeout: 30000
    headless: true
```

Override any value via `.env`:

```bash
ENV=staging
BASE_URL=https://custom.yourapp.com
APP_USERNAME=testuser
APP_PASSWORD=testpass123
USE_MOCK_SSO=true
```

---

## 🔐 SSO Authentication Strategy

One of the key patterns in this framework is **SSO token injection** — bypassing live SSO redirects in test environments.

**The problem:** Live SSO flows (Azure AD, Okta) require browser redirects. In environments where the IdP isn't available or is slow, this adds 3–8 minutes per session. With 50+ scenarios, this was the primary driver of 40+ minute suite runs.

**The solution:**
1. Obtain a bearer token via API (`client_credentials` grant or pre-configured mock token)
2. Inject the token into `localStorage`/`sessionStorage` before navigating to the app
3. The app reads the token and skips the SSO redirect entirely

```python
# conftest.py — authenticated_page fixture
sso = SSOHelper()
token = sso.get_token()         # API call or mock — takes <1s
login.login_via_sso_token(token) # inject + navigate directly
```

Set `USE_MOCK_SSO=true` in `.env` when the IdP is unavailable in your environment.

**Result:** Reduced E2E suite execution time by **60%+**, enabled parallel execution.

---

## 📊 Reports

After each run, reports are saved to `reports/`:

| Report | Contents |
|---|---|
| `report.html` | Full HTML report with pass/fail, duration, logs |
| `traces/*.zip` | Playwright traces (open with `playwright show-trace`) |
| `videos/*.webm` | Video recordings (retained on failure) |
| `downloads/*.pdf` | Downloaded PDF files for validation |

View a trace:
```bash
playwright show-trace reports/traces/test_login.zip
```

---

## 🏷️ Test Markers

```bash
pytest -m smoke       # Fast sanity checks (~2 min)
pytest -m regression  # Full suite
pytest -m api         # API-only
pytest -m ui          # UI/browser only
pytest -m pdf         # PDF validation
pytest -m "smoke and api"  # Combine markers
```

---

## 🔄 CI/CD

### GitHub Actions
Pipeline is defined in `.github/workflows/ci.yml`.  
Add secrets in **Settings → Secrets and variables → Actions**:
- `APP_USERNAME`, `APP_PASSWORD`, `API_KEY`
- `SSO_CLIENT_ID`, `SSO_CLIENT_SECRET`, `SSO_TOKEN_URL`
- `USE_MOCK_SSO` (set to `true` for CI environments)

### GitLab CI
Pipeline is defined in `.gitlab-ci.yml`.  
Add variables in **Settings → CI/CD → Variables**.

Both pipelines:
- Run smoke tests on every PR/MR
- Run regression on merge to `main`
- Run full suite nightly on `staging`
- Upload HTML reports and traces as artifacts

---

## 🧩 Extending the Framework

### Add a new page

```python
# tests/pages/my_page.py
from tests.pages.base_page import BasePage

class MyPage(BasePage):
    MY_BUTTON = "[data-testid='my-btn']"

    def click_my_button(self):
        self.click(self.MY_BUTTON)
```

### Add a new feature

1. Create `tests/features/my_feature.feature` with Gherkin scenarios
2. Create `tests/step_definitions/my_steps.py` with step implementations
3. Add `scenarios("../features/my_feature.feature")` at the top

### Add a new environment

```yaml
# config/config.yaml
environments:
  uat:
    base_url: "https://uat.yourapp.com"
    api_base_url: "https://uat-api.yourapp.com"
    timeout: 45000
    headless: true
```

Then run with `ENV=uat pytest -m smoke`.

---

## 🛠️ Tech Stack

| Tool | Version | Purpose |
|---|---|---|
| Python | 3.11+ | Core language |
| Playwright | 1.44 | Browser automation |
| PyTest | 8.2 | Test runner |
| PyTest-BDD | 7.2 | Gherkin BDD support |
| pytest-html | 4.1 | HTML reporting |
| pdfplumber | 0.11 | PDF table extraction |
| pypdf | 4.2 | PDF reading + metadata |
| Faker | 25.2 | Test data generation |
| pytest-xdist | 3.5 | Parallel execution |
| requests | 2.32 | API testing |

---

## 📄 License

MIT — free to use, fork, and adapt for your projects.

---

*Built by [Pratik Dahekar](https://linkedin.com/in/pratikdahekar7) · [LinkedIn](https://linkedin.com/in/pratikdahekar7) · [GitHub](https://github.com/Pratik1031)*
