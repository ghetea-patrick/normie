from __future__ import annotations

import re
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass
from typing import Literal


type TextInput = str | list[str] | tuple[str, ...]
type TextOutput = str | list[str] | tuple[str, ...]
type CharacterMode = Literal["digit", "alpha", "alnum", "ascii", "chars", "print", "custom"]
type ObsceneMode = Literal["f*ck", "f**k", "****"]

_DEFAULT_PUNCTUATION = ",;:.?!"
_DEFAULT_CHARACTERS = r"!@#$%^&*()-_=+[]{};:'\",.<>?/\\|`~"
_FILENAME_CHARACTERS = "abcdefghijklmnopqrstuvwxyz0123456789._-"
_IDENTIFIER_CHARACTERS = "abcdefghijklmnopqrstuvwxyz0123456789_"
_SLUG_CHARACTERS = "abcdefghijklmnopqrstuvwxyz0123456789-"
_EMAIL_CHARACTERS = "abcdefghijklmnopqrstuvwxyz0123456789.!#$%&'*+-/=?^_`{|}~@"
_GIBBERISH_CHARACTERS = "&#!?"
_MODES = ("digit", "alpha", "alnum", "ascii", "chars", "print", "custom")
_OBSCENE_MODES = ("f*ck", "f**k", "****")
_VOWELS = frozenset("aeiou")


@dataclass
class errorstring:
    @staticmethod
    def plaintext_type(value: object) -> TypeError:
        return TypeError(
            "Normie expects plaintext to be a string, list of strings, or tuple of strings; "
            f"received {type(value).__name__}."
        )

    @staticmethod
    def plaintext_item_type(index: int, value: object) -> TypeError:
        return TypeError(
            f"Every plaintext item must be a string; item at index {index} is "
            f"{type(value).__name__}."
        )

    @staticmethod
    def characters_type(parameter: str, value: object) -> TypeError:
        return TypeError(
            f"'{parameter}' must be a string, list of single-character strings, or "
            f"tuple of single-character strings; received {type(value).__name__}."
        )

    @staticmethod
    def character_item_type(parameter: str, index: int, value: object) -> TypeError:
        return TypeError(
            f"Every item in '{parameter}' must be a string; item at index {index} is "
            f"{type(value).__name__}."
        )

    @staticmethod
    def character_item_size(parameter: str, index: int, value: str) -> ValueError:
        return ValueError(
            f"Every item in '{parameter}' must contain exactly one character; "
            f"item at index {index} contains {len(value)}."
        )

    @staticmethod
    def character_whitespace(parameter: str, value: str) -> ValueError:
        return ValueError(f"'{parameter}' cannot contain whitespace characters: {value!r}.")

    @staticmethod
    def mode_type(value: object) -> TypeError:
        return TypeError(f"mode must be a string, not {type(value).__name__}.")

    @staticmethod
    def mode_value(value: str) -> ValueError:
        available = ", ".join(f"'{mode}'" for mode in _MODES)
        return ValueError(f"Unsupported character mode '{value}'. Expected one of: {available}.")

    @staticmethod
    def custom_characters_missing() -> ValueError:
        return ValueError("'custom_characters' must be provided when mode is 'custom'.")

    @staticmethod
    def custom_characters_type(value: object) -> TypeError:
        return TypeError(
            "'custom_characters' must be a string; "
            f"received {type(value).__name__}."
        )

    @staticmethod
    def replacement_type(parameter: str, value: object) -> TypeError:
        return TypeError(f"'{parameter}' must be a string, not {type(value).__name__}.")

    @staticmethod
    def bulk_function_type(value: object) -> TypeError:
        return TypeError(f"'transform' must be callable, not {type(value).__name__}.")

    @staticmethod
    def bulk_result_type(index: int, value: object) -> TypeError:
        return TypeError(
            f"The transform must return a string; result at index {index} is "
            f"{type(value).__name__}."
        )

    @staticmethod
    def obscene_words_type(value: object) -> TypeError:
        return TypeError(f"'words' must be a list of strings, not {type(value).__name__}.")

    @staticmethod
    def obscene_word_type(index: int, value: object) -> TypeError:
        return TypeError(
            f"Every item in 'words' must be a string; item at index {index} is "
            f"{type(value).__name__}."
        )

    @staticmethod
    def obscene_word_empty(index: int) -> ValueError:
        return ValueError(f"The word at index {index} cannot be empty.")

    @staticmethod
    def obscene_word_whitespace(index: int, value: str) -> ValueError:
        return ValueError(
            f"The word at index {index} cannot contain whitespace characters: {value!r}."
        )

    @staticmethod
    def obscene_mode_type(value: object) -> TypeError:
        return TypeError(f"'mode' must be a string, not {type(value).__name__}.")

    @staticmethod
    def obscene_mode_value(value: str) -> ValueError:
        available = ", ".join(f"'{mode}'" for mode in _OBSCENE_MODES)
        return ValueError(f"Unsupported obscene mode '{value}'. Expected one of: {available}.")

    @staticmethod
    def boolean_type(parameter: str, value: object) -> TypeError:
        return TypeError(f"'{parameter}' must be a boolean, not {type(value).__name__}.")

    @staticmethod
    def obscene_character_type(value: object) -> TypeError:
        return TypeError(f"'character' must be a string, not {type(value).__name__}.")

    @staticmethod
    def obscene_character_size(value: str) -> ValueError:
        return ValueError(
            "'character' must contain exactly one non-whitespace character; "
            f"received {len(value)}."
        )

    @staticmethod
    def obscene_character_whitespace(value: str) -> ValueError:
        return ValueError("'character' cannot be a whitespace character.")

    @staticmethod
    def obscene_constant_type(value: object) -> TypeError:
        return TypeError(
            "'constant' must be a non-negative integer or None; "
            f"received {type(value).__name__}."
        )

    @staticmethod
    def obscene_constant_value(value: int) -> ValueError:
        return ValueError(f"'constant' cannot be negative; received {value}.")



