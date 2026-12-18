# Pytest Conventions

## Convention

Tests are organized by domain, use factories over hardcoded fixtures, and test behavior — not implementation. No mocks outside test files.

## Why

Factories produce valid, flexible test data without fragile coupling to specific values. Testing behavior rather than implementation lets you refactor freely without rewriting tests.

## Good example

```python
# tests/users/test_user_service.py
import pytest
from tests.factories import UserFactory
from apps.accounts.services import UserService

class TestUserService:
    def test_deactivate_sets_user_inactive(self, user_service: UserService) -> None:
        user = UserFactory(is_active=True)

        user_service.deactivate(user.id)

        user.refresh_from_db()
        assert user.is_active is False

    def test_deactivate_nonexistent_user_raises(self, user_service: UserService) -> None:
        with pytest.raises(UserNotFoundError):
            user_service.deactivate(user_id=999999)
```

```python
# tests/factories.py
import factory
from django.contrib.auth import get_user_model

class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = get_user_model()

    email = factory.Sequence(lambda n: f"user{n}@example.com")
    full_name = factory.Faker("name")
    is_active = True
```

## Bad example

```python
# Hardcoded data, testing implementation — avoid this
from django.contrib.auth import get_user_model

UserModel = get_user_model()

def test_deactivate():
    user = UserModel.objects.create(
        email="test@test.com",
        full_name="Test User",
        is_active=True,
        created_at=datetime(2024, 1, 1),  # hardcoded, fragile
    )

    service = UserService()
    service.deactivate(user.id)

    # Testing internal call, not behavior
    mock_repo.save.assert_called_once_with(user)
```

## Rules

- Tests live inside each app: `apps/accounts/services.py` → `apps/accounts/tests/test_services.py`
- One assertion focus per test — a test named `test_X` should only assert X
- Fixtures live in `conftest.py` at the appropriate level
- Use `pytest.mark.django_db` explicitly — no implicit database access
- Use `@pytest.fixture` for dependencies, factories for data
- No mocks outside `tests/` — if you need to mock in production code, it's a design problem

## conftest.py example

```python
# tests/users/conftest.py
import pytest
from apps.accounts.services import UserService
from apps.accounts.repositories import UserRepository

@pytest.fixture
def user_repository(db) -> UserRepository:
    return UserRepository()

@pytest.fixture
def user_service(user_repository: UserRepository) -> UserService:
    return UserService(repository=user_repository)
```

## Real-world example

When testing that an email is sent on user registration, test that the email task was enqueued — not that the SMTP call was made. The email delivery is a separate concern tested in its own unit.

## Enforcement

Enforced by: ruff · `TID251` (`unittest.mock` is banned: use pytest-mock's `mocker`)
Enforced by: ruff · `ANN001`/`ANN201` (typed tests)

**Not enforced**: "test behavior, not implementation" and "factories over fixtures" need judgment; review them.

## Related

- [Django App Structure](../backend/django-app-structure.md)
