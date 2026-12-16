# CineApp — Coding Guidelines

These rules apply to all code in the repository. The goal is simple: **code must be easy to read**.
If a rule hurts readability in a specific place, readability wins — but that should be an exception, not a habit.

---

## 1. Core principles

1. **Readability above all.** Code is read more often than it is written. Write it so a classmate understands it without explanation.
2. **Small files.** One file — one responsibility. **Maximum 200 lines** per file (including imports and docstrings).
3. **Small functions.** Aim for **up to 30 lines**; a function does one thing.
4. **Explicit is better than implicit.** No "magic": clear names, types, no clever one-liners.
5. **Every feature is covered by tests.** Code without tests is not considered done.
6. **Linters are always green.** Code that fails black or mypy is not committed.

---

## 2. Size and structure

| What | Limit | What to do if exceeded |
|---|---|---|
| File | ≤ 200 lines | split into modules by responsibility |
| Function / method | ≤ 30 lines (guideline) | extract steps into named functions |
| Class | ≤ 7 public methods (guideline) | split responsibilities |
| Function parameters | ≤ 4 | group into a dataclass / Pydantic schema |
| Nesting | ≤ 3 levels | early `return`, extract a function |
| Line length | 100 characters | black wraps automatically |

**How to split modules.** A package of several small files is better than one large file:

```
domain/workouts/
├── __init__.py          # package public API (re-exports)
├── components.py        # WorkoutComponent, ExerciseItem, CircuitBlock, Workout
├── calorie_strategies.py
├── factories.py
└── assembler.py
```

Rule for patterns: **each pattern lives in its own module**, so it is easy to find and show in the report.

---

## 3. Naming

| What | Style | Example |
|---|---|---|
| Modules, packages | `snake_case` | `calorie_strategies.py` |
| Classes | `PascalCase` | `TrainingProgramBuilder` |
| Functions, variables | `snake_case` | `calculate_calories`, `total_minutes` |
| Constants | `UPPER_SNAKE_CASE` | `MAX_PROGRAM_WEEKS = 12` |
| Private | `_` prefix | `_validate_weeks()` |
| Booleans | phrased as a question | `is_active`, `has_profile`, `can_join` |

- A name says **what**, not **how**: `active_challenges`, not `filtered_list`.
- No abbreviations: `workout`, not `wkt`; `user`, not `u` (exception: short lambdas and 2–3 line loops).
- Pattern class names include the role: `...Strategy`, `...Factory`, `...Builder`, `...Listener`, `...Adapter`, `...Facade`, `...Report`.
- Code is written in **English**. Comments and docstrings are in English too, consistently across the project.

---

## 4. Python

### 4.1 Typing

- **Types are mandatory** for all parameters and return values, including `-> None`.
- Modern syntax: `list[int]`, `dict[str, float]`, `X | None` (not `Optional[X]`, not `List`).
- Interfaces use `typing.Protocol` (strategies, listeners, channels) or `abc.ABC` (when there is a shared implementation).
- `Any` only with a comment explaining why it can't be avoided.

```python
class CalorieStrategy(Protocol):
    def calculate(self, item: ExerciseItem, profile: ProfileData) -> float: ...
```

### 4.2 Functions and classes

- Early return instead of nested `if`s:

```python
# Bad
def join(challenge, user):
    if challenge.is_active:
        if not already_joined(challenge, user):
            ...

# Good
def join(challenge: Challenge, user: User) -> Participation:
    if not challenge.is_active:
        raise ChallengeClosedError(challenge.id)
    if already_joined(challenge, user):
        raise AlreadyJoinedError(challenge.id)
    return create_participation(challenge, user)
```

- No magic numbers: `MAX_PROGRAM_WEEKS = 12`, not `if weeks > 12`.
- Simple data structures use `@dataclass(frozen=True)` or Pydantic models, not dicts.
- Dependencies are passed through the constructor, not created inside the class (DIP).
- No global mutable state.

### 4.3 Errors

- Domain errors are custom exception classes in `domain/errors.py` (`ProfileRequiredError`, `ChallengeClosedError`, …).
- Routers map domain errors to HTTP codes through exception handlers, not with `try/except` in every endpoint.
- Never write a bare `except:` or `except Exception: pass`.

### 4.4 Comments and docstrings

- A docstring is required for: every module containing a pattern, every public class, every non-obvious function.
- A pattern class docstring states **the pattern and the role**:

```python
class TrainingProgramBuilder:
    """Builder (GoF): assembles a TrainingProgram step by step and validates it in build()."""
```

- A comment explains **why**, not **what**. If you need to explain "what", rename the variable or extract a function.
- Commented-out code is not committed.

### 4.5 Imports

- Absolute imports from `app`: `from app.domain.workouts import Workout`.
- Order: standard library → third-party packages → `app`; groups separated by a blank line.
- No `import *`.

### 4.6 Layer rules

| Layer | May import | May not |
|---|---|---|
| `api` | `schemas`, `services`, `core` | `repositories` and `models` directly |
| `services` | `domain`, `repositories`, `schemas` | FastAPI (`Request`, `HTTPException`) |
| `domain` | only the standard library and other `domain` modules | SQLAlchemy, FastAPI, API Pydantic schemas |
| `repositories` | `models`, `core.database` | `services`, `api` |

---

## 5. Linters and formatting (backend)

### 5.1 Tools

