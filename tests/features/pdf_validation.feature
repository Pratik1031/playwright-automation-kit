# ─────────────────────────────────────────────────────────────────────────────
#  Feature: PDF Validation
#  Validates PDF downloads for content, structure, and data accuracy.
# ─────────────────────────────────────────────────────────────────────────────

Feature: PDF Document Validation

  Background:
    Given the user is authenticated on the dashboard

  @regression @pdf
  Scenario: Generated report PDF contains expected content
    When the user downloads the monthly report PDF
    Then the PDF should be downloaded successfully
    And the PDF should have at least 1 page
    And the PDF should contain text "Monthly Report"
    And the PDF should contain text "Generated on"
    And the PDF should not contain text "ERROR"

  @regression @pdf
  Scenario: Invoice PDF contains correct transaction data
    Given a transaction with amount "1500.00" exists
    When the user downloads the invoice PDF for that transaction
    Then the PDF should contain text "1500.00"
    And the PDF should contain text "Invoice"
    And the PDF table data should be accurate

  @smoke @pdf
  Scenario: PDF download completes within acceptable time
    When the user triggers a PDF download
    Then the PDF file should appear within 15 seconds
