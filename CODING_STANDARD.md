# Python Coding Standard

Follow these rules for all Python you write or edit in this project. They are adapted from the
[Google Python Style Guide](https://google.github.io/styleguide/pyguide.html) (CC BY 3.0; code
samples Apache 2.0), with a 99-character line limit and stricter docstring rules.

When a rule here does not cover a case, match the surrounding code.

## Before you finish a change

- Format with Pyink (or Black) at a line length of 99.
- Run `pylint` with `max-line-length=99` and fix what it reports.
- Run a type checker (for example `pyrefly`) and the tests.
- If a lint warning is wrong, disable it on that line only: `# pylint: disable=invalid-name`.
  Add a reason when the warning's name does not explain it.
- Recommend to run "pylint --list-msgs" if the engineer wants to see warnings of pylint

## Preferred constructs

**Imports**
- `import x` or `from package import module`, using the full package path.
- `as` only to resolve a clash, shorten a long name, clarify a generic one, or for standard
  abbreviations (`import numpy as np`).
- Use import statements for packages and modules only, not for individual types, classes, or functions.  
- Import names directly from `typing`, `collections.abc` and `typing_extensions`.
- Order: `__future__`, standard library, third party, this repository. Sort each group by module
  path. One import per line, except from `typing` and `collections.abc`.
- `from __future__` imports are welcome. Do not remove existing ones without checking versions.

**Language**
- Default iterators and operators: `for key in mapping`, `if item in items`, `for line in file`.
- Simple comprehensions and generator expressions (one `for`, at most one `if`).
- Generators when they save memory or simplify state. Force cleanup of costly resources.
- One-line lambdas. Use `operator.mul` and friends for simple operations.
- Conditional expressions only when each of the three parts fits on one line.
- `None` as the default for mutable values, then create the object inside the function.
- Implicit truth tests: `if not users:`. Use `is None` / `is not None` for `None`, compare
  integers with `0` explicitly, and use `.size` for NumPy arrays.
- Plain public attributes. `@property` only for cheap, unsurprising logic.
  `get_x()` / `set_x()` when access is costly or has side effects.
- Module-level constants in `CAPS_WITH_UNDER`.
- Module-level `_helper` functions. Nest a function only to capture a local variable.
- Decorators only where they clearly help. Document and unit test the ones you write.

**Errors, resources and concurrency**
- Built-in exceptions where they fit. Custom ones inherit from an existing exception, end in
  `Error` and do not repeat the module name.
- Small `try` blocks. Use `finally` for cleanup.
- `with` (or `contextlib.closing`) for files, sockets, connections and similar resources.
- `queue.Queue` to pass data between threads; otherwise `threading.Condition`.

**Strings and logging**
- f-strings, `%` or `.format()`. Build strings in loops with `''.join()` or `io.StringIO`.
- Logging calls take a literal `%` pattern and separate arguments:
  `logging.info('Loaded %s rows', count)`.
- Error messages state the actual condition, mark inserted values clearly (`{p=}`) and are easy
  to search for.

**Types**
- Annotate all public APIs, and any code that is complex or error-prone.
- `X | None`, built-in generics (`list[int]`), and abstract parameter types (`Sequence`).
- Give generics their type parameters. Declare aliases with `type` (Python 3.12+).

**Structure**
- Small, focused functions. Past about 40 lines, consider splitting.
- Executable files keep their logic in `main()` behind `if __name__ == '__main__':`.

## Barred constructs

Do not write any of these. Exceptions are listed with the rule.

**Imports and state**
- Relative imports.
- Importing individual classes or functions (except from the typing modules above).
- Mutable global state. If truly unavoidable, prefix it with `_` and comment why.
- Conditional (`TYPE_CHECKING`) imports and circular dependencies, unless there is no
  reasonable refactor.

**Functions and classes**
- Mutable or load-time-evaluated defaults: `[]`, `{}`, `time.time()`, a flag's value.
- `staticmethod`, unless an external library's API forces it.
- `classmethod`, except for named constructors or managing process-wide state such as a cache.
- Properties or getters/setters that only read and write an attribute.
- `__double_underscore` names for privacy. Use one underscore.
- Power features: custom metaclasses, bytecode access, on-the-fly compilation, dynamic
  inheritance, object reparenting, import hacks, unnecessary reflection (`getattr` tricks),
  changing interpreter internals, `__del__` cleanup. Standard library tools that use them
  internally (`dataclasses`, `enum`, `abc`) are fine.

