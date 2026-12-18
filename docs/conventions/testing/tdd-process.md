# TDD Process

## Convention

Test-Driven Development follows a strict Red → Green → Refactor cycle, one behavior at a time. No production code exists before a failing test does.

## Philosophy

Tests verify behavior through public interfaces, not implementation details. A good test reads like a specification: "deactivating an active user marks them inactive" tells you exactly what capability exists. Internal code can change entirely — tests should not break unless behavior changes.

Bad tests are coupled to implementation: they mock internal collaborators, assert on call counts, or verify state by querying the database directly instead of going through the interface. The warning sign is a test that breaks when you refactor but the behavior hasn't changed.

## Anti-pattern: horizontal slices

**Do not write all tests first, then all implementation.** This is horizontal slicing — it produces tests that describe imagined behavior rather than actual behavior, and locks you into a structure before you understand the problem.

```
WRONG (horizontal):
  RED:   test1, test2, test3, test4, test5
  GREEN: impl1, impl2, impl3, impl4, impl5

RIGHT (vertical):
  RED → GREEN: test1 → impl1
  RED → GREEN: test2 → impl2
  RED → GREEN: test3 → impl3
```

Write one test, implement only what it needs, repeat.

## The cycle

### RED — Write a failing test

- Name it `test_<what>_<condition>_<expected>` — must read as a specification without the `test_` prefix
- Test behavior and observable outcomes — never assert on internal calls or attributes not part of the contract
- Use factories for any model instances — never `Model.objects.create()` with hardcoded values
- Add `@pytest.mark.django_db` on any test that touches the database
- Place fixtures in `conftest.py`, not inside the test method
- Do not write any production code yet

The test must fail. If it passes with no production code, it asserts nothing useful — rewrite it.

### GREEN — Write the minimum code to pass

- Only what is needed to pass the current test — no extra logic, no premature abstractions
- Explicit return types on all functions
- No `print()` — use the logger

Never modify the test to make it pass. Fix the production code instead.

### REFACTOR — Clean up without changing behavior

Only refactor once green. After every step, run the full test suite — all tests must remain green.

Look for:
- Duplication to extract
- Names that could be clearer
- Long methods that could be broken into helpers (keep tests on the public interface)
- `ruff check <file>` violations

## Rules

- Never write production code before a failing test
- One failing test at a time — never write two failing tests simultaneously
- Never modify a test to make it pass — fix the production code instead
- If a cycle takes more than ~15 minutes, the behavior unit is too large — break it down
- No mocks outside test files — if you need to mock in production code, it is a design problem
- All new code must pass `ruff check` and have explicit return types

## Good and bad tests

```python
# GOOD: tests observable behavior through the public interface
@pytest.mark.django_db
def test_deactivate_active_user_marks_them_inactive() -> None:
    user = UserFactory(is_active=True)
    UserService().deactivate(user.id)
    user.refresh_from_db()
    assert user.is_active is False


# BAD: tests implementation details (what was called, not what happened)
def test_deactivate_calls_repository_save(mocker) -> None:
    mock_repo = mocker.patch("apps.accounts.services.UserRepository")
    UserService().deactivate(user_id=1)
    mock_repo.save.assert_called_once()
```

```python
# GOOD: verifies behavior through the interface
@pytest.mark.django_db
def test_create_user_makes_them_retrievable() -> None:
    user = UserService().create(email="alice@example.com", name="Alice")
    retrieved = UserService().get(user.id)
    assert retrieved.email == "alice@example.com"


# BAD: bypasses the interface to verify internal state
@pytest.mark.django_db
def test_create_user_saves_to_database() -> None:
    UserService().create(email="alice@example.com", name="Alice")
    row = User.objects.filter(email="alice@example.com").first()
    assert row is not None
```

## Enforcement

**Not enforced**: the order of the cycle cannot be seen in the result. When `test_files` is set, `factory go` checks that new or changed tests fail on the code from before the change.

## Related

- [Pytest Conventions](./pytest-conventions.md)