def bulk(plaintext: TextInput, transform: Callable[[str], str]) -> TextOutput:
    if not callable(transform):
        raise errorstring.bulk_function_type(transform)

    if isinstance(plaintext, str):
        result = transform(plaintext)
        if not isinstance(result, str):
            raise errorstring.bulk_result_type(0, result)
        return result

    if isinstance(plaintext, list | tuple):
        for index, value in enumerate(plaintext):
            if not isinstance(value, str):
                raise errorstring.plaintext_item_type(index, value)

        result: list[str] = []
        for index, value in enumerate(plaintext):
            item = transform(value)
            if not isinstance(item, str):
                raise errorstring.bulk_result_type(index, item)
            result.append(item)

        return result if isinstance(plaintext, list) else tuple(result)

    raise errorstring.plaintext_type(plaintext)


class Normie:
    def __init__(self, plaintext: TextInput) -> None:
        if isinstance(plaintext, str):
            self._texts = [plaintext]
            self._bulk_kind: str | None = None
            return

        if isinstance(plaintext, list | tuple):
            for index, value in enumerate(plaintext):
                if not isinstance(value, str):
                    raise errorstring.plaintext_item_type(index, value)
            self._texts = list(plaintext)
            self._bulk_kind = "list" if isinstance(plaintext, list) else "tuple"
            return

        raise errorstring.plaintext_type(plaintext)

    def _map(self, transform: Callable[[str], str]) -> Normie:
        self._texts = [transform(text) for text in self._texts]
        return self

    @staticmethod
    def _characters(
        characters: str | list[str] | tuple[str, ...] | None,
        parameter: str,
        default: str,
    ) -> tuple[str, ...]:
        if characters is None:
            values = tuple(default)
        elif isinstance(characters, str):
            values = tuple(characters)
        elif isinstance(characters, list | tuple):
            values_list: list[str] = []
            for index, value in enumerate(characters):
                if not isinstance(value, str):
                    raise errorstring.character_item_type(parameter, index, value)
                if len(value) != 1:
                    raise errorstring.character_item_size(parameter, index, value)
                values_list.append(value)
            values = tuple(values_list)
        else:
            raise errorstring.characters_type(parameter, characters)

        for character in values:
            if character.isspace():
                raise errorstring.character_whitespace(parameter, character)

        return tuple(dict.fromkeys(values))

    @staticmethod
    def _validate_replacement(parameter: str, value: str) -> None:
        if not isinstance(value, str):
            raise errorstring.replacement_type(parameter, value)

    @staticmethod
    def _predicate(
        mode: str,
        custom_characters: str | None,
        characters: str | None,
    ) -> Callable[[str], bool]:
        if not isinstance(mode, str):
            raise errorstring.mode_type(mode)
        if mode not in _MODES:
            raise errorstring.mode_value(mode)

        if mode == "digit":
            return str.isdigit
        if mode == "alpha":
            return str.isalpha
        if mode == "alnum":
            return str.isalnum
        if mode == "ascii":
            return str.isascii
        if mode == "print":
            return str.isprintable
        if mode == "chars":
            selected = _DEFAULT_CHARACTERS if characters is None else characters
            if not isinstance(selected, str):
                raise errorstring.characters_type("characters", selected)
            return lambda character: character in selected

        if custom_characters is None:
            raise errorstring.custom_characters_missing()
        if not isinstance(custom_characters, str):
            raise errorstring.custom_characters_type(custom_characters)
        return lambda character: character in custom_characters

    @staticmethod
    def _vowel(character: str) -> bool:
        decomposed = unicodedata.normalize("NFKD", character).casefold()
        return bool(decomposed) and decomposed[0] in _VOWELS

    @staticmethod
    def _mask(length: int, character: str, gibberish: bool, constant: int | None) -> str:
        count = length if constant is None else constant
        if gibberish:
            return "".join(
                _GIBBERISH_CHARACTERS[index % len(_GIBBERISH_CHARACTERS)]
                for index in range(count)
            )
        return character * count

    @staticmethod
    def _obscene_word(
        word: str,
        mode: ObsceneMode,
        character: str,
        gibberish: bool,
        constant: int | None,
    ) -> str:
        if mode == "f*ck":
            index = next(
                (index for index, value in enumerate(word) if Normie._vowel(value)),
                None,
            )
            if index is None:
                return word
            mask = Normie._mask(1, character, gibberish, constant)
            return word[:index] + mask + word[index + 1:]

        if mode == "f**k":
            if len(word) == 1:
                start, end = 0, 1
            elif len(word) == 2:
                start, end = 1, 2
            else:
                start, end = 1, len(word) - 1
            mask = Normie._mask(end - start, character, gibberish, constant)
            return word[:start] + mask + word[end:]

        return Normie._mask(len(word), character, gibberish, constant)

    def lowercase(self) -> Normie:
        return self._map(str.lower)

    def uppercase(self) -> Normie:
        return self._map(str.upper)

    def punctuation(
        self,
        characters: str | list[str] | tuple[str, ...] | None = None,
    ) -> Normie:
        selected = self._characters(characters, "characters", _DEFAULT_PUNCTUATION)
        if not selected:
            return self

        escaped = re.escape("".join(selected))
        pattern = rf"([{escaped}]+)"

        def normalize(text: str) -> str:
            text = re.sub(rf"\s*{pattern}\s*(?=\S)", r"\1 ", text)
            return re.sub(rf"\s*{pattern}\s*$", r"\1", text)

        return self._map(normalize)

    def whitespace(self) -> Normie:
        return self._map(lambda text: re.sub(r"\s+", " ", text))

    def diacritics(self) -> Normie:
        def normalize(text: str) -> str:
            decomposed = unicodedata.normalize("NFKD", text)
            return "".join(
                character
                for character in decomposed
                if not unicodedata.category(character).startswith("M")
            )

        return self._map(normalize)

    def erase(
        self,
        mode: CharacterMode,
        replace_with: str = "",
        blank_with: str = "",
        custom_characters: str | None = None,
        characters: str | None = None,
    ) -> Normie:
        self._validate_replacement("replace_with", replace_with)
        self._validate_replacement("blank_with", blank_with)
        predicate = self._predicate(mode, custom_characters, characters)

        def normalize(text: str) -> str:
            result: list[str] = []
            for character in text:
                if character.isspace():
                    result.append(blank_with)
                elif predicate(character):
                    result.append(replace_with)
                else:
                    result.append(character)
            return "".join(result)

        return self._map(normalize)

    def maintain(
        self,
        mode: CharacterMode,
        replace_with: str = "",
        blank_with: str = "",
        custom_characters: str | None = None,
        characters: str | None = None,
    ) -> Normie:
        self._validate_replacement("replace_with", replace_with)
        self._validate_replacement("blank_with", blank_with)
        predicate = self._predicate(mode, custom_characters, characters)

        def normalize(text: str) -> str:
            result: list[str] = []
            for character in text:
                if predicate(character):
                    result.append(character)
                elif character.isspace():
                    result.append(blank_with)
                else:
                    result.append(replace_with)
            return "".join(result)

        return self._map(normalize)

    def obscene(
        self,
        words: list[str],
        mode: ObsceneMode,
        sensitive: bool = False,
        character: str = "*",
        gibberish: bool = False,
        constant: int | None = None,
    ) -> Normie:
        if not isinstance(words, list):
            raise errorstring.obscene_words_type(words)

        for index, word in enumerate(words):
            if not isinstance(word, str):
                raise errorstring.obscene_word_type(index, word)
            if not word:
                raise errorstring.obscene_word_empty(index)
            if any(value.isspace() for value in word):
                raise errorstring.obscene_word_whitespace(index, word)

        if not isinstance(mode, str):
            raise errorstring.obscene_mode_type(mode)
        if mode not in _OBSCENE_MODES:
            raise errorstring.obscene_mode_value(mode)
        if not isinstance(sensitive, bool):
            raise errorstring.boolean_type("sensitive", sensitive)
        if not isinstance(gibberish, bool):
            raise errorstring.boolean_type("gibberish", gibberish)
        if not isinstance(character, str):
            raise errorstring.obscene_character_type(character)
        if len(character) != 1:
            raise errorstring.obscene_character_size(character)
        if character.isspace():
            raise errorstring.obscene_character_whitespace(character)
        if constant is not None:
            if isinstance(constant, bool) or not isinstance(constant, int):
                raise errorstring.obscene_constant_type(constant)
            if constant < 0:
                raise errorstring.obscene_constant_value(constant)

        if not words:
            return self

        selected = sorted(set(words), key=len, reverse=True)
        alternatives = "|".join(re.escape(word) for word in selected)
        flags = 0 if sensitive else re.IGNORECASE
        pattern = re.compile(rf"(?<!\w)(?:{alternatives})(?!\w)", flags)

        def normalize(text: str) -> str:
            return pattern.sub(
                lambda match: self._obscene_word(
                    match.group(),
                    mode,
                    character,
                    gibberish,
                    constant,
                ),
                text,
            )

        return self._map(normalize)

    def get(self) -> TextOutput:
        if self._bulk_kind == "list":
            return list(self._texts)
        if self._bulk_kind == "tuple":
            return tuple(self._texts)
        return self._texts[0]


