"""Read word timings and group them into captions.

Input is a JSON list like:
    [{"w": "Hello", "s": 0.21, "e": 0.48, "k": true}, ...]
where "s" and "e" are the start and end of the word in seconds,
and "k" marks a key word to highlight (optional).
"""
import json
from dataclasses import dataclass


@dataclass
class Word:
    text: str
    start: float
    end: float
    key: bool = False


@dataclass
class Caption:
    words: list

    @property
    def text(self):
        return " ".join(w.text for w in self.words)

    @property
    def start(self):
        return self.words[0].start

    @property
    def end(self):
        return self.words[-1].end


def load_words(path):
    with open(path, encoding="utf-8") as f:
        raw = json.load(f)

    words = []
    for number, item in enumerate(raw, 1):
        try:
            word = Word(str(item["w"]).strip(), float(item["s"]), float(item["e"]),
                        bool(item.get("k", False)))
        except (KeyError, TypeError, ValueError):
            raise ValueError(f"word {number} needs 'w', 's' and 'e': {item!r}")
        if word.end < word.start:
            raise ValueError(f"word {number} ends before it starts: {item!r}")
        if word.text:
            words.append(word)

    return sorted(words, key=lambda w: w.start)


def group(words, max_words=4, max_chars=30, max_pause=0.5):
    """Start a new caption after punctuation, after a pause,
    or when the current one is getting long."""
    captions = []
    current = []

    for word in words:
        if current:
            last = current[-1]
            length = len(Caption(current).text) + 1 + len(word.text)
            if (
                last.text.endswith((".", ",", "?", "!", "।"))
                or word.start - last.end > max_pause
                or len(current) >= max_words
                or length > max_chars
            ):
                captions.append(Caption(current))
                current = []
        current.append(word)

    if current:
        captions.append(Caption(current))
    return captions
