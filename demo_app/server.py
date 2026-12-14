"""Local, browser-testable demo storefront."""

from __future__ import annotations

from dataclasses import dataclass, field
from html import escape
from pathlib import Path
from secrets import token_urlsafe
from urllib.parse import parse_qs, quote

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Morrow Market Demo Store")
app.mount("/static", StaticFiles(directory=Path(__file__).resolve().parent / "static"), name="static")


@dataclass
class StoreSession:
    username: str | None = None
    cart: dict[str, int] = field(default_factory=dict)
    wishlist: set[str] = field(default_factory=set)
    coupon: str | None = None
    coupon_error: str = ""
    remember: bool = False
    checkout: dict[str, str] | None = None
    order_complete: bool = False


PRODUCTS = [
    {
        "slug": "aster-everyday-backpack",
        "name": "Aster Everyday Backpack",
        "category": "Bags",
        "price": 68.00,
        "old_price": 88.00,
        "rating": "4.9",
        "reviews": 128,
        "badge": "BESTSELLER",
        "color": "sand",
        "image": "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?auto=format&fit=crop&w=960&q=85",
        "description": "A considered everyday carryall with a padded laptop sleeve, weather-resistant canvas and easy-access pockets.",
    },
    {
        "slug": "orbit-insulated-bottle",
        "name": "Orbit Insulated Bottle",
        "category": "Accessories",
        "price": 32.00,
        "old_price": 40.00,
        "rating": "4.8",
        "reviews": 86,
        "badge": "LOW-IMPACT",
        "color": "blue",
        "image": "https://images.unsplash.com/photo-1602143407151-7111542de6e8?auto=format&fit=crop&w=960&q=85",
        "description": "A double-wall stainless steel bottle that keeps drinks cold for 24 hours and fits neatly in your everyday bag.",
    },
    {
        "slug": "solace-table-lamp",
        "name": "Solace Table Lamp",
        "category": "Home",
        "price": 74.00,
        "old_price": 92.00,
        "rating": "4.7",
        "reviews": 54,
        "badge": "NEW",
        "color": "clay",
        "image": "https://images.unsplash.com/photo-1507473885765-e6ed057f782c?auto=format&fit=crop&w=960&q=85",
        "description": "Warm ambient light and a sculptural silhouette bring a little calm to your desk, bedside or reading corner.",
    },
    {
        "slug": "echo-wireless-earbuds",
        "name": "Echo Wireless Earbuds",
        "category": "Audio",
        "price": 89.00,
        "old_price": 119.00,
        "rating": "4.8",
        "reviews": 203,
        "badge": "−25%",
        "color": "lilac",
        "image": "https://images.unsplash.com/photo-1606220945770-b5b6c2c55bf1?auto=format&fit=crop&w=960&q=85",
        "description": "Clear, balanced sound with a pocket-sized charging case and comfortable all-day fit.",
    },
    {
        "slug": "field-canvas-tote",
        "name": "Field Canvas Tote",
        "category": "Bags",
        "price": 42.00,
        "old_price": 52.00,
        "rating": "4.6",
        "reviews": 71,
        "badge": "",
        "color": "green",
        "image": "https://images.unsplash.com/photo-1590874103328-eac38a683ce7?auto=format&fit=crop&w=960&q=85",
        "description": "An easy, sturdy canvas tote with a roomy interior and reinforced handles for market days and commutes.",
    },
    {
        "slug": "studio-runner-sneakers",
        "name": "Studio Runner Sneakers",
        "category": "Apparel",
        "price": 96.00,
        "old_price": 120.00,
        "rating": "4.9",
        "reviews": 146,
        "badge": "POPULAR",
        "color": "coral",
        "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=960&q=85",
        "description": "A cushioned, lightweight everyday sneaker designed to move comfortably from morning errands to evening plans.",
    },
    {
        "slug": "arc-slim-watch",
        "name": "Arc Slim Watch",
        "category": "Accessories",
        "price": 112.00,
        "old_price": 140.00,
        "rating": "4.7",
        "reviews": 93,
        "badge": "",
        "color": "cream",
        "image": "https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=960&q=85",
        "description": "A minimal dial, brushed metal case and soft strap make this a versatile piece for every day.",
    },
    {
        "slug": "sunrise-sunglasses",
        "name": "Sunrise Sunglasses",
        "category": "Accessories",
        "price": 54.00,
        "old_price": 68.00,
        "rating": "4.8",
        "reviews": 62,
        "badge": "JUST IN",
        "color": "rose",
        "image": "https://images.unsplash.com/photo-1511499767150-a48a237f0083?auto=format&fit=crop&w=960&q=85",
        "description": "Lightweight acetate frames with UV400 lenses and a timeless shape for bright days out.",
    },
]
PRODUCT_BY_SLUG = {product["slug"]: product for product in PRODUCTS}
USERS = {"standard_user": "secret_sauce"}
REGISTERED_USERS: dict[str, dict[str, str]] = {}
REGISTERED_EMAILS: set[str] = set()
SESSIONS: dict[str, StoreSession] = {}
CATEGORIES = sorted({product["category"] for product in PRODUCTS})
NEWSLETTER_EMAILS: set[str] = set()


def _session(request: Request) -> tuple[str, StoreSession]:
    session_id = request.cookies.get("demo_session", "")
    if session_id not in SESSIONS:
        session_id = token_urlsafe(24)
        SESSIONS[session_id] = StoreSession()
    return session_id, SESSIONS[session_id]


def _response(
    request: Request,
    body: str,
    status_code: int = 200,
    session_id: str | None = None,
) -> HTMLResponse:
    current_id = session_id or _session(request)[0]
    response = HTMLResponse(body, status_code=status_code)
    session = SESSIONS.get(current_id)
    response.set_cookie(
        "demo_session",
        current_id,
        httponly=True,
        samesite="lax",
        max_age=60 * 60 * 24 * 30 if session and session.remember else None,
    )
    return response


def _redirect(request: Request, location: str, session_id: str | None = None) -> RedirectResponse:
    current_id = session_id or _session(request)[0]
    response = RedirectResponse(location, status_code=303)
    session = SESSIONS.get(current_id)
    response.set_cookie(
        "demo_session",
        current_id,
        httponly=True,
        samesite="lax",
        max_age=60 * 60 * 24 * 30 if session and session.remember else None,
    )
    return response


async def _form_values(request: Request) -> dict[str, str]:
    body = (await request.body()).decode("utf-8")
    return {key: values[0] for key, values in parse_qs(body, keep_blank_values=True).items()}


def _money(amount: float) -> str:
    return f"${amount:,.2f}"


def _cart_count(session: StoreSession) -> int:
    return sum(session.cart.values())


def _cart_subtotal(session: StoreSession) -> float:
    return sum(PRODUCT_BY_SLUG[slug]["price"] * quantity for slug, quantity in session.cart.items())


def _discount(session: StoreSession) -> float:
    return round(_cart_subtotal(session) * 0.1, 2) if session.coupon == "FIRST10" else 0


def _safe(value: object) -> str:
    return escape(str(value), quote=True)


def _shell(title: str, content: str, session: StoreSession, active: str = "shop") -> str:
    count = _cart_count(session)
    cart_badge = (
        f'<span class="cart-count" data-test="shopping-cart-badge">{count}</span>'
        if count
        else ""
    )
    user_label = _safe(session.username) if session.username else "Sign in"
    categories = "".join(
        f'<a href="/inventory.html?category={_safe(category)}">{_safe(category)}</a>'
        for category in CATEGORIES
    )
    menu = ""
    if session.username:
        menu = (
            '<button class="menu-toggle" id="react-burger-menu-btn" type="button" '
            'aria-label="Open account menu" aria-expanded="false">☰</button>'
            '<div class="account-menu" id="account-menu" hidden>'
            '<a href="/profile.html">My account</a><a href="/wishlist.html">Saved items</a>'
            '<a href="/logout" id="logout_sidebar_link">Sign out</a></div>'
        )
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta name="theme-color" content="#f6f4ef" />
  <title>{_safe(title)}</title>
  <link rel="preconnect" href="https://images.unsplash.com" />
  <link rel="stylesheet" href="/static/styles.css" />
  <script src="/static/app.js" defer></script>
</head>
<body>
  <div class="announcement">A little something for your first order: <strong>10% off with FIRST10</strong></div>
  <header class="site-header">
    <div class="header-main">
      <a class="brand" href="/" aria-label="Morrow Market home"><span class="brand-mark">m</span><span>MORROW<span class="brand-light"> MARKET</span></span></a>
      <form class="search-form" action="/inventory.html" method="get" role="search">
        <label class="sr-only" for="site-search">Search products</label>
        <input id="site-search" name="q" type="search" placeholder="Find something lovely..." />
        <button type="submit" aria-label="Search products">⌕</button>
      </form>
      <div class="header-actions">
        <a class="account-link" href="/{'profile.html' if session.username else 'login'}" aria-label="Account: {user_label}"><span class="action-icon" aria-hidden="true">♙</span><span>{user_label}</span></a>
        <a class="icon-link" href="/wishlist.html" aria-label="Wishlist"><span class="action-icon" aria-hidden="true">♡</span></a>
        <a class="icon-link cart-link" href="/cart.html" data-test="shopping-cart-link" aria-label="Shopping bag">{cart_badge}<span class="action-icon" aria-hidden="true">♧</span></a>
        {menu}
      </div>
    </div>
    <nav class="category-nav" aria-label="Shop categories">
      <a class="{'selected' if active == 'shop' else ''}" href="/inventory.html">Shop all</a>
      {categories}
      <a class="nav-sale" href="/inventory.html?max_price=75">Under $75</a>
    </nav>
  </header>
  <main>{content}</main>
  <footer class="site-footer">
    <div class="footer-brand"><a class="brand" href="/"><span class="brand-mark">m</span><span>MORROW<span class="brand-light"> MARKET</span></span></a><p>Thoughtful finds for the everyday.</p></div>
    <div><strong>Here to help</strong><a href="/faq">Shipping & returns</a><a href="/faq">Contact our team</a></div>
    <div><strong>Good things, occasionally</strong><p>Join our notes on new arrivals and slower living.</p><form class="newsletter" action="/subscribe" method="post"><label class="sr-only" for="newsletter-email">Email address</label><input id="newsletter-email" name="email" type="email" placeholder="Your email address" required /><button type="submit">Join</button></form></div>
  </footer>
</body>
</html>"""


def _login_page(error: str = "", username: str = "", next_path: str = "/inventory.html") -> str:
    alert = f'<div class="form-alert" role="alert" data-test="error">{_safe(error)}</div>' if error else ""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8" /><meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Morrow Market | Sign in</title><link rel="stylesheet" href="/static/styles.css" /><script src="/static/app.js" defer></script></head>
<body class="auth-page"><main class="auth-layout">
  <section class="auth-story"><a class="brand brand-inverse" href="/" aria-label="Morrow Market home"><span class="brand-mark">m</span><span>MORROW<span class="brand-light"> MARKET</span></span></a>
    <div class="story-copy"><p class="eyebrow">A MORE THOUGHTFUL EVERYDAY</p><h1>Good things,<br /><em>well chosen.</em></h1><p>Useful, beautiful pieces for the small rituals that make a day feel like yours.</p><a class="text-link light-link" href="/inventory.html">Explore the collection <span>↗</span></a></div>
    <div class="story-caption"><span>01 / THE EVERYDAY EDIT</span><span>Made to be kept.</span></div>
  </section>
  <section class="auth-panel"><div class="auth-card">
    <a class="back-link" href="/">← Back to the store</a><p class="eyebrow">WELCOME BACK</p><h2>Sign in to Morrow</h2><p class="auth-intro">Pick up where you left off.</p>{alert}
    <form method="post" action="/login" class="auth-form"><input type="hidden" name="next" value="{_safe(next_path)}" />
      <label for="user-name">Email or username</label><input id="user-name" name="username" type="text" value="{_safe(username)}" placeholder="you@example.com" autocomplete="username" aria-label="Email or username" />
      <div class="label-row"><label for="password">Password</label><a href="/forgot-password">Forgot password?</a></div>
      <div class="password-field"><input id="password" name="password" type="password" placeholder="Enter your password" autocomplete="current-password" aria-label="Password" /><button type="button" class="password-toggle" data-password-toggle="password" aria-label="Show password">Show</button></div>
      <label class="remember-row"><input type="checkbox" name="remember" value="yes" /> <span>Remember me</span></label>
      <button class="button button-dark button-wide" id="login-button" type="submit">Sign in <span aria-hidden="true">→</span></button>
    </form>
    <p class="auth-switch">New to Morrow? <a href="/register">Create an account</a></p>
    <div class="demo-hint"><strong>Demo account</strong><span>standard_user &nbsp;·&nbsp; secret_sauce</span></div>
  </div></section>
</main></body></html>"""


def _register_page(
    error_message: str = "",
    success_message: str = "",
    name: str = "",
    email: str = "",
) -> str:
    message = ""
    if error_message:
        message = f'<div class="form-alert" role="alert" data-test="error">{_safe(error_message)}</div>'
    elif success_message:
        message = f'<div class="form-success" role="status" data-test="success-message">{_safe(success_message)}</div>'
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8" /><meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Morrow Market | Create account</title><link rel="stylesheet" href="/static/styles.css" /><script src="/static/app.js" defer></script></head>
<body class="auth-page"><main class="auth-layout">
  <section class="auth-story"><a class="brand brand-inverse" href="/" aria-label="Morrow Market home"><span class="brand-mark">m</span><span>MORROW<span class="brand-light"> MARKET</span></span></a>
    <div class="story-copy"><p class="eyebrow">A GOOD PLACE TO BEGIN</p><h1>Make room for<br /><em>the good stuff.</em></h1><p>Create an account to save your favourites and make checkout a little easier.</p><a class="text-link light-link" href="/inventory.html">Browse the collection <span>↗</span></a></div>
    <div class="story-caption"><span>MADE FOR REAL LIFE</span><span>Thoughtful by nature.</span></div>
  </section>
  <section class="auth-panel"><div class="auth-card">
    <a class="back-link" href="/">← Back to the store</a><p class="eyebrow">JOIN OUR COMMUNITY</p><h2>Create your account</h2><p class="auth-intro">A few details and you're all set.</p>{message}
    <form method="post" action="/register" class="auth-form">
      <label for="name">Full name</label><input id="name" name="name" type="text" value="{_safe(name)}" placeholder="Your name" autocomplete="name" required />
      <label for="email">Email address</label><input id="email" name="email" type="email" value="{_safe(email)}" placeholder="you@example.com" autocomplete="email" required />
      <label for="register-password">Password</label><div class="password-field"><input id="register-password" name="password" type="password" placeholder="At least 8 characters" autocomplete="new-password" required /><button type="button" class="password-toggle" data-password-toggle="register-password" aria-label="Show password">Show</button></div>
      <label for="confirm_password">Confirm password</label><input id="confirm_password" name="confirm_password" type="password" placeholder="Enter your password again" autocomplete="new-password" required />
      <button class="button button-dark button-wide" type="submit">Create account <span aria-hidden="true">→</span></button>
    </form>
    <p class="auth-switch">Already have an account? <a href="/login">Sign in</a></p>
  </div></section>
</main></body></html>"""


def _product_card(product: dict, session: StoreSession) -> str:
    slug = product["slug"]
    in_cart = slug in session.cart
    saved = slug in session.wishlist
    badge = f'<span class="product-badge">{_safe(product["badge"])}</span>' if product["badge"] else ""
    action = "remove" if in_cart else "add"
    action_label = "Remove from bag" if in_cart else "Add to bag"
    heart = "♥" if saved else "♡"
    old_price = f'<del>{_money(product["old_price"])}</del>' if product["old_price"] else ""
    return f"""<article class="product-card" data-test="inventory-item">
      <div class="product-image image-{_safe(product["color"])}">
        <a href="/product/{_safe(slug)}" tabindex="-1"><img src="{_safe(product["image"])}" alt="{_safe(product["name"])}" loading="lazy" /></a>{badge}
        <form method="post" action="/wishlist/{_safe(slug)}" class="wishlist-form"><input type="hidden" name="next" value="/inventory.html" /><button type="submit" aria-label="{'Remove from' if saved else 'Add to'} wishlist: {_safe(product['name'])}" aria-pressed="{'true' if saved else 'false'}">{heart}</button></form>
      </div>
      <div class="product-info"><p class="product-category">{_safe(product["category"])}</p><a class="product-name" data-test="inventory-item-name" href="/product/{_safe(slug)}">{_safe(product["name"])}</a>
        <div class="product-rating"><span aria-label="Rated {product['rating']} out of 5">★★★★★</span> <small>{_safe(product["rating"])} ({product["reviews"]})</small></div>
        <div class="product-price"><strong data-test="inventory-item-price">{_money(product["price"])}</strong>{old_price}</div>
        <form method="post" action="/cart/{action}/{_safe(slug)}" class="add-form"><input type="hidden" name="next" value="/inventory.html" /><button class="button button-outline button-wide" type="submit" data-test="{action}-{'to-cart-' if not in_cart else ''}{_safe(slug)}">{action_label}</button></form>
      </div>
    </article>"""


def _product_grid(products: list[dict], session: StoreSession) -> str:
    if not products:
        return '<div class="empty-state"><span class="empty-symbol">⌕</span><h2>No matches just yet</h2><p>Try a different search or browse all of our finds.</p><a class="button button-dark" href="/inventory.html">Shop all</a></div>'
    return '<div class="product-grid">' + "".join(_product_card(product, session) for product in products) + "</div>"


def _login_redirect(request: Request) -> RedirectResponse:
    return _redirect(request, f"/login?next={quote(request.url.path, safe='/')}")


def _require_login(request: Request, session: StoreSession) -> RedirectResponse | None:
    return None if session.username else _login_redirect(request)


def _sort_products(products: list[dict], sort: str) -> list[dict]:
    if sort == "price-low-high":
        return sorted(products, key=lambda product: product["price"])
    if sort == "price-high-low":
        return sorted(products, key=lambda product: product["price"], reverse=True)
    if sort == "name-z-a":
        return sorted(products, key=lambda product: product["name"].casefold(), reverse=True)
    return sorted(products, key=lambda product: product["name"].casefold())


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    _, session = _session(request)
    featured = [PRODUCT_BY_SLUG[slug] for slug in (
        "aster-everyday-backpack", "solace-table-lamp", "echo-wireless-earbuds", "orbit-insulated-bottle"
    )]
    content = f"""<section class="hero">
      <div class="hero-copy"><p class="eyebrow">THE EVERYDAY EDIT · SPRING / SUMMER</p><h1>Find your new<br /><em>favourite thing.</em></h1><p>Thoughtful pieces for the everyday. Designed to be used, loved and kept close.</p><a class="button button-light" href="/inventory.html">Shop the collection <span>→</span></a><div class="hero-note"><span>01</span><span>Good design. Better everyday.</span></div></div>
      <div class="hero-art" role="img" aria-label="A curated collection of everyday essentials"><span class="hero-sticker">OBJECTS<br />WITH INTENTION</span></div>
    </section>
    <section class="benefit-row"><div><span>✳</span><p><strong>Considered quality</strong><small>Pieces made to last</small></p></div><div><span>↗</span><p><strong>Complimentary delivery</strong><small>On orders over $75</small></p></div><div><span>♡</span><p><strong>Easy, thoughtful returns</strong><small>30 days to decide</small></p></div></section>
    <section class="section-block"><div class="section-heading"><div><p class="eyebrow">A FEW GOOD PLACES TO START</p><h2>Shop by mood</h2></div><a class="text-link" href="/inventory.html">All categories <span>→</span></a></div><div class="category-cards">{''.join(f'<a href="/inventory.html?category={_safe(category)}" class="category-tile tile-{index % 4}"><span>0{index + 1} / COLLECTION</span><strong>{_safe(category)}</strong><span class="category-arrow">↗</span></a>' for index, category in enumerate(CATEGORIES))}</div></section>
    <section class="section-block featured-section"><div class="section-heading"><div><p class="eyebrow">MADE FOR YOUR EVERYDAY</p><h2>Good things, lately</h2><p class="section-subtitle">A few of the pieces our community keeps coming back to.</p></div><a class="text-link" href="/inventory.html">Shop all <span>→</span></a></div>{_product_grid(featured, session)}</section>
    <section class="editorial"><div class="editorial-image"></div><div class="editorial-copy"><p class="eyebrow">LESS, BUT LOVELIER</p><h2>Keep what<br /><em>feels right.</em></h2><p>We look for the well-made, the useful and the quietly delightful. Things that earn their place and make the ordinary feel a little more considered.</p><a class="text-link" href="/inventory.html">Meet the collection <span>→</span></a></div></section>"""
    return _response(request, _shell("Morrow Market | Thoughtful everyday finds", content, session))


@app.get("/login", response_class=HTMLResponse)
def get_login(request: Request):
    session_id, session = _session(request)
    if session.username:
        return _redirect(request, "/inventory.html", session_id)
    next_path = request.query_params.get("next", "/inventory.html")
    return _response(request, _login_page(next_path=next_path), session_id=session_id)


@app.post("/login", response_class=HTMLResponse)
async def post_login(request: Request):
    values = await _form_values(request)
    session_id, session = _session(request)
    username = values.get("username", "").strip()
    password = values.get("password", "")
    error = ""
    if not username:
        error = "Username is required"
    elif not password:
        error = "Password is required"
    else:
        registered = REGISTERED_USERS.get(username.casefold())
        valid = USERS.get(username) == password or bool(
            registered and registered["password"] == password
        )
        if valid:
            session.username = username
            session.remember = values.get("remember") == "yes"
            next_path = values.get("next", "/inventory.html")
            if not next_path.startswith("/") or next_path.startswith("//"):
                next_path = "/inventory.html"
            return _redirect(request, next_path, session_id)
        error = "Username and password do not match any user in this service"
    return _response(request, _login_page(error, username), 401, session_id)


@app.get("/register", response_class=HTMLResponse)
def get_register(request: Request):
    session_id, _ = _session(request)
    return _response(request, _register_page(), session_id=session_id)


@app.post("/register", response_class=HTMLResponse)
async def post_register(request: Request):
    values = await _form_values(request)
    session_id, _ = _session(request)
    name = values.get("name", "").strip()
    email = values.get("email", "").strip()
    password = values.get("password", "")
    confirm_password = values.get("confirm_password", "")
    clean_email = email.casefold()
    if not name or not clean_email or not password:
        body = _register_page("All fields are required.", name=name, email=email)
        return _response(request, body, 400, session_id)
    if len(password) < 8:
        body = _register_page("Use at least 8 characters for your password.", name=name, email=email)
        return _response(request, body, 400, session_id)
    if password != confirm_password:
        body = _register_page("Passwords do not match.", name=name, email=email)
        return _response(request, body, 400, session_id)
    if clean_email in REGISTERED_EMAILS:
        body = _register_page(
            f"An account with email '{email}' is already registered. Duplicate registration is not allowed.",
            name=name,
            email=email,
        )
        return _response(request, body, 409, session_id)
    REGISTERED_EMAILS.add(clean_email)
    REGISTERED_USERS[clean_email] = {"name": name, "password": password}
    body = _register_page(success_message=f"Registration successful for {email}! Welcome, {name}.")
    return _response(request, body, 200, session_id)


@app.get("/logout")
def logout(request: Request):
    session_id, session = _session(request)
    session.username = None
    session.cart.clear()
    session.wishlist.clear()
    session.coupon = None
    session.coupon_error = ""
    session.remember = False
    return _redirect(request, "/login", session_id)


@app.get("/inventory.html", response_class=HTMLResponse)
def inventory(
    request: Request,
    q: str = "",
    category: str = "All",
    sort: str = "name-a-z",
    max_price: float | None = None,
):
    _, session = _session(request)
    products = PRODUCTS[:]
    if q.strip():
        term = q.strip().casefold()
        products = [item for item in products if term in item["name"].casefold() or term in item["description"].casefold()]
    if category != "All":
        products = [item for item in products if item["category"] == category]
    if max_price is not None:
        products = [item for item in products if item["price"] <= max_price]
    products = _sort_products(products, sort)
    options = [
        ("name-a-z", "Name: A to Z"),
        ("name-z-a", "Name: Z to A"),
        ("price-low-high", "Price: Low to High"),
        ("price-high-low", "Price: High to Low"),
    ]
    option_html = "".join(
        f'<option value="{value}" {"selected" if sort == value else ""}>{label}</option>'
        for value, label in options
    )
    category_options = '<option value="All">All categories</option>' + "".join(
        f'<option value="{_safe(item)}" {"selected" if category == item else ""}>{_safe(item)}</option>'
        for item in CATEGORIES
    )
    content = f"""<section class="page-intro"><div><p class="eyebrow">THE MORROW COLLECTION</p><h1 data-test="title">Products</h1><p>Everyday objects, thoughtfully chosen.</p></div><p class="collection-count">{len(products)} considered finds</p></section>
    <section class="catalog-layout"><aside class="filter-panel"><p class="eyebrow">REFINE YOUR VIEW</p><form action="/inventory.html" method="get" class="filter-form"><label for="category-filter">Category</label><select id="category-filter" name="category" data-test="category-filter">{category_options}</select><label for="price-filter">Maximum price</label><select id="price-filter" name="max_price" data-test="price-filter"><option value="">Any price</option><option value="50" {"selected" if max_price == 50 else ""}>Under $50</option><option value="75" {"selected" if max_price == 75 else ""}>Under $75</option><option value="100" {"selected" if max_price == 100 else ""}>Under $100</option></select><input type="hidden" name="q" value="{_safe(q)}" /><label for="product-sort">Sort by</label><select id="product-sort" name="sort" data-test="product-sort-container">{option_html}</select><button class="button button-outline button-wide" type="submit">Apply filters</button><a class="clear-filters" href="/inventory.html">Clear filters</a></form></aside>
    <div class="catalog-results"><div class="catalog-toolbar"><span>{len(products)} pieces to explore</span><span class="sort-hint">Free shipping over $75</span></div>{_product_grid(products, session)}</div></section>"""
    return _response(request, _shell("Shop all | Morrow Market", content, session))


@app.get("/product/{slug}", response_class=HTMLResponse)
def product_detail(request: Request, slug: str):
    _, session = _session(request)
    product = PRODUCT_BY_SLUG.get(slug)
    if not product:
        return _response(request, _shell("Find | Morrow Market", "<section class='empty-state'><h1>We couldn't find that piece.</h1><a class='button button-dark' href='/inventory.html'>Shop all</a></section>", session), 404)
    saved = slug in session.wishlist
    action = "remove" if slug in session.cart else "add"
    content = f"""<nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><a href="/inventory.html">Shop all</a><span>/</span><span>{_safe(product['name'])}</span></nav>
    <section class="product-detail"><div class="detail-image image-{_safe(product['color'])}"><img src="{_safe(product['image'])}" alt="{_safe(product['name'])}" /></div><div class="detail-copy"><p class="eyebrow">{_safe(product['category']).upper()} · MORROW EDIT</p><h1 data-test="product-title">{_safe(product['name'])}</h1><div class="product-rating"><span>★★★★★</span><small>{_safe(product['rating'])} · {product['reviews']} reviews</small></div><p class="detail-price" data-test="product-price">{_money(product['price'])} <del>{_money(product['old_price'])}</del></p><p class="detail-description" data-test="product-description">{_safe(product['description'])}</p><p class="stock-note"><span>●</span> In stock · ready to make its way to you</p><form method="post" action="/cart/{action}/{_safe(slug)}" class="detail-buy"><label for="quantity">Quantity</label><input id="quantity" name="quantity" type="number" min="1" max="10" value="1" /><input type="hidden" name="next" value="/product/{_safe(slug)}" /><button class="button button-dark" type="submit" data-test="product-add-to-cart">{'Remove from bag' if action == 'remove' else 'Add to bag'}</button><a class="button button-outline" href="/cart.html">View bag</a></form><form method="post" action="/wishlist/{_safe(slug)}"><input type="hidden" name="next" value="/product/{_safe(slug)}" /><button class="text-link" type="submit" data-test="wishlist-toggle" aria-pressed="{'true' if saved else 'false'}">{'♥ Saved to wishlist' if saved else '♡ Save to wishlist'}</button></form><div class="detail-perks"><p>✓ Complimentary delivery on orders over $75</p><p>✓ Thoughtful returns within 30 days</p></div><details><summary>Product details</summary><p>Designed for real life, made with considered materials and packed with care.</p></details></div></section>"""
    return _response(request, _shell(f"{product['name']} | Morrow Market", content, session))


@app.post("/cart/add/{slug}")
async def add_to_cart(request: Request, slug: str):
    session_id, session = _session(request)
    product = PRODUCT_BY_SLUG.get(slug)
    if product:
        values = await _form_values(request)
        try:
            quantity = max(1, min(10, int(values.get("quantity", "1"))))
        except ValueError:
            quantity = 1
        session.cart[slug] = session.cart.get(slug, 0) + quantity
        return _redirect(request, values.get("next", "/inventory.html"), session_id)
    return _redirect(request, "/inventory.html", session_id)


@app.post("/cart/remove/{slug}")
async def remove_from_cart(request: Request, slug: str):
    session_id, session = _session(request)
    values = await _form_values(request)
    session.cart.pop(slug, None)
    return _redirect(request, values.get("next", "/cart.html"), session_id)


@app.post("/cart/quantity/{slug}/{delta}")
async def update_cart_quantity(request: Request, slug: str, delta: int):
    session_id, session = _session(request)
    quantity = session.cart.get(slug, 0) + delta
    if quantity <= 0:
        session.cart.pop(slug, None)
    elif quantity <= 10:
        session.cart[slug] = quantity
    return _redirect(request, "/cart.html", session_id)


@app.get("/cart.html", response_class=HTMLResponse)
def cart_page(request: Request):
    _, session = _session(request)
    if not session.cart:
        content = """<section class="page-intro"><div><p class="eyebrow">YOUR MORROW BAG</p><h1 data-test="title">Your Cart</h1></div></section>
        <section class="empty-cart"><span class="empty-symbol">♡</span><p class="eyebrow">NOTHING HERE, JUST YET</p><h2>Room for something good.</h2><p>Your bag is waiting for a few thoughtful finds.</p><a class="button button-dark" href="/inventory.html">Explore the collection <span>→</span></a></section>"""
    else:
        rows = []
        for slug, quantity in session.cart.items():
            product = PRODUCT_BY_SLUG[slug]
            rows.append(f"""<article class="cart-item" data-test="inventory-item">
              <a class="cart-image image-{_safe(product['color'])}" href="/product/{_safe(slug)}"><img src="{_safe(product['image'])}" alt="{_safe(product['name'])}" /></a>
              <div class="cart-item-copy"><p class="product-category">{_safe(product['category'])}</p><a class="product-name" data-test="inventory-item-name" href="/product/{_safe(slug)}">{_safe(product['name'])}</a><p class="cart-unit-price">{_money(product['price'])}</p>
                <div class="quantity-control"><span>Quantity</span><form method="post" action="/cart/quantity/{_safe(slug)}/-1"><button type="submit" data-test="decrease-quantity-{_safe(slug)}" aria-label="Decrease quantity of {_safe(product['name'])}">−</button></form><span data-test="item-quantity">{quantity}</span><form method="post" action="/cart/quantity/{_safe(slug)}/1"><button type="submit" data-test="increase-quantity-{_safe(slug)}" aria-label="Increase quantity of {_safe(product['name'])}">+</button></form></div>
                <form method="post" action="/cart/remove/{_safe(slug)}"><input type="hidden" name="next" value="/cart.html" /><button class="text-link remove-link" type="submit" data-test="remove-{_safe(slug)}">Remove</button></form>
              </div><strong class="cart-line-total">{_money(product['price'] * quantity)}</strong>
            </article>""")
        subtotal = _cart_subtotal(session)
        discount = _discount(session)
        shipping = 0 if subtotal >= 75 else 6.95
        content = f"""<section class="page-intro"><div><p class="eyebrow">YOUR MORROW BAG</p><h1 data-test="title">Your Cart</h1><p>Good choices. Here's everything in your bag.</p></div><p class="collection-count">{_cart_count(session)} items</p></section>
        <section class="cart-layout"><div class="cart-list">{''.join(rows)}<a class="text-link continue-link" href="/inventory.html" data-test="continue-shopping">← Keep browsing</a></div><aside class="order-summary"><p class="eyebrow">A LITTLE SUMMARY</p><h2>Order summary</h2><div class="summary-row"><span>Subtotal</span><strong data-test="cart-subtotal">{_money(subtotal)}</strong></div><div class="summary-row"><span>Discount {f'({session.coupon})' if session.coupon else ''}</span><strong data-test="cart-discount">−{_money(discount)}</strong></div><form class="coupon-form" method="post" action="/coupon"><label for="coupon-code">Promo code</label><div><input id="coupon-code" name="code" value="{_safe(session.coupon or '')}" placeholder="Try FIRST10" /><button type="submit">Apply</button></div>{f'<p class="coupon-error" role="alert">{_safe(session.coupon_error)}</p>' if session.coupon_error else ''}</form><div class="summary-row"><span>Delivery</span><strong data-test="cart-shipping">{'Complimentary' if shipping == 0 else _money(shipping)}</strong></div><p class="shipping-note">{'You have unlocked complimentary delivery.' if shipping == 0 else f'Add {_money(75 - subtotal)} for complimentary delivery.'}</p><div class="summary-total"><span>Total</span><strong data-test="cart-total">{_money(subtotal - discount + shipping)}</strong></div><a class="button button-dark button-wide" href="/checkout-step-one.html" data-test="checkout">Continue to checkout <span>→</span></a><p class="secure-note">Secure demo checkout · no payment will be taken</p></aside></section>"""
    return _response(request, _shell("Your Cart | Morrow Market", content, session))


def _checkout_summary(session: StoreSession) -> str:
    return "".join(
        f'<div class="mini-order-item"><span>{_safe(PRODUCT_BY_SLUG[slug]["name"])} <small>× {quantity}</small></span><strong>{_money(PRODUCT_BY_SLUG[slug]["price"] * quantity)}</strong></div>'
        for slug, quantity in session.cart.items()
    )


def _checkout_info_page(session: StoreSession, error: str = "", values: dict[str, str] | None = None) -> str:
    values = values or {}
    alert = f'<div class="form-alert" role="alert" data-test="error">{_safe(error)}</div>' if error else ""
    subtotal = _cart_subtotal(session)
    discount = _discount(session)
    shipping = 0 if subtotal >= 75 else 6.95
    return f"""<section class="page-intro"><div><p class="eyebrow">ONE LAST STEP</p><h1 data-test="title">Checkout: Your Information</h1><p>Where should we send your good things?</p></div><a class="text-link" href="/cart.html">← Edit bag</a></section>
    <div class="checkout-progress"><span class="current">01&nbsp; Delivery</span><span>02&nbsp; Review</span><span>03&nbsp; Complete</span></div>
    <section class="checkout-layout"><div class="checkout-form-panel"><p class="eyebrow">DELIVERY DETAILS</p><h2>Your information</h2>{alert}<form method="post" action="/checkout-step-one.html" class="checkout-form">
      <div class="field-pair"><div><label for="firstName">First name</label><input id="firstName" data-test="firstName" name="firstName" value="{_safe(values.get('firstName', ''))}" autocomplete="given-name" aria-required="true" /></div><div><label for="lastName">Last name</label><input id="lastName" data-test="lastName" name="lastName" value="{_safe(values.get('lastName', ''))}" autocomplete="family-name" aria-required="true" /></div></div>
      <label for="address">Street address</label><input id="address" name="address" value="{_safe(values.get('address', ''))}" autocomplete="street-address" placeholder="House number and street" aria-required="true" />
      <div class="field-pair"><div><label for="postalCode">Postal code</label><input id="postalCode" data-test="postalCode" name="postalCode" value="{_safe(values.get('postalCode', ''))}" autocomplete="postal-code" aria-required="true" /></div><div><label for="city">City</label><input id="city" name="city" value="{_safe(values.get('city', ''))}" autocomplete="address-level2" aria-required="true" /></div></div>
      <label for="email">Email address</label><input id="email" name="email" type="email" value="{_safe(values.get('email', ''))}" autocomplete="email" aria-required="true" />
      <fieldset><legend>Payment method</legend><label class="payment-option"><input type="radio" name="payment" value="card" checked /> <span><strong>Demo card</strong><small>For testing only — no payment is processed</small></span></label><label class="payment-option"><input type="radio" name="payment" value="delivery" /> <span><strong>Pay on delivery</strong><small>Demo selection only</small></span></label></fieldset>
      <button class="button button-dark button-wide" type="submit" data-test="continue">Review your order <span>→</span></button>
    </form></div><aside class="order-summary"><p class="eyebrow">YOUR BAG</p><h2>Order summary</h2>{_checkout_summary(session)}<div class="summary-row"><span>Subtotal</span><strong>{_money(subtotal)}</strong></div><div class="summary-row"><span>Discount</span><strong>−{_money(discount)}</strong></div><div class="summary-row"><span>Delivery</span><strong>{'Complimentary' if shipping == 0 else _money(shipping)}</strong></div><div class="summary-total"><span>Total</span><strong>{_money(subtotal - discount + shipping)}</strong></div><p class="secure-note">A safe demo checkout. No real payment details are requested.</p></aside></section>"""


@app.get("/checkout-step-one.html", response_class=HTMLResponse)
def checkout_step_one(request: Request):
    _, session = _session(request)
    redirect = _require_login(request, session)
    if redirect:
        return redirect
    if not session.cart:
        return _redirect(request, "/cart.html")
    return _response(request, _shell("Delivery | Morrow Market", _checkout_info_page(session), session))


@app.post("/checkout-step-one.html", response_class=HTMLResponse)
async def submit_checkout_info(request: Request):
    values = await _form_values(request)
    session_id, session = _session(request)
    if not session.username:
        return _login_redirect(request)
    if not session.cart:
        return _redirect(request, "/cart.html", session_id)
    missing = [
        field for field in ("firstName", "lastName", "address", "postalCode", "city", "email")
        if not values.get(field, "").strip()
    ]
    if missing:
        label = {
            "firstName": "First Name",
            "lastName": "Last Name",
            "address": "Street Address",
            "postalCode": "Postal Code",
            "city": "City",
            "email": "Email Address",
        }[missing[0]]
        content = _checkout_info_page(session, f"Error: {label} is required", values)
        return _response(request, _shell("Delivery | Morrow Market", content, session), 400, session_id)
    session_data = {
        key: values.get(key, "").strip()
        for key in ("firstName", "lastName", "address", "postalCode", "city", "email", "payment")
    }
    session_data["payment"] = values.get("payment", "card")
    session.checkout = session_data
    session.order_complete = False
    return _redirect(request, "/checkout-step-two.html", session_id)


@app.get("/checkout-step-two.html", response_class=HTMLResponse)
def checkout_step_two(request: Request):
    _, session = _session(request)
    redirect = _require_login(request, session)
    if redirect:
        return redirect
    checkout = session.checkout
    if not session.cart or not checkout:
        return _redirect(request, "/checkout-step-one.html")
    subtotal = _cart_subtotal(session)
    discount = _discount(session)
    shipping = 0 if subtotal >= 75 else 6.95
    content = f"""<section class="page-intro"><div><p class="eyebrow">LOOKING GOOD</p><h1 data-test="title">Checkout: Overview</h1><p>Review your order before placing it.</p></div><a class="text-link" href="/checkout-step-one.html">← Edit details</a></section>
    <div class="checkout-progress"><span class="complete">✓&nbsp; Delivery</span><span class="current">02&nbsp; Review</span><span>03&nbsp; Complete</span></div>
    <section class="checkout-layout"><div class="checkout-form-panel"><p class="eyebrow">DELIVERY ADDRESS</p><h2>{_safe(checkout['firstName'])} {_safe(checkout['lastName'])}</h2><p>{_safe(checkout.get('address', ''))}</p><p>{_safe(checkout.get('city', ''))} {_safe(checkout['postalCode'])}</p><p>{_safe(checkout.get('email', ''))}</p><div class="payment-review"><span>Payment selection</span><strong>{'Demo card' if checkout.get('payment') == 'card' else 'Pay on delivery'}</strong><small>No payment is processed in this demo.</small></div><p class="eyebrow order-label">YOUR ITEMS</p>{_checkout_summary(session)}<form method="post" action="/checkout-step-two.html"><button class="button button-dark button-wide" type="submit" data-test="finish">Place demo order <span>→</span></button></form></div>
    <aside class="order-summary"><p class="eyebrow">ORDER SUMMARY</p><h2>Just about yours</h2><div class="summary-row"><span>Subtotal</span><strong>{_money(subtotal)}</strong></div><div class="summary-row"><span>Discount</span><strong>−{_money(discount)}</strong></div><div class="summary-row"><span>Delivery</span><strong>{'Complimentary' if shipping == 0 else _money(shipping)}</strong></div><div class="summary-total"><span>Total</span><strong>{_money(subtotal - discount + shipping)}</strong></div><p class="secure-note">Demo order only · no payment will be taken</p></aside></section>"""
    return _response(request, _shell("Review order | Morrow Market", content, session))


@app.post("/checkout-step-two.html")
def finish_checkout(request: Request):
    session_id, session = _session(request)
    if not session.username:
        return _login_redirect(request)
    if session.order_complete:
        return _redirect(request, "/checkout-complete.html", session_id)
    if not session.cart or not session.checkout:
        return _redirect(request, "/cart.html", session_id)
    session.cart.clear()
    session.coupon = None
    session.coupon_error = ""
    session.order_complete = True
    return _redirect(request, "/checkout-complete.html", session_id)


@app.get("/checkout-complete.html", response_class=HTMLResponse)
def checkout_complete(request: Request):
    _, session = _session(request)
    redirect = _require_login(request, session)
    if redirect:
        return redirect
    if not session.order_complete:
        return _redirect(request, "/inventory.html")
    content = """<section class="page-intro"><div><p class="eyebrow">A GOOD DAY FOR GOOD THINGS</p><h1 data-test="title">Order complete</h1></div></section>
    <section class="order-complete"><span class="complete-mark">✓</span><p class="eyebrow">THANK YOU</p><h2 data-test="complete-header">Thank you for your order!</h2><p data-test="complete-text">Your order has been dispatched with care. We hope it finds a happy place in your everyday.</p><a class="button button-dark" href="/inventory.html">Keep exploring <span>→</span></a></section>"""
    return _response(request, _shell("Order complete | Morrow Market", content, session))


@app.post("/wishlist/{slug}")
async def toggle_wishlist(request: Request, slug: str):
    session_id, session = _session(request)
    values = await _form_values(request)
    if slug in PRODUCT_BY_SLUG:
        if slug in session.wishlist:
            session.wishlist.remove(slug)
        else:
            session.wishlist.add(slug)
    return _redirect(request, values.get("next", "/wishlist.html"), session_id)


@app.post("/coupon")
async def apply_coupon(request: Request):
    session_id, session = _session(request)
    values = await _form_values(request)
    code = values.get("code", "").strip().upper()
    if code == "FIRST10":
        session.coupon = code
        session.coupon_error = ""
    else:
        session.coupon = None
        session.coupon_error = "That code isn't available. Try FIRST10."
    return _redirect(request, "/cart.html", session_id)


@app.get("/wishlist.html", response_class=HTMLResponse)
def wishlist_page(request: Request):
    _, session = _session(request)
    products = [PRODUCT_BY_SLUG[slug] for slug in session.wishlist if slug in PRODUCT_BY_SLUG]
    content = f"""<section class="page-intro"><div><p class="eyebrow">THE LITTLE THINGS YOU SAVED</p><h1 data-test="title">Your wishlist</h1><p>Keep the pieces you love close by.</p></div></section>{_product_grid(products, session)}"""
    return _response(request, _shell("Wishlist | Morrow Market", content, session))


@app.get("/profile.html", response_class=HTMLResponse)
def profile_page(request: Request):
    _, session = _session(request)
    redirect = _require_login(request, session)
    if redirect:
        return redirect
    content = f"""<section class="page-intro"><div><p class="eyebrow">YOUR MORROW</p><h1 data-test="title">My account</h1><p>Welcome back, {_safe(session.username)}.</p></div></section>
    <section class="profile-card"><p class="eyebrow">ACCOUNT DETAILS</p><h2>{_safe(session.username)}</h2><p>This local demo account keeps its cart and saved items in this browser session.</p><a class="button button-outline" href="/wishlist.html">View saved items</a></section>"""
    return _response(request, _shell("My account | Morrow Market", content, session))


@app.get("/forgot-password", response_class=HTMLResponse)
def forgot_password(request: Request):
    session_id, _ = _session(request)
    content = """<section class="auth-message"><p class="eyebrow">ACCOUNT HELP</p><h1>Password reset</h1><p>Password reset emails are not enabled for this local demo store. Use the demo account shown on the sign-in page.</p><a class="button button-dark" href="/login">Return to sign in</a></section>"""
    return _response(request, _shell("Password help | Morrow Market", content, _session(request)[1]), session_id=session_id)


@app.post("/subscribe", response_class=HTMLResponse)
async def subscribe(request: Request):
    values = await _form_values(request)
    session_id, session = _session(request)
    email = values.get("email", "").strip()
    if email:
        NEWSLETTER_EMAILS.add(email.casefold())
        message = f"Thanks — {email} is on the list for occasional Morrow notes."
    else:
        message = "Please add an email address to join."
    content = f'<section class="auth-message" role="status"><p class="eyebrow">GOOD TO HAVE YOU</p><h1>{_safe(message)}</h1><a class="button button-dark" href="/">Back to the store</a></section>'
    return _response(request, _shell("Thanks | Morrow Market", content, session), session_id=session_id)


@app.get("/faq", response_class=HTMLResponse)
def faq(request: Request):
    _, session = _session(request)
    content = """<section class="auth-message"><p class="eyebrow">HERE TO HELP</p><h1>Good questions, clear answers.</h1><p>This local demo store does not process real payments or ship real products. Checkout exists to demonstrate the complete shopping flow.</p><a class="button button-dark" href="/inventory.html">Browse the collection</a></section>"""
    return _response(request, _shell("Help | Morrow Market", content, session))


@app.post("/reset-demo")
def reset_demo():
    REGISTERED_EMAILS.clear()
    REGISTERED_USERS.clear()
    NEWSLETTER_EMAILS.clear()
    SESSIONS.clear()
    return {"status": "reset"}
