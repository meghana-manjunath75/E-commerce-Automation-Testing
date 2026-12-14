"""Reusable Morrow Market assertions for independent tests and the continuous demo."""

import uuid

from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from pages.product_page import ProductPage
from pages.registration_page import RegistrationPage


def _timeout(test_data: dict) -> int:
    return int(test_data["browser"]["explicit_wait_seconds"])


def _inventory(driver, test_data: dict) -> InventoryPage:
    page = InventoryPage(driver, _timeout(test_data))
    if "/inventory.html" not in driver.current_url:
        page.open_shop_all()
    return page


def _add_if_missing(inventory: InventoryPage, product_name: str) -> None:
    if not inventory.is_product_in_cart(product_name):
        inventory.add_product_to_cart(product_name)


def _open_checkout(driver, test_data: dict) -> CheckoutPage:
    if "checkout-step-one.html" not in driver.current_url:
        inventory = _inventory(driver, test_data)
        _add_if_missing(inventory, test_data["products"]["primary_product"])
        if "cart.html" not in driver.current_url:
            inventory.open_cart()
        CartPage(driver, _timeout(test_data)).proceed_to_checkout()
    return CheckoutPage(driver, _timeout(test_data))


def tc01_valid_login(
    driver,
    test_data: dict,
    from_homepage: bool = False,
    credentials: dict | None = None,
) -> None:
    credentials = credentials or test_data["credentials"]["valid"]
    login = LoginPage(driver, _timeout(test_data))
    if from_homepage:
        login.open_from_homepage()
    login.login(credentials["username"], credentials["password"])
    inventory = InventoryPage(driver, _timeout(test_data))
    inventory.wait.until(
        lambda web_driver: test_data["expected"]["inventory_url_fragment"]
        in web_driver.current_url
    )
    assert test_data["expected"]["inventory_url_fragment"] in inventory.get_current_url()
    assert inventory.get_heading() == test_data["expected"]["products_heading"]


def tc02_invalid_login(driver, test_data: dict) -> None:
    login = LoginPage(driver, _timeout(test_data))
    credentials = test_data["credentials"]["invalid"]
    login.login(credentials["username"], credentials["password"])
    assert test_data["expected"]["login_error_invalid"] in login.get_error_message()


def tc03_empty_login(driver, test_data: dict) -> None:
    login = LoginPage(driver, _timeout(test_data))
    login.click_login()
    assert test_data["expected"]["login_error_empty"] in login.get_error_message()


def create_registration_account(driver, test_data: dict) -> dict[str, str]:
    """Create a unique account from external registration data and verify success."""
    data = test_data["registration"]
    email = (
        f"{data['email_prefix']}.{uuid.uuid4().hex[:12]}@"
        f"{data['email_domain']}"
    )
    credentials = {
        "name": data["name"],
        "username": email,
        "password": data["password"],
        "confirm_password": data["confirm_password"],
    }
    page = RegistrationPage(driver, _timeout(test_data))
    page.open(test_data["base_url"])
    assert page.required_fields_are_enforced(), "Registration form must reject empty required fields."
    page.register(
        credentials["name"],
        credentials["username"],
        credentials["password"],
        credentials["confirm_password"],
    )
    assert (
        test_data["expected"]["registration_success_contains"]
        in page.get_success_message()
    )
    driver._registered_demo_account = credentials
    return credentials


def tc12_logout(driver, test_data: dict) -> None:
    inventory = _inventory(driver, test_data)
    inventory.logout()
    inventory.wait.until(
        lambda web_driver: test_data["expected"]["login_url_fragment"]
        in web_driver.current_url
    )
    assert LoginPage(driver, _timeout(test_data)).is_login_button_displayed()


def tc04_browse_catalogue(driver, test_data: dict) -> None:
    tc03_browse_catalogue(driver, test_data)


def tc05_sort_products(driver, test_data: dict) -> None:
    inventory = InventoryPage(driver, _timeout(test_data))
    inventory.sort_by_visible_text(
        test_data["products"]["sort_options"]["price_low_to_high"]
    )
    prices = inventory.get_product_prices()
    assert prices and prices == sorted(prices)
    inventory.open_shop_all()


def tc06_add_product(driver, test_data: dict) -> None:
    inventory = _inventory(driver, test_data)
    assert inventory.get_cart_badge_count() == 0
    inventory.add_product_to_cart(test_data["products"]["primary_product"])
    assert inventory.get_cart_badge_count() == 1


