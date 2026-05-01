# ─────────────────────────────────────────────────────────────────────────────
#  Feature: Login
#  Covers standard login, SSO login, and negative scenarios.
# ─────────────────────────────────────────────────────────────────────────────

Feature: User Authentication

  Background:
    Given the user is on the login page

  @smoke @ui
  Scenario: Successful login with valid credentials
    When the user enters valid username and password
    And clicks the login button
    Then the user should be redirected to the dashboard
    And the welcome message should be displayed

  @smoke @ui
  Scenario: Successful SSO login via token injection
    When the user authenticates via SSO token
    Then the user should be redirected to the dashboard
    And the session should be active

  @regression @ui
  Scenario: Login fails with invalid password
    When the user enters valid username and invalid password
    And clicks the login button
    Then an error message should be displayed
    And the user should remain on the login page

  @regression @ui
  Scenario: Login fails with empty credentials
    When the user clicks the login button without entering credentials
    Then an error message should be displayed

  @regression @ui
  Scenario Outline: Login fails with various invalid inputs
    When the user enters "<username>" and "<password>"
    And clicks the login button
    Then an error message should be displayed

    Examples:
      | username          | password     |
      | invalid@test.com  | wrongpass    |
      | notexist@test.com | Password123! |
      |                   | Password123! |
