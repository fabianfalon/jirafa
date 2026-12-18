# OWASP Top 10 2025

Reference: https://owasp.org/Top10/2025/

For each vulnerability: what it is, how it manifests in Django/FastAPI/Vue/PostgreSQL, and what to do about it.

---

## A01 — Broken Access Control

Users access resources or actions that don't belong to them.

**Common manifestations:**
- Endpoint returns another user's data when the `id` in the URL is changed
- View does not verify whether the object belongs to the authenticated user
- Admin action accessible without role verification

**Django/DRF:**
```python
# Bad: any user can view any order
class OrderDetailView(RetrieveAPIView):
    queryset = Order.objects.all()

# Good: filter by authenticated user
class OrderDetailView(RetrieveAPIView):
    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)
```

**FastAPI:**
```python
# Good: verify ownership explicitly in the use case
async def execute(self, order_id: int, current_user: User) -> OrderResponse:
    order = await self._repository.get_by_id(order_id)
    if order.user_id != current_user.id:
        raise ForbiddenError()
    return OrderResponse.model_validate(order)
```

**Rules:**
- Deny by default — if there is no explicit permission, deny
- Never trust `id` values from the request body or URL without verifying ownership
- Filter objects by user, not just by ID
- Log all denied access attempts

---

## A02 — Security Misconfiguration

The system works but is misconfigured: insecure defaults, missing headers, debug enabled in production, secrets in code.

**Django:**
```python
# config/settings.py — production
DEBUG = False
ALLOWED_HOSTS = ["api.yourdomain.com"]
SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]  # never hardcoded

SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
SECURE_HSTS_SECONDS = 31536000
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
```

**FastAPI:**
```python
# Disable docs in production
app = FastAPI(
    docs_url="/docs" if settings.app_env == "development" else None,
    redoc_url=None,
)
```

**Rules:**
- `.env` always in `.gitignore`
- Never commit credentials, API keys, or secrets
- `DEBUG=False` in production
- Use `pydantic-settings` or `django-environ` to read config from the environment
- Run `/security-audit` before every deploy

---

## A03 — Software Supply Chain Failures

Compromised or known-vulnerable dependencies.

**Rules:**
- Run `pip-audit` or `safety check` regularly (included in `/security-audit`)
- Pin versions in `requirements.txt` — no ranges (`fastapi==0.116.1`, not `fastapi>=0.100`)
- Review the changelog before upgrading major dependencies

```bash
pip-audit -r requirements.txt
```

---

## A04 — Cryptographic Failures

Sensitive data transmitted or stored without encryption, or with weak algorithms.

**Django:**
```python
# Use Argon2 for passwords — stronger than the default PBKDF2
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
]
```

**Rules:**
- TLS mandatory — never HTTP in production
- Never store passwords in plaintext or with MD5/SHA1
- Never log sensitive data (passwords, tokens, card numbers)
- JWT tokens: use HS256 or RS256, never `alg: none`

---

## A05 — Injection

User input interpreted as code: SQL injection, command injection, XSS.

```python
# Bad: string formatting in SQL — vulnerable to SQLi
cursor.execute(f"SELECT * FROM users WHERE email = '{email}'")

# Good: ORM
user = User.objects.get(email=email)

# Good: parameterized query when raw SQL is needed
cursor.execute("SELECT * FROM users WHERE email = %s", [email])
```

```python
# Bad: command injection with shell=True
subprocess.run(f"convert {user_filename} output.pdf", shell=True)

# Good: argument list, no shell=True with user input
subprocess.run(["convert", safe_filename, "output.pdf"])
```

**Rules:**
- Never use `request.json()` or `request.POST` directly in a service or view — always go through a Pydantic schema or DRF serializer
- Never build SQL with string formatting — use the ORM or parameterized queries
- Never log raw user input — it may contain sensitive data
- Validate file uploads: check MIME type, size, and filename separately

---

## A06 — Insecure Design

Business flows that don't account for abuse: no rate limiting, predictable password reset tokens, logic that assumes good faith.

**Questions to ask during design:**
- What happens if someone calls the reset endpoint 1000 times per minute?
- Can a free-tier user access paid features by manipulating parameters?
- Can a payment flow complete partially, leaving resources in an inconsistent state?

```python
# Rate limiting on sensitive endpoints — django-ratelimit
from django_ratelimit.decorators import ratelimit

@ratelimit(key="ip", rate="5/m", method="POST", block=True)
def login_view(request): ...
```