def tc07_remove_product(driver, test_data: dict) -> None:
    product = test_data["products"]["primary_product"]
    inventory = _inventory(driver, test_data)
    inventory.add_product_to_cart(product)
    inventory.open_cart()
    cart = CartPage(driver, _timeout(test_data))
    cart.remove_product(product)
    assert cart.get_cart_items_with_quantities() == []
    assert cart.get_heading() == test_data["expected"]["cart_heading"]
    assert inventory.get_cart_badge_count() == 0


def tc08_verify_selected_products(driver, test_data: dict) -> None:
    tc08_add_multiple_products(driver, test_data)
    cart = CartPage(driver, _timeout(test_data))
    expected = {
        (test_data["products"]["primary_product"], "1"),
        (test_data["products"]["secondary_product"], "1"),
    }
    assert set(cart.get_cart_items_with_quantities()) == expected


def tc09_proceed_to_checkout(driver, test_data: dict) -> None:
    checkout = _open_checkout(driver, test_data)
    values = test_data["checkout"]["valid"]
    checkout.fill_customer_information(
        values["first_name"],
        values["last_name"],
        values["postal_code"],
        values["address"],
        values["city"],
        values["email"],
    )
    checkout.click_continue()
    checkout.wait.until(
        lambda web_driver: test_data["expected"]["checkout_step_two_url_fragment"]
        in web_driver.current_url
    )
    assert (
        test_data["expected"]["checkout_step_two_url_fragment"]
        in checkout.get_current_url()
    )
    assert checkout.get_heading() == test_data["expected"]["checkout_overview_heading"]


def tc10_checkout_validation(driver, test_data: dict) -> None:
    tc11_checkout_validation(driver, test_data)


def tc11_complete_checkout(driver, test_data: dict) -> None:
    tc12_complete_checkout(driver, test_data)


def tc13_new_user_registration(driver, test_data: dict) -> None:
    account = create_registration_account(driver, test_data)
    driver.get(test_data["base_url"])
    tc01_valid_login(
        driver,
        test_data,
        from_homepage=True,
        credentials=account,
    )


def tc03_browse_catalogue(driver, test_data: dict) -> None:
    inventory = InventoryPage(driver, _timeout(test_data))
    assert test_data["expected"]["inventory_url_fragment"] in inventory.get_current_url()
    assert inventory.get_heading() == test_data["expected"]["products_heading"]
    assert inventory.get_product_count() > 0


def tc04_search_products(driver, test_data: dict) -> None:
    inventory = InventoryPage(driver, _timeout(test_data))
    query = test_data["products"]["search_term"]
    inventory.search_products(query)
    names = inventory.get_product_names()
    assert test_data["products"]["primary_product"] in names
    assert all(query.casefold() in name.casefold() for name in names)
    inventory.open_shop_all()


def tc05_filter_and_sort_products(driver, test_data: dict) -> None:
    products = test_data["products"]
    inventory = InventoryPage(driver, _timeout(test_data))
    inventory.filter_and_sort(
        products["filter_category"],
        int(products["filter_max_price"]),
        products["sort_options"]["price_low_to_high"],
    )
    names = inventory.get_product_names()
    prices = inventory.get_product_prices()
    assert names == products["filtered_products"]
    assert all(price <= float(products["filter_max_price"]) for price in prices)
    assert prices == sorted(prices)
    inventory.open_shop_all()


def tc06_view_product_details(driver, test_data: dict) -> None:
    product_name = test_data["products"]["primary_product"]
    inventory = _inventory(driver, test_data)
    inventory.open_product_details(product_name)
    details = ProductPage(driver, _timeout(test_data))
    assert details.get_product_name() == product_name
    assert test_data["expected"]["product_description_contains"] in details.get_description().casefold()
    details.save_to_wishlist()
    assert details.is_saved_to_wishlist()
    details.save_to_wishlist()
    assert not details.is_saved_to_wishlist()
    inventory.open_shop_all()


def tc07_add_product(driver, test_data: dict) -> None:
    inventory = _inventory(driver, test_data)
    assert inventory.get_cart_badge_count() == 0
    inventory.add_product_to_cart(test_data["products"]["primary_product"])
    assert inventory.get_cart_badge_count() == 1


