# ─────────────────────────────────────────────────────────────────────────────
#  Feature: API Validation
#  Validates core REST API endpoints for correctness and performance.
# ─────────────────────────────────────────────────────────────────────────────

Feature: API Endpoint Validation

  @smoke @api
  Scenario: Health check endpoint returns 200
    Given the API is available
    When I send a GET request to "/health"
    Then the response status should be 200
    And the response should contain key "status"

  @regression @api
  Scenario: Get user returns correct data
    Given the API is available
    When I send a GET request to "/users/1"
    Then the response status should be 200
    And the response should contain key "id"
    And the response should contain key "email"

  @regression @api
  Scenario: Create user with valid data
    Given the API is available
    When I send a POST request to "/users" with valid user data
    Then the response status should be 201
    And the response should contain key "id"

  @regression @api
  Scenario: API responds within acceptable time
    Given the API is available
    When I send a GET request to "/users"
    Then the response status should be 200
    And the response time should be under 2 seconds

  @regression @api
  Scenario: Unauthenticated request is rejected
    Given the API is available
    When I send an unauthenticated GET request to "/users/profile"
    Then the response status should be 401