def email(plaintext: TextInput) -> TextOutput:
    return Normie(plaintext).lowercase().diacritics().maintain(
        "custom",
        replace_with="",
        blank_with="",
        custom_characters=_EMAIL_CHARACTERS,
    ).get()


def filename(plaintext: TextInput) -> TextOutput:
    result = (
        Normie(plaintext)
        .lowercase()
        .diacritics()
        .whitespace()
        .maintain(
            "custom",
            replace_with="_",
            blank_with="_",
            custom_characters=_FILENAME_CHARACTERS,
        )
        .get()
    )
    return bulk(
        result,
        lambda text: re.sub(r"_+(?=\.)", "", re.sub(r"_+", "_", text)).strip(" ._"),
    )


def chatbot(plaintext: TextInput) -> TextOutput:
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


def breakup(plaintext: TextInput) -> TextOutput:
    result = (
        Normie(plaintext)
        .uppercase()
        .whitespace()
        .punctuation()
        .whitespace()
        .get()
    )
    return bulk(result, str.strip)


def search(plaintext: TextInput) -> TextOutput:
    result = (
        Normie(plaintext)
        .lowercase()
        .diacritics()
        .maintain("alnum", replace_with=" ", blank_with=" ")
        .whitespace()
        .get()
    )
    return bulk(result, str.strip)


def slug(plaintext: TextInput) -> TextOutput:
    result = (
        Normie(plaintext)
        .lowercase()
        .diacritics()
        .whitespace()
        .maintain(
            "custom",
            replace_with="",
            blank_with="-",
            custom_characters=_SLUG_CHARACTERS,
        )
        .get()
    )
    return bulk(result, lambda text: re.sub(r"-+", "-", text).strip("-"))


def identifier(plaintext: TextInput) -> TextOutput:
    normalized = Normie(plaintext).lowercase().diacritics().whitespace().get()
    normalized = bulk(normalized, str.strip)
    result = Normie(normalized).maintain(
        "custom",
        replace_with="_",
        blank_with="_",
        custom_characters=_IDENTIFIER_CHARACTERS,
    ).get()
    result = bulk(result, lambda text: re.sub(r"_+", "_", text).strip("_"))
    return bulk(
        result,
        lambda text: f"_{text}" if text and text[0].isdigit() else text,
    )


__all__ = [
    "CharacterMode",
    "Normie",
    "ObsceneMode",
    "TextInput",
    "TextOutput",
    "breakup",
    "bulk",
    "chatbot",
    "email",
    "errorstring",
    "filename",
    "identifier",
    "search",
    "slug",
]