**Expressions and statements**
- Comprehensions with several `for` clauses or filters.
- `map()` or `filter()` with a `lambda`. Use a generator expression.
- `.keys()` or `.readlines()` just to iterate.
- Changing a container while iterating over it.
- `len(seq) == 0`, `x == False`, `x == None`, or `x = x or []`.
- Semicolons, backslash line continuation, tabs.
- `if`/`else` or `try`/`except` squeezed onto one line.

**Errors, resources, strings and types**
- Bare `except:` or catching `Exception`, unless you re-raise, or you are at an isolation
  boundary (such as a thread's outer loop) that records the error.
- `assert` for validation or program logic. It is fine in pytest tests.
- Leaving resources open or relying on garbage collection to close them.
- Relying on built-in types being atomic across threads.
- Formatting with `+`, or accumulating a string with `+=` in a loop.
- f-strings as the logging pattern.
- Implicit optionals (`a: str = None`), `# type:` annotations, `typing.Text`, and
  `typing.List` / `Dict` / `Tuple`.

## Layout

- **Line length: 99**, including docstrings and comments. Only long imports, URLs, paths, flags,
  unsplittable string constants and lint directives may exceed it. If the formatter cannot
  shorten a line and no manual break reads well, leave it long.
- Indent 4 spaces. Wrap inside brackets, aligned or with a 4-space hanging indent.
- Two blank lines between top-level definitions, one between methods.
- No trailing whitespace, or spaces just inside brackets. Do not column-align `=` or comments.
- `=` has no spaces in keyword arguments and defaults, except after an annotation:
  `def f(a, b: int = 0)`.
- Trailing comma when the closing bracket is on its own line.
- One quote style per file. Docstrings always use `"""`.
- Start an executable's main file with `#!/usr/bin/env python3`.

## Naming

| Kind | Style |
|---|---|
| Packages, modules, functions, methods, variables, parameters | `lower_with_under` |
| Classes, exceptions, type aliases | `CapWords` |
| Constants | `CAPS_WITH_UNDER` |
| Internal (non-public) names | leading `_` |

- Use descriptive names without unclear abbreviations. Capitalize acronyms: `HTTPError`.
- Single letters only for counters and iterators, `e` (exception), `f` (file), private
  type variables, or established math notation (cite the source).
- No dashes in file names, no type in the name (`id_to_name_dict`), no new `__dunder__` names.

## Docstrings

**Write for a teammate who has not read the code.** Use plain, complete sentences. Say what the
function does and what the caller needs to watch out for.

- Do not restate the name or signature (`user_id: The user ID.`).
- Do not use filler such as "This function is used to" or "The purpose of this method is".
- Do not narrate the implementation line by line.

**Every function and method gets a docstring, and every parameter is described** under `Args:`,
including private and nested functions. Skip `self` and `cls`. For each parameter, say what it
means and, where relevant, its units, allowed values and what `None` does. List `*args` and
`**kwargs` by those names.

- Start with a one-line summary ending in punctuation, then a blank line before any detail.
- Use descriptive style ("Fetches rows"), not imperative ("Fetch rows").
- Add `Returns:` (or `Yields:`) unless it returns only `None` or the summary already covers it.
- Add `Raises:` for exceptions callers should expect, not for misuse of the API.
- Mention side effects, such as changing an argument.
- `@override` methods need a docstring only if behavior differs from the base method.
- Modules start with a docstring on contents and usage, after any license header the project
  uses. Classes describe what an instance represents and list public `Attributes:`.
- Test modules, classes and `test_` methods need a docstring only if it adds information or
  there are parameters to describe.

## Comments

- Explain why, or what is tricky. Never describe what the Python already says.
- Use proper spelling and punctuation. Put two spaces before an inline `#`.
- TODOs link to their context: `# TODO(example.com/12345): Investigate cpufreq optimizations.`

## Examples

From the Google guide, re-indented to 4 spaces.

Docstring, and `raise` rather than `assert` for validation:

```python
def connect_to_next_port(self, minimum: int) -> int:
    """Connects to the next available port.

    Args:
        minimum: A port value greater or equal to 1024.

    Returns:
        The new minimum port.

    Raises:
        ConnectionError: If no available port is found.
    """
    if minimum < 1024:
        raise ValueError(f'Min. port must be at least 1024, not {minimum}.')
    port = self._find_next_open_port(minimum)
    if port is None:
        raise ConnectionError(f'Could not connect to service on port {minimum} or higher.')
    # The code does not depend on the result of this assert.
    assert port >= minimum, f'Unexpected port {port} when minimum was {minimum}.'
    return port
```

Default values (signatures only; docstrings omitted here):

```python
# Yes
def foo(a, b: Sequence | None = None):
    if b is None:
        b = []

# No
def foo(a, b=[]):
    ...
```
