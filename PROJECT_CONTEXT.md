# E-Commerce Automation Testing Project

## 1. Project Overview
This project is an e-commerce website automation testing system developed as a software testing mini-project.

The objective is to test the functionality of an online shopping website using automated test cases and generate reports to evaluate whether the application behaves as expected.

## 2. Project Objectives
- Develop an e-commerce demo website.
- Automate important shopping website workflows.
- Verify login and registration functionality.
- Test product browsing, searching and sorting.
- Validate shopping cart operations.
- Test checkout and order confirmation.
- Verify logout functionality.
- Generate automated test reports.

## 3. Technologies Used
- Python – Main programming language.
- Selenium WebDriver – Browser automation.
- Pytest – Test execution and management.
- FastAPI – Backend for the demo website.
- HTML, CSS and JavaScript – Frontend development.
- Git and GitHub – Version control and project hosting.

## 4. Project Architecture
The project is organized into the following modules:

- `demo_app/` – E-commerce demo website.
- `dashboard/` – Testing dashboard and test execution interface.
- `pages/` – Page Object Model classes for website pages.
- `tests/` – Automated test cases.
- `demo_mode/` – Continuous presentation demo journey.
- `config/` – Test configuration and test data.
- `reports/` – Test reports and execution history.
- `screenshots/` – Screenshots captured during test execution.
- `utils/` – Reusable testing utilities and scenarios.

## 5. Functionalities Tested
1. User registration.
2. Login with valid credentials.
3. Login with invalid credentials.
4. Login with empty credentials.
5. Navigation to the products page.
6. Sorting products by price.
7. Adding products to the cart.
8. Removing products from the cart.
9. Verifying selected products and quantities.
10. Checkout with valid information.
11. Checkout validation when required information is missing.
12. Completing checkout and verifying order confirmation.
13. Logout and navigation back to the login page.

Note: Confirm the final test count and exact test names from the current test files before presenting them as completed test cases.

## 6. Automation Testing Approach
The project uses Selenium WebDriver to interact with the website through a browser.

Pytest is used to organize and execute test cases. The Page Object Model (POM) approach separates page-specific elements and actions from the test scripts, making the automation framework easier to maintain.

## 7. Test Reports
The project generates test execution reports and stores test results in the reports directory. Screenshots can also be captured when tests fail.

## 8. GitHub Repository
Project repository:

https://github.com/meghana-manjunath75/E-commerce-Automation-Testing

## 9. Expected Outcome
The project demonstrates how automation testing can be used to verify the important functionalities of an e-commerce application, identify failures, validate user workflows and produce test execution reports.

## 10. Conclusion
This mini-project provides practical experience in software test automation using Python, Selenium and Pytest. It demonstrates the importance of systematic testing in ensuring the reliability and functionality of an e-commerce application.