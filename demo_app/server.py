"""Local test web application with /register and duplicate-email validation."""

from urllib.parse import parse_qs

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse

app = FastAPI(title="Demo Registration App")
REGISTERED_EMAILS: set[str] = set()


def _render_register_page(
    error_message: str = "",
    success_message: str = "",
    name: str = "",
    email: str = "",
) -> str:
    error_html = f'<div role="alert" class="error-message">{error_message}</div>' if error_message else ""
    success_html = f'<div class="success-message">{success_message}</div>' if success_message else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>Demo Store - Register</title>
  <style>
    body {{ font-family: system-ui, sans-serif; background: #f1f5f9; display: grid; place-items: center; min-height: 100vh; margin: 0; }}
    .card {{ background: #fff; padding: 28px; border-radius: 12px; width: 380px; box-shadow: 0 6px 20px rgba(0,0,0,0.08); }}
    h1 {{ font-size: 20px; margin-bottom: 16px; }}
    label {{ display: block; font-size: 13px; font-weight: 600; margin-top: 12px; }}
    input {{ width: 100%; padding: 9px 10px; margin-top: 4px; border: 1px solid #cbd5e1; border-radius: 8px; box-sizing: border-box; }}
    button {{ width: 100%; margin-top: 18px; padding: 10px; background: #2563eb; color: #fff; border: none; border-radius: 8px; font-weight: 600; cursor: pointer; }}
    .error-message {{ background: #fee2e2; color: #b91c1c; padding: 10px; border-radius: 8px; margin-bottom: 12px; font-size: 13px; }}
    .success-message {{ background: #dcfce7; color: #15803d; padding: 10px; border-radius: 8px; margin-bottom: 12px; font-size: 13px; }}
  </style>
</head>
<body>
  <div class="card">
    <h1>Create Account</h1>
    {error_html}
    {success_html}
    <form method="post" action="/register">
      <label for="name">Full Name</label>
      <input id="name" name="name" type="text" value="{name}" placeholder="Enter your name" required />

      <label for="email">Email Address</label>
      <input id="email" name="email" type="email" value="{email}" placeholder="you@example.com" required />

      <label for="password">Password</label>
      <input id="password" name="password" type="password" placeholder="Create password" required />

      <label for="confirm_password">Confirm Password</label>
      <input id="confirm_password" name="confirm_password" type="password" placeholder="Confirm password" required />

      <button type="submit">Register</button>
    </form>
  </div>
</body>
</html>"""


@app.get("/register", response_class=HTMLResponse)
def get_register():
    return _render_register_page()


@app.post("/register", response_class=HTMLResponse)
async def post_register(request: Request):
    raw_body = (await request.body()).decode("utf-8")
    form = parse_qs(raw_body, keep_blank_values=True)
    name = form.get("name", [""])[0]
    email = form.get("email", [""])[0]
    password = form.get("password", [""])[0]
    confirm_password = form.get("confirm_password", [""])[0]
    clean_email = email.strip().lower()
    if not name.strip() or not clean_email or not password:
        return HTMLResponse(_render_register_page(error_message="All fields are required."), status_code=400)
    if password != confirm_password:
        return HTMLResponse(_render_register_page(error_message="Passwords do not match.", name=name, email=email), status_code=400)
    if clean_email in REGISTERED_EMAILS:
        return HTMLResponse(
            _render_register_page(
                error_message=f"An account with email '{email}' is already registered. Duplicate registration is not allowed.",
                name=name,
                email=email,
            ),
            status_code=409,
        )
    REGISTERED_EMAILS.add(clean_email)
    return HTMLResponse(
        _render_register_page(
            success_message=f"Registration successful for {email}! Welcome, {name}."
        ),
        status_code=200,
    )


@app.post("/reset-demo")
def reset_demo():
    REGISTERED_EMAILS.clear()
    return {"status": "reset"}
