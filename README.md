# Normie

**Clean the text. Keep the meaning. Stop rewriting the same cleanup chain.**

Normie is a lightweight Python utility for normalizing text, sanitizing character sets, processing batches, and applying practical presets. Build readable transformation chains with `Normie`, or use a ready-made function when a particular kind of input needs a predictable shape.

It supports strings, lists of strings, and tuples of strings. The same operations work on one value or an entire batch, while the result retains the input's container type.

> [!IMPORTANT]
> **Now on PyPI!** Install the distribution with:
>
> ```bash
> pip install wowland-normie
> ```
>
> Then import the module using its import name:
>
> ```python
> from normie import Normie, chatbot
> ```
>
> `wowland-normie` is the package name; `normie` is the import name. Two names, one project. Python has already made naming sufficiently interesting.

[What it does](#what-it-does) · [Get started](#get-started) · [A quick example](#a-quick-example) · [How it fits together](#how-it-fits-together) · [Character filtering](#character-filtering) · [Obscene-word masking](#obscene-word-masking) · [The seven presets](#the-seven-presets) · [Bulk transformations](#bulk-transformations) · [Reference](#reference) · [Examples](#examples) · [Good to know](#good-to-know) · [Design notes](#design-notes)

## What it does

- Normalizes case with `lowercase()` and `uppercase()`.
- Standardizes spacing around selected punctuation.
- Collapses repeated whitespace, including tabs and line breaks.
- Removes Unicode diacritic marks through NFKD normalization.
- Erases or retains characters using digit, alphabetic, alphanumeric, ASCII, character-set, printable, or custom filters.
- Masks explicitly supplied words without shipping a built-in word list.
- Processes a string, list, or tuple through the same chainable interface.
- Provides seven presets for email addresses, filenames, chatbot prompts, uppercase text, search terms, slugs, and identifiers.
- Uses centralized exception factories through the lowercase `errorstring` class.
- Provides `bulk()` as a public helper for applying a string transformation to a string or batch.

Normie changes text. It does not read files, contact services, validate email ownership, moderate content, or decide whether a string is safe for a particular system. Those are different jobs, despite the filesystem and security industries' ongoing efforts to make every utility do everything.

## Get started

Normie requires Python 3.12 or newer and uses only the Python standard library.

Install it:

```bash
pip install wowland-normie
```

Import the class and whichever presets you need:

```python
from normie import Normie, chatbot, email, filename
```

A minimal transformation looks like this:

```python
result = Normie("  HELLO,   WORLD!  ").lowercase().whitespace().get()

print(result)
```

Output:

```text
  hello, world! 
```

`whitespace()` collapses each run of whitespace to one ordinary space. It does not trim the beginning or end of the string. Trimming is an explicit step, available through `bulk()` and `str.strip`.

## A quick example

Prepare a collection of user prompts before passing them to a chatbot model:

```python
from normie import chatbot

prompts = [
    "  HELLO ,   WORLD!  ",
    "What IS the meaning of Café?",
    "Use x = a+b; then open path/main.py",
]

cleaned = chatbot(prompts)

for prompt in cleaned:
    print(prompt)
```

Output:

```text
hello, world!
what is the meaning of cafe?
use x = a+b; then open path/main.py
```

The `chatbot()` preset lowercases text, removes diacritics, collapses whitespace, and normalizes common sentence punctuation. It deliberately leaves technical punctuation such as periods, slashes, operators, and hash signs alone, so a path like `path/main.py` does not become `path/main. py`.

> [!IMPORTANT]
> `chatbot()` is intentionally lossy: it lowercases text and removes diacritics. Do not apply it to source code, case-sensitive identifiers, passwords, cryptographic material, or data where the original spelling and casing must be preserved.

## How it fits together

Normie has one central object, `Normie`, and a set of standalone preset functions.

| Part | Responsibility |
| --- | --- |
| `Normie` | Holds the text or batch and applies transformations in sequence. |
| `bulk()` | Applies a callable to a string or every string in a list or tuple. |
| Presets | Combine common transformations for a particular text use case. |
| `errorstring` | Creates the library's `TypeError` and `ValueError` instances. |

### Construct a Normie

Pass one string:

```python
text = Normie("Hello, world!")
```

Or pass a list or tuple of strings:

```python
lines = Normie(["FIRST LINE", "SECOND LINE"])
rows = Normie(("FIRST ROW", "SECOND ROW"))
```

The original list or tuple is not modified. Internally, Normie works on its own collection, and `get()` returns a fresh list or tuple when the original input was a batch.

The shape is preserved:

| Input | `get()` returns |
| --- | --- |
| `str` | `str` |
| `list[str]` | `list[str]` |
| `tuple[str, ...]` | `tuple[str, ...]` |

Every item in a batch must be a string. Invalid inputs raise `TypeError` with the offending item index included in the message.

### Chain transformations

Every transformation method mutates the current `Normie` instance and returns that same instance. This allows method chaining:

```python
result = (
    Normie("  Crème  BRÛLÉE,   PLEASE!  ")
    .lowercase()
    .diacritics()
    .whitespace()
    .punctuation()
    .get()
)
```

Output:

```text
 creme brulee, please!
```

The order matters. `diacritics()` before a character filter can turn an accented letter into an ASCII letter that the filter will retain. Applying the filter first may remove it instead.

### Get the result

Call `get()` at the end of a chain:

```python
result = Normie("HELLO").lowercase().get()
```

`get()` does not perform an additional transformation. It returns the current text in the original input shape.

## Transformation methods

### `lowercase()`

Converts every character using Python's `str.lower()` behavior.

```python
Normie("MiXeD CaSe").lowercase().get()
```

```text
mixed case
```

Unicode lowercasing follows Python's Unicode database. Some characters can expand or change into multiple code points; for example, lowercasing `İ` produces `i` followed by a combining dot.

### `uppercase()`

Converts every character using Python's `str.upper()` behavior.

```python
Normie("straße").uppercase().get()
```

```text
STRASSE
```

Some Unicode characters have uppercase expansions, so the resulting string is not guaranteed to have the same number of characters as the input.

### `punctuation(characters=None)`

Normalizes spacing around a selected set of punctuation characters. By default, the selected characters are:

```text
, ; : . ? !
```

A space is placed after a punctuation run when another non-whitespace character follows it. Whitespace before punctuation is removed. Trailing punctuation is retained without trailing whitespace.

Before:

```text
one ,two ; three?four !
```

After:

```text
one, two; three? four!
```

Pass a string, list, or tuple to choose a custom character set:

```python
Normie("alpha ;beta|gamma").punctuation(";|").get()
```

```text
alpha; beta| gamma
```

Each entry in a list or tuple must contain exactly one non-whitespace character. Characters are escaped before being placed into the regular expression, so `.` and `[` are treated literally rather than as regex syntax.

An empty selection is a no-op:

```python
Normie("one ,two").punctuation("").get()
```

```text
one ,two
```

Punctuation normalization is a spacing operation, not a grammar checker. It does not decide whether punctuation is appropriate in a sentence or programming language.

### `whitespace()`

Replaces every consecutive run of whitespace with one ordinary space. This includes spaces, tabs, line breaks, carriage returns, and Unicode whitespace recognized by Python's regular-expression engine.

Before:

```text
one     two\t\tthree\n\nfour
```

After:

```text
one two three four
```

Leading and trailing whitespace is not removed. Use `bulk(value, str.strip)` when trimming is desired.

### `diacritics()`

Applies Unicode NFKD normalization and removes all Unicode combining-mark categories (`Mn`, `Mc`, and `Me`). This is useful for simplifying many accented Latin characters and compatibility forms.

Before:

```text
Crème brûlée, naïve, ＡＢＣ, ①
```

After:

```text
Creme brulee, naive, ABC, 1
```

This is not a general transliteration engine. Characters that do not decompose into a base character plus marks are retained. For example, Japanese characters remain Japanese.

## Character filtering

`erase()` and `maintain()` use the same filter modes but do opposite jobs.

### `erase()`

```python
Normie("A1-B2").erase("digit").get()
```

```text
A-B
```

Characters that match the selected mode are replaced with `replace_with`. Whitespace is handled separately and replaced with `blank_with`. Other characters are retained.

### `maintain()`

```python
Normie("A1-B2").maintain("digit").get()
```

```text
12
```

Characters that match the selected mode are retained. Other non-whitespace characters are replaced with `replace_with`, and whitespace is replaced with `blank_with`.

### Signatures

```python
erase(
    mode,
    replace_with="",
    blank_with="",
    custom_characters=None,
    characters=None,
)

maintain(
    mode,
    replace_with="",
    blank_with="",
    custom_characters=None,
    characters=None,
)
```

`replace_with` and `blank_with` can be any strings, including strings containing more than one character. Their defaults are empty strings, so the replaced characters are removed.

### Filter modes

| Mode | Character predicate | Example interpretation |
| --- | --- | --- |
| `"digit"` | `str.isdigit()` | Unicode digit characters. |
| `"alpha"` | `str.isalpha()` | Unicode alphabetic characters. |
| `"alnum"` | `str.isalnum()` | Unicode letters and digits. |
| `"ascii"` | `str.isascii()` | ASCII characters, including ASCII punctuation. |
| `"chars"` | Membership in a character set | The default character set or a supplied `characters` value. |
| `"print"` | `str.isprintable()` | Printable characters. |
| `"custom"` | Membership in `custom_characters` | An explicitly supplied set of accepted characters. |

The names are deliberately short. `print` refers to Python's `str.isprintable()` predicate, not to sending text to a printer. That would be a different sort of utility.

### Examples by mode

Keep digits and replace everything else with an underscore:

```python
Normie("order #A-204").maintain("digit", replace_with="_").get()
```

```text
_______2_0_4
```

Keep only the characters `a`, `b`, and `c`:

```python
Normie("abcxyz cab").maintain(
    "custom",
    custom_characters="abc",
    replace_with="",
    blank_with="",
).get()
```

```text
abccab
```

Erase a selected set of punctuation characters:

```python
Normie("alpha,beta;gamma").erase(
    "chars",
    characters=",;",
).get()
```

```text
alphabetagamma
```

Replace spaces with underscores while keeping letters and digits:

```python
Normie("first name 42").maintain(
    "alnum",
    replace_with="",
    blank_with="_",
).get()
```

```text
firstname_42
```

### `characters` and `custom_characters`

`characters` is used with the `chars` mode. It can be a string, list, or tuple of single-character strings:

```python
Normie("a+b=c").maintain("chars", characters=["+", "="]).get()
```

`custom_characters` is used with the `custom` mode and must be a string:

```python
Normie("a1b2c3").maintain(
    "custom",
    custom_characters="123",
).get()
```

A custom set must be supplied explicitly. Normie does not invent one when the mode is `custom`.

## Obscene-word masking

`obscene()` applies masking only to the words explicitly provided by the caller. The library contains no default word list and does not decide which words should be considered obscene.

```python
obscene(
    words,
    mode,
    sensitive=False,
    character="*",
    gibberish=False,
    constant=None,
)
```

`words` must be a list of non-empty strings. The method matches whole words rather than arbitrary substrings. By default matching is case-insensitive, while visible characters retain their original casing.

### The three modes

| Mode | Rule | Example: `secret` |
| --- | --- | --- |
| `"f*ck"` | Replace the first vowel. If no vowel exists, leave the word unchanged. | `s*cret` |
| `"f**k"` | Preserve the first and last characters and replace the middle. One-character words are fully masked; two-character words keep the first character. | `s****t` |
| `"****"` | Replace the entire matched word. | `******` |

### The `constant` field

`constant` controls how many replacement characters are emitted for each masked region:

- `None` uses the original length of that masked region.
- A non-negative integer uses exactly that many replacement characters.
- `0` removes the masked region entirely.

For a 12-character word such as `confidential`, the full-mask mode behaves like this:

| Call | Result |
| --- | --- |
| `mode="****", constant=None` | `************` |
| `mode="****", constant=3` | `***` |
| `mode="****", constant=0` | Empty string |

The edge-preserving mode applies the same count to its middle region:

| Call | Result |
| --- | --- |
| `mode="f**k", constant=None` | `c**********l` |
| `mode="f**k", constant=3` | `c***l` |
| `mode="f**k", constant=0` | `cl` |

In `"f*ck"`, the masked region is the first vowel, so a fixed constant of `3` replaces that one vowel with three mask characters.

### Custom mask characters

`character` selects the mask character. It must be exactly one non-whitespace character:

```python
Normie("secret").obscene(
    ["secret"],
    "****",
    character="#",
).get()
```

```text
######
```

### Gibberish output

Set `gibberish=True` to use the repeating sequence `&#!?` instead of the selected mask character:

```python
Normie("secret").obscene(
    ["secret"],
    "****",
    gibberish=True,
).get()
```

```text
&#!?&#
```

The generated sequence has the same length as the masked region when `constant=None`, or the requested fixed length when `constant` is an integer. When using `f**k`, the first and last characters remain visible.

### Case sensitivity and boundaries

Case-insensitive matching is the default:

```python
Normie("SECrEt").obscene(["secret"], "f**k").get()
```

```text
S****t
```

Set `sensitive=True` to require the exact spelling and case:

```python
Normie("SECrEt").obscene(
    ["secret"],
    "f**k",
    sensitive=True,
).get()
```

```text
SECrEt
```

Whole-word matching means that a term in `unsecretive` is not replaced when the word list contains only `secret`. Punctuation around a word does not prevent a match. Underscores count as word characters, so `_secret_` is not treated as a standalone occurrence.

## The seven presets

Presets are ordinary functions. Each accepts the same `TextInput` types as `Normie` and returns the same shape. They are starting points, not validators or universal rules.

| Preset | Intended use | Main behavior |
| --- | --- | --- |
| `email()` | Normalize a bare email-address string | Lowercase, remove diacritics, keep a practical email character set. |
| `filename()` | Make a filename component | Lowercase, remove diacritics, replace unsupported characters with underscores. |
| `chatbot()` | Prepare ordinary text for a chatbot | Lowercase, remove diacritics, normalize whitespace and sentence punctuation while retaining technical symbols. |
| `breakup()` | Convert text to clean uppercase text | Uppercase, normalize whitespace and common punctuation. |
| `search()` | Prepare text for search matching | Lowercase, remove diacritics and punctuation, collapse to alphanumeric terms. |
| `slug()` | Create a URL-style slug | Lowercase, remove diacritics, use hyphens between words, preserve existing hyphens. |
| `identifier()` | Create a simple code identifier | Lowercase, remove diacritics, use underscores, prefix an underscore when the result begins with a digit. |

### `email()`

Before:

```text
  Jane.Doe+News@Example.COM  
```

After:

```text
jane.doe+news@example.com
```

It retains a practical set of characters used in email addresses, including dots and plus-addressing. It removes whitespace and unsupported characters.

> [!WARNING]
> `email()` is a normalizer, not an email validator. It does not verify address syntax, domain existence, mailbox ownership, or deliverability. It lowercases the entire address, including the local part, which may be case-sensitive in some mail systems. Use it only when that normalization is appropriate for your application.

### `filename()`

Before:

```text
  Crème brûlée: FINAL?.TXT  
```

After:

```text
creme_brulee_final.txt
```

Spaces and unsupported characters become underscores. Repeated underscores are collapsed, underscores immediately before an extension separator are removed, and leading or trailing dots and underscores are stripped.

`filename()` returns a filename component, not a complete safe filesystem path. It does not check reserved device names, filesystem permissions, path collisions, or whether the resulting name is unique.

### `chatbot()`

Before:

```text
  HELLO ,   WORLD!  Open path/main.py; use x = a+b.  
```

After:

```text
hello, world! open path/main.py; use x = a+b.
```

The preset lowercases and removes diacritics, then collapses whitespace and normalizes commas, semicolons, colons, exclamation marks, and question marks. It intentionally excludes periods from its punctuation-spacing pass to avoid splitting dotted names and file extensions.

It is a convenient text cleanup preset, not a safe universal preprocessor for every model input. Preserve case and code formatting when they carry meaning.

### `breakup()`

Before:

```text
  hello ,   world!  
```

After:

```text
HELLO, WORLD!
```

`breakup()` uppercases text, collapses whitespace, and normalizes the default punctuation set. It is the loud preset. Use responsibly; your terminal already has enough shouting.

### `search()`

Before:

```text
  Café & CRÈME brûlée #42  
```

After:

```text
cafe creme brulee 42
```

It lowercases, removes diacritics, replaces non-alphanumeric characters with spaces, collapses repeated whitespace, and trims the result.

### `slug()`

Before:

```text
  Crème brûlée: The Sequel!  
```

After:

```text
creme-brulee-the-sequel
```

Whitespace becomes hyphens, existing hyphens are retained, repeated hyphens are collapsed, and other unsupported characters are removed.

### `identifier()`

Before:

```text
  42 Café & Cream  
```

After:

```text
_42_cafe_cream
```

It lowercases, removes diacritics, converts unsupported characters and whitespace to underscores, collapses repeated underscores, and adds a leading underscore when the result starts with a digit.

`identifier()` does not check Python keywords, reserved names in other languages, or naming rules for a particular framework. For Python source code, combine it with a keyword check when necessary.

## Bulk transformations

The public `bulk()` helper applies a callable to one string or every string in a list or tuple:

```python
bulk(plaintext, transform)
```

Example with `str.strip`:

```python
from normie import bulk

bulk("  hello  ", str.strip)
bulk(["  one  ", "  two  "], str.strip)
bulk(("  red  ", "  blue  "), str.strip)
```

Results:

```python
"hello"
["one", "two"]
("red", "blue")
```

The input's container type is preserved. The original list is not modified. The transform must be callable and must return a string for every item. Exceptions raised by the transform are allowed to propagate to the caller.

Presets use `bulk()` when they need a final operation such as trimming or collapsing repeated separators. It is public so callers can use the same behavior in their own normalization functions.

### Write a custom preset

A custom preset can be a small function that composes existing operations:

```python
import re

from normie import Normie, TextInput, TextOutput, bulk


def prompt(plaintext: TextInput) -> TextOutput:
    result = (
        Normie(plaintext)
        .lowercase()
        .diacritics()
        .whitespace()
        .punctuation(",;:!?")
        .whitespace()
        .get()
    )
    return bulk(result, str.strip)
```

This has the same behavior as `chatbot()` in the current preset set. The example shows how to combine a `Normie` chain with a final batch operation without duplicating list/tuple handling.

## Reference

### `Normie` methods

| Method | Effect | Returns |
| --- | --- | --- |
| `lowercase()` | Converts text to lowercase. | `Normie` |
| `uppercase()` | Converts text to uppercase. | `Normie` |
| `punctuation(characters=None)` | Normalizes spacing around selected punctuation. | `Normie` |
| `whitespace()` | Collapses consecutive whitespace to one space. | `Normie` |
| `diacritics()` | Applies NFKD and removes combining marks. | `Normie` |
| `erase(mode, ...)` | Replaces characters matching a filter. | `Normie` |
| `maintain(mode, ...)` | Keeps characters matching a filter and replaces the rest. | `Normie` |
| `obscene(words, mode, ...)` | Masks explicitly supplied whole words. | `Normie` |
| `get()` | Returns the normalized text in its original shape. | `str`, `list[str]`, or `tuple[str, ...]` |

### Standalone functions

| Function | Description |
| --- | --- |
| `bulk(plaintext, transform)` | Applies a callable to a string or text batch. |
| `email(plaintext)` | Normalizes a bare email-address string. |
| `filename(plaintext)` | Produces a simplified filename component. |
| `chatbot(plaintext)` | Cleans ordinary chatbot text. |
| `breakup(plaintext)` | Produces cleaned uppercase text. |
| `search(plaintext)` | Produces lowercase alphanumeric search terms. |
| `slug(plaintext)` | Produces a lowercase hyphenated slug. |
| `identifier(plaintext)` | Produces a lowercase underscore-separated identifier. |

### Error handling

`errorstring` is a lowercase class containing static methods that construct the exceptions raised by the library. It is intended for consistent error construction and inspection, rather than as a replacement for Python's exception types.

Typical failures include:

| Situation | Exception |
| --- | --- |
| Constructor receives a value other than `str`, `list[str]`, or `tuple[str, ...]`. | `TypeError` |
| A batch contains a non-string item. | `TypeError` |
| A filter mode is not recognized. | `ValueError` |
| `custom` mode has no `custom_characters`. | `ValueError` |
| An obscene word is empty or contains whitespace. | `ValueError` |
| An obscene option has the wrong type. | `TypeError` |
| `constant` is negative. | `ValueError` |

Errors are raised rather than silently coercing invalid types. In particular, booleans are not accepted as integers for the `constant` field, even though `bool` is a subclass of `int` in Python.

## Examples

### Normalize a batch of incoming prompts

```python
from normie import chatbot

incoming = [
    "  WHAT IS Café?  ",
    "Explain   x = y+1; please!",
    "HELLO\nWORLD",
]

prompts = chatbot(incoming)
```

Output:

```python
[
    "what is cafe?",
    "explain x = y+1; please!",
    "hello world",
]
```

### Prepare filenames

```python
from normie import filename

names = filename([
    "Quarterly Report (Final).PDF",
    "Résumé: Draft 2.docx",
    "backup///old file.tar.gz",
])
```

Output:

```python
[
    "quarterly_report_final.pdf",
    "resume_draft_2.docx",
    "backup_old_file.tar.gz",
]
```

### Build a custom identifier

```python
from normie import Normie, bulk

value = Normie("  2026 / Résumé Report  ").lowercase().diacritics().whitespace().get()
identifier = bulk(value, str.strip)
identifier = Normie(identifier).maintain(
    "custom",
    custom_characters="abcdefghijklmnopqrstuvwxyz0123456789_",
    replace_with="_",
    blank_with="_",
).get()
identifier = bulk(identifier, lambda text: re.sub(r"_+", "_", text).strip("_"))
identifier = bulk(
    identifier,
    lambda text: f"_{text}" if text and text[0].isdigit() else text,
)

print(identifier)
```

Output:

```text
_2026_resume_report
```

For a reusable identifier, prefer the built-in `identifier()` preset; this longer example shows the individual steps.

### Mask selected terms in a batch

```python
from normie import Normie

messages = Normie([
    "The secret is confidential.",
    "This message is public.",
])

messages.obscene(
    ["secret", "confidential"],
    "f**k",
    character="*",
    constant=3,
)

print(messages.get())
```

Output:

```python
[
    "t***t is c***l.",
    "This message is public.",
]
```

Only the supplied terms are matched. There is no implicit vocabulary and no hidden default list.

## Good to know

> [!NOTE]
> Normie is a text transformation library. It does not promise that transformed content is semantically equivalent to the original.

- `lowercase()` and `uppercase()` follow Python's Unicode case conversion and may change string length.
- `diacritics()` uses compatibility decomposition, so it can transform more than accent marks alone, such as full-width Latin characters and circled digits.
- `whitespace()` collapses whitespace but does not trim it.
- `punctuation()` changes spacing; it does not parse sentences, source code, URLs, or mathematical notation.
- `erase()` and `maintain()` use Python's Unicode character predicates, except `ascii`, which selects ASCII code points.
- `obscene()` matches whole words and only masks the terms passed to it. It is not a moderation classifier or a substitute for context-aware content moderation.
- `email()` does not validate addresses and intentionally lowercases the complete input.
- `filename()` creates a simplified filename component, not a guaranteed portable or collision-free filesystem name.
- `identifier()` does not check language keywords or framework-specific reserved names.
- Presets accept `str`, `list[str]`, and `tuple[str, ...]`; list and tuple shape is retained.

## Design notes

Normie keeps the primitive operations small and explicit. A chain describes exactly which transformations run and in which order. The caller chooses whether to lowercase, remove diacritics, collapse whitespace, filter characters, or mask selected words.

The seven presets cover common starting points without hiding the underlying operations. `email()` and `filename()` prepare common identifiers, `chatbot()` and `breakup()` target human-facing text, and `search()`, `slug()`, and `identifier()` produce compact machine-oriented forms.

`bulk()` is a public companion rather than an implementation detail. It handles the repetitive part of applying a final string operation to a batch while preserving whether the caller supplied a list or tuple.

There is no automatic obscenity dictionary, no network dependency, and no attempt to infer what the caller considers meaningful. Normie provides the transformations; the application remains responsible for choosing them.

The intended workflow is straightforward:

1. Start with `Normie(text)` or one of the seven presets.
2. Chain the exact transformations the task requires.
3. Call `get()` to retrieve the result.
4. Use `bulk()` for custom final steps across a batch.

**A small text utility should make normalization explicit, predictable, and easy to audit. That is the point.**

## Tests

The project includes a standard-library `unittest` suite covering construction, bulk handling, every transformation, every filter mode, the three obscene modes, `constant`, matching boundaries, validation failures, and all seven presets.

Run the suite from the project root:

```bash
python -m unittest discover -v
```

No third-party test dependency is required.