| Tool | Role |
|---|---|
| **black** | auto-formatting; no style debates |
| **mypy** | static type checking, `strict` mode |

### 5.2 Configuration (`backend/pyproject.toml`)

```toml
[tool.black]
line-length = 100
target-version = ["py312"]

[tool.mypy]
python_version = "3.12"
strict = true
plugins = ["pydantic.mypy"]
exclude = ["alembic/"]

[[tool.mypy.overrides]]
module = ["tests.*"]
disallow_untyped_defs = false

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "--cov=app --cov-report=term-missing --cov-fail-under=80"
```

### 5.3 Commands

```bash
black .              # format
black --check .      # check (in CI / before committing)
mypy app             # type check
pytest               # tests + coverage
```

### 5.4 pre-commit

Checks run automatically before every commit (`.pre-commit-config.yaml` in the repository root):

```yaml
repos:
  - repo: https://github.com/psf/black
    rev: 24.10.0
    hooks:
      - id: black
        args: [--config=backend/pyproject.toml]
  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.13.0
    hooks:
      - id: mypy
        files: ^backend/app/
        additional_dependencies: [pydantic, sqlalchemy, fastapi]
  - repo: local
    hooks:
      - id: max-file-length
        name: files are at most 200 lines
        entry: bash -c 'for f in "$@"; do n=$(wc -l < "$f"); [ "$n" -le 200 ] || { echo "$f: $n lines"; exit 1; }; done' --
        language: system
        files: \.(py|ts|tsx)$
```

Setup: `pip install pre-commit && pre-commit install`.

---

## 6. Tests

### 6.1 Rules

- **Every feature has tests**: happy path + edge cases + errors.
- New code = new tests **in the same commit**.
- Coverage: whole backend ≥ 80 %, `domain/` ≥ 90 %.
- Tests are independent: each test prepares its own data; execution order does not matter.
- Tests are readable too, and also ≤ 200 lines per file.

### 6.2 Test types

| Type | Folder | What it tests | DB |
|---|---|---|---|
| Unit | `tests/unit/` | domain layer: patterns, formulas, rules | none |
| Integration | `tests/integration/` | API endpoints from request to DB | SQLite in-memory |

**Required unit tests for patterns:**

| Pattern | What to check |
|---|---|
| Composite | calories and duration of a tree with a nested block and rounds |
| Strategy (calories) | each formula on known numbers |
| Abstract Factory | each factory returns a workout with the matching strategy |
| Builder | successful build; error without required fields; days outside the week range |
| Director | program for each goal and level (parametrized test) |
| Observer | all listeners are called; one listener's error doesn't break the others |
| Strategy (leaderboard) | correct ordering for each strategy |
| Adapter | the Adaptee is called with correctly converted arguments (mock) |
| Template Method | each report produces the expected numbers on fixed data |
| Facade | log saved, event published |

### 6.3 Test style

- The name describes the behavior: `test_builder_raises_when_weeks_exceed_limit`.
- **Arrange → Act → Assert** structure, separated by blank lines.
- Shared data via fixtures in `conftest.py`.
- One test checks one behavior.

```python
def test_block_calories_multiply_by_rounds(cardio_strategy: CalorieStrategy) -> None:
    run = ExerciseItem(exercise=RUNNING, duration_min=5, strategy=cardio_strategy)
    block = CircuitBlock(name="Intervals", rounds=3, children=[run])

    calories = block.calculate_calories(PROFILE_70KG)

    assert calories == pytest.approx(run.calculate_calories(PROFILE_70KG) * 3)
```

---

## 7. Frontend (React + TypeScript)

- Same principles: **file ≤ 200 lines**, one component per file, readability above all.
- `tsconfig`: `"strict": true`; no `any`.
- **Prettier** for formatting; **ESLint** (`typescript-eslint`, `react-hooks`) for linting.
- Components — `PascalCase.tsx`; hooks — `useSomething.ts`; API calls only in `src/api/`, never inside components.
- Move logic (requests, calculations) into hooks; a component only renders.
- Tests: **Vitest + React Testing Library** for forms, protected routes, and key components (report charts, challenge progress).

Commands:

```bash
npm run lint         # eslint
npm run format       # prettier --write
npm run typecheck    # tsc --noEmit
npm test             # vitest
```

---

## 8. Git

### 8.1 Commits

- Small and frequent: one commit — one logical change.
- **Conventional Commits** format:

```
<type>(<scope>): <what was done>

feat(programs): add TrainingProgramBuilder with validation
test(workouts): cover nested block calories
fix(auth): return 409 on duplicate email
refactor(reports): split ReportGenerator into separate modules
docs: update class diagram with WorkoutAssembler
```

Types: `feat`, `fix`, `test`, `refactor`, `docs`, `chore`, `style`.

### 8.2 Branches

- `main` is always in a working state.
- Features go in `feature/<name>` branches (e.g. `feature/observer-events`) and are merged into `main` after tests pass.

---

## 9. Pre-commit checklist

- [ ] `black --check .` — no changes
- [ ] `mypy app` — 0 errors
- [ ] `pytest` — all green, coverage not below the threshold
- [ ] New functionality has tests
- [ ] No file is longer than 200 lines
- [ ] No commented-out code, debug `print()`, or unused imports
- [ ] Names are clear without comments
- [ ] Pattern classes have a docstring naming the pattern and role
- [ ] Commit message follows Conventional Commits
