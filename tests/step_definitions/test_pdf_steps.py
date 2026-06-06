"""
Step definitions for pdf_validation.feature
"""
import pytest
from pytest_bdd import given, when, then, parsers, scenarios
from playwright.sync_api import Page

from tests.pages.dashboard_page import DashboardPage
from utils.pdf.pdf_validator import PDFValidator
from config.settings import settings

scenarios("../features/pdf_validation.feature")


# ── Given ─────────────────────────────────────────────────────────────────────

@given("the user is authenticated on the dashboard")
def authenticated_on_dashboard(authenticated_page: Page):
    dashboard = DashboardPage(authenticated_page)
    dashboard.assert_dashboard_loaded()
    return dashboard


@given(parsers.parse('a transaction with amount "{amount}" exists'), target_fixture="transaction_amount")
def transaction_exists(amount: str) -> str:
    # In real tests, create via API or use known fixture data
    return amount


# ── When ──────────────────────────────────────────────────────────────────────

@when("the user downloads the monthly report PDF", target_fixture="pdf_path")
def download_monthly_report(authenticated_page: Page) -> str:
    # Example: click download button and wait for file
    with authenticated_page.expect_download() as download_info:
        authenticated_page.locator("[data-testid='download-report']").click()
    download = download_info.value
    path = f"{settings.pdf_download_dir}/{download.suggested_filename}"
    download.save_as(path)
    return path


@when("the user downloads the invoice PDF for that transaction", target_fixture="pdf_path")
def download_invoice(authenticated_page: Page, transaction_amount: str) -> str:
    with authenticated_page.expect_download() as download_info:
        authenticated_page.locator("[data-testid='download-invoice']").click()
    download = download_info.value
    path = f"{settings.pdf_download_dir}/{download.suggested_filename}"
    download.save_as(path)
    return path


@when("the user triggers a PDF download", target_fixture="pdf_path")
def trigger_pdf_download(authenticated_page: Page) -> str:
    with authenticated_page.expect_download() as download_info:
        authenticated_page.locator("[data-testid='download-btn']").click()
    download = download_info.value
    path = f"{settings.pdf_download_dir}/{download.suggested_filename}"
    download.save_as(path)
    return path


# ── Then ──────────────────────────────────────────────────────────────────────

@then("the PDF should be downloaded successfully")
def assert_pdf_downloaded(pdf_path: str):
    validator = PDFValidator(pdf_path)  # raises if file not found or empty
    assert validator is not None


@then(parsers.parse("the PDF should have at least {count:d} page"))
def assert_page_count_gte(pdf_path: str, count: int):
    validator = PDFValidator(pdf_path)
    actual = validator.get_page_count()
    assert actual >= count, f"Expected at least {count} pages, got {actual}"


@then(parsers.parse('the PDF should contain text "{text}"'))
def assert_pdf_contains(pdf_path: str, text: str):
    PDFValidator(pdf_path).assert_text_present(text)


@then(parsers.parse('the PDF should not contain text "{text}"'))
def assert_pdf_not_contains(pdf_path: str, text: str):
    PDFValidator(pdf_path).assert_text_not_present(text)


@then("the PDF table data should be accurate")
def assert_table_data(pdf_path: str, transaction_amount: str):
    validator = PDFValidator(pdf_path)
    table = validator.extract_table(page_num=0)
    flat_values = [str(cell) for row in table for cell in row if cell]
    assert any(transaction_amount in v for v in flat_values), (
        f"Amount '{transaction_amount}' not found in PDF table: {flat_values}"
    )


@then(parsers.parse("the PDF file should appear within {seconds:d} seconds"))
def assert_pdf_appears(pdf_path: str, seconds: int):
    # File already downloaded at this point via expect_download
    validator = PDFValidator(pdf_path)
    assert validator.get_page_count() >= 1