**Rules:**
- Rate limiting on: login, register, reset-password, OTP endpoints
- Password reset tokens: single-use, short expiry (15 min), not predictable
- Model abuse cases during design, not after deploy

---

## A07 — Authentication Failures

Poorly managed sessions, missing MFA, weak passwords, unprotected credential stuffing.

```python
# Good: identical message for "user does not exist" and "wrong password"
def login(email: str, password: str) -> User:
    user = User.objects.filter(email=email).first()
    if not user or not user.check_password(password):
        raise InvalidCredentialsError("Invalid credentials")
    return user
```

```python
# Good: verify the token is not blacklisted on every request
def verify_token(token: str) -> TokenPayload:
    payload = decode_jwt(token)
    if TokenBlacklist.objects.filter(jti=payload.jti).exists():
        raise TokenRevokedError()
    return payload
```

**Rules:**
- MFA required for admin accounts and access to sensitive data
- JWT tokens: short expiry (15–60 min), refresh tokens with rotation
- Invalidate tokens server-side on logout — deleting them client-side is not enough
- Block or slow down after N failed attempts per IP and per account

---

## A08 — Software or Data Integrity Failures

Unprotected CI/CD, insecure deserialization, auto-updates without signature verification.

```python
# Bad: pickle with user data — allows arbitrary code execution
import pickle
data = pickle.loads(request.body)

# Good: use JSON
import json
data = json.loads(request.body)
```

**Rules:**
- Never use `pickle` to deserialize external or user-supplied data
- Verify integrity of downloaded files (SHA256 hash)
- CI secrets in pipeline environment variables, not in the repo
- Control who can merge to `main` and trigger deploys

---

## A09 — Security Logging and Alerting Failures

Missing security event logs, unmonitored logs, silenced errors.

**Always log:**
- Failed login attempts (IP + username)
- Denied access (403)
- Permission or role changes
- Sensitive data operations (bulk export, bulk delete)
- 500 errors with enough context to reproduce

```python
# config/settings.py
LOGGING = {
    "version": 1,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "loggers": {
        "security": {"handlers": ["console"], "level": "WARNING", "propagate": False},
    },
}
```

```python
# apps/accounts/services.py
import logging
security_logger = logging.getLogger("security")

def login(email: str, password: str) -> User:
    user = User.objects.filter(email=email).first()
    if not user or not user.check_password(password):
        security_logger.warning("Failed login attempt", extra={"email": email})
        raise InvalidCredentialsError()
    return user
```

**Rules:**
- Never log passwords, tokens, or card data
- Structured logs (JSON) so they are consumable by log management tools
- Security logs go to a separate, append-only destination

---

## A10 — Mishandling of Exceptional Conditions

Unhandled errors that expose internal information or leave resources in an inconsistent state.

```python
# FastAPI: global handler — never expose stack traces to the client
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error("Unhandled exception", exc_info=exc)
    return JSONResponse(
        status_code=500,
        content={"error": {"code": "internal_error", "message": "Internal server error"}},
    )
```

```python
# Django: atomic transaction for critical operations
from django.db import transaction

@transaction.atomic
def transfer_credits(from_user_id: int, to_user_id: int, amount: int) -> None:
    from_user = User.objects.select_for_update().get(pk=from_user_id)
    to_user = User.objects.select_for_update().get(pk=to_user_id)
    if from_user.credits < amount:
        raise InsufficientCreditsError()
    from_user.credits -= amount
    to_user.credits += amount
    from_user.save(update_fields=["credits"])
    to_user.save(update_fields=["credits"])
```

---

## Pre-deploy checklist

- [ ] `DEBUG=False` in production
- [ ] No secrets in code or git history
- [ ] `pip-audit` with no critical vulnerabilities
- [ ] Rate limiting on auth endpoints
- [ ] All endpoints verify resource ownership
- [ ] No stack traces exposed to the client
- [ ] Security logging configured

## Enforcement

Enforced by: ruff · `S` (flake8-bandit: hardcoded secrets, SQL built from strings, unsafe deserialization, weak crypto…)
Enforced by: `.factory/hooks/guard-shell.py` (agents cannot print or export environment variables)

**Not enforced**: access control, ownership checks and insecure design need judgment; use `/review-pr` and `/security-audit`.