def tc08_add_multiple_products(driver, test_data: dict) -> None:
    products = test_data["products"]
    inventory = _inventory(driver, test_data)
    _add_if_missing(inventory, products["primary_product"])
    _add_if_missing(inventory, products["secondary_product"])
    assert inventory.get_cart_badge_count() == 2
    inventory.open_cart()
    items = CartPage(driver, _timeout(test_data)).get_cart_items_with_quantities()
    assert (products["primary_product"], "1") in items
    assert (products["secondary_product"], "1") in items


def tc09_update_quantity(driver, test_data: dict) -> None:
    products = test_data["products"]
    inventory = _inventory(driver, test_data)
    _add_if_missing(inventory, products["primary_product"])
    _add_if_missing(inventory, products["secondary_product"])
    if "cart.html" not in driver.current_url:
        inventory.open_cart()
    cart = CartPage(driver, _timeout(test_data))
    cart.increase_quantity(products["primary_product"])

    expected_subtotal = float(products["primary_price"]) * 2 + float(products["secondary_price"])
    shipping = test_data["shipping"]
    expected_shipping = (
        0.0
        if expected_subtotal >= float(shipping["free_over"])
        else float(shipping["standard_cost"])
    )
    assert cart.get_quantity(products["primary_product"]) == 2
    assert cart.get_subtotal() == expected_subtotal
    assert cart.get_shipping() == expected_shipping
    assert cart.get_total() == expected_subtotal + expected_shipping


def tc10_remove_products(driver, test_data: dict) -> None:
    products = test_data["products"]
    inventory = _inventory(driver, test_data)
    _add_if_missing(inventory, products["primary_product"])
    _add_if_missing(inventory, products["secondary_product"])
    if "cart.html" not in driver.current_url:
        inventory.open_cart()
    cart = CartPage(driver, _timeout(test_data))
    cart.remove_product(products["primary_product"])
    cart.remove_product(products["secondary_product"])
    assert cart.get_cart_items_with_quantities() == []
    assert inventory.get_cart_badge_count() == 0


def tc11_checkout_validation(driver, test_data: dict) -> None:
    checkout = _open_checkout(driver, test_data)
    values = test_data["checkout"]["missing_first_name"]
    checkout.fill_customer_information(
        values["first_name"],
        values["last_name"],
        values["postal_code"],
        values["address"],
        values["city"],
        values["email"],
    )
    checkout.click_continue()
    assert test_data["expected"]["checkout_error_first_name"] in checkout.get_error_message()


def tc12_complete_checkout(driver, test_data: dict) -> None:
    checkout = tc12_checkout_review(driver, test_data)
    complete_checkout_from_overview(checkout, test_data)


def tc12_checkout_review(driver, test_data: dict) -> CheckoutPage:
    checkout = (
        CheckoutPage(driver, _timeout(test_data))
        if test_data["expected"]["checkout_step_one_url_fragment"] in driver.current_url
        else _open_checkout(driver, test_data)
    )
    values = test_data["checkout"]["valid"]
    checkout.fill_customer_information(
        values["first_name"],
        values["last_name"],
        values["postal_code"],
        values["address"],
        values["city"],
        values["email"],
    )
    checkout.click_continue()
    checkout.wait.until(
        lambda web_driver: test_data["expected"]["checkout_step_two_url_fragment"]
        in web_driver.current_url
    )
    assert test_data["expected"]["checkout_step_two_url_fragment"] in checkout.get_current_url()
    assert checkout.get_heading() == test_data["expected"]["checkout_overview_heading"]
    return checkout


def complete_checkout_from_overview(checkout: CheckoutPage, test_data: dict) -> None:
    checkout.click_finish()
    expected = test_data["expected"]
    checkout.wait.until(
        lambda web_driver: expected["checkout_complete_url_fragment"]
        in web_driver.current_url
    )
    assert expected["checkout_complete_url_fragment"] in checkout.get_current_url()
    assert checkout.get_order_confirmation_heading() == expected["order_complete_heading"]
    assert expected["order_complete_message"] in checkout.get_order_confirmation_message()


def demo_remove_secondary_and_verify_totals(driver, test_data: dict) -> None:
    products = test_data["products"]
    inventory = _inventory(driver, test_data)
    if "cart.html" not in driver.current_url:
        inventory.open_cart()
    cart = CartPage(driver, _timeout(test_data))
    cart.remove_product(products["secondary_product"])
    expected_subtotal = float(products["primary_price"]) * 2
    assert cart.get_cart_items_with_quantities() == [
        (products["primary_product"], "2")
    ]
    assert cart.get_subtotal() == expected_subtotal
    assert cart.get_shipping() == 0
    assert cart.get_total() == expected_subtotal
