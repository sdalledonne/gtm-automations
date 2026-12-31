"""Parse, check and write spintax in the Instantly format: {{RANDOM | a | b}}."""
import re

VARIABLE = re.compile(r"\{\{\s*\w+\s*\}\}")
# Illustrative list, extend it with the words your own domains struggle with.
SPAM_WORDS = ("100% free", "act now", "guarantee", "risk-free", "no obligation",
              "click here", "limited time", "winner")


def split(text):
    """Split into ("text", str) and ("spin", [options]) parts. Variables stay as text."""
    parts, errors, buffer = [], [], ""
    i = 0
    while i < len(text):
        variable = VARIABLE.match(text, i)
        if variable:
            buffer += variable.group()
            i = variable.end()
        elif text.startswith("{{", i):
            end = closing(text, i)
            if end is None:
                errors.append(f"unclosed block: {text[i:i + 30]!r}")
                buffer += text[i:]
                break
            body = text[i + 2:end]
            keyword, *options = body.split("|")
            if keyword.strip() != "RANDOM":
                errors.append(f"block without the RANDOM keyword: {body[:30]!r}")
                buffer += text[i:end + 2]
            else:
                options = [o.strip() for o in options]
                if "{{RANDOM" in body.replace(" ", ""):
                    errors.append(f"nested block: {body[:30]!r}")
                if len(options) < 2:
                    errors.append(f"block needs at least two options: {body[:30]!r}")
                if "" in options:
                    errors.append(f"empty option: {body[:30]!r}")
                if len(set(options)) != len(options):
                    errors.append(f"duplicate option: {body[:30]!r}")
                parts += [("text", buffer), ("spin", options or [""])]
                buffer = ""
            i = end + 2
        elif text[i] in "{}":
            errors.append(f"stray brace at position {i}")
            buffer += text[i]
            i += 1
        else:
            buffer += text[i]
            i += 1
    parts.append(("text", buffer))
    return parts, errors


def closing(text, start):
    depth, i = 0, start
    while i < len(text) - 1:
        pair = text[i:i + 2]
        if pair == "{{":
            depth += 1
            i += 2
        elif pair == "}}":
            depth -= 1
            if depth == 0:
                return i
            i += 2
        else:
            i += 1
    return None


def paths(parts):
    """Every option at least once: all first options, all second options, and so on."""
    width = max((len(v) for kind, v in parts if kind == "spin"), default=1)
    return ["".join(v if kind == "text" else v[n % len(v)] for kind, v in parts)
            for n in range(width)]


def check(text):
    parts, errors = split(text)
    combinations = 1
    for kind, value in parts:
        if kind == "spin":
            combinations *= len(value)
    everything = " ".join(v if kind == "text" else " ".join(v) for kind, v in parts).lower()
    spam = [w for w in SPAM_WORDS
            if re.search(rf"(?<!\w){re.escape(w)}(?!\w)", everything)]
    return {"errors": errors, "spam": spam, "combinations": combinations, "paths": paths(parts)}


def spin(text, variants):
    """Turn known phrases into spintax. Existing blocks and variables are left alone."""
    lookup = {k.lower(): v for k, v in variants.items()}
    if not lookup:
        return text
    phrases = "|".join(re.escape(k) for k in sorted(lookup, key=len, reverse=True))
    pattern = re.compile(rf"(?<!\w)(?:{phrases})(?!\w)", re.IGNORECASE)

    def block(match):
        found = match.group()
        options = [found] + lookup[found.lower()]
        if found[0].isupper():
            options = [o[0].upper() + o[1:] for o in options]
        return "{{RANDOM | " + " | ".join(options) + "}}"

    out, last, i = "", 0, 0
    while i < len(text):
        if text.startswith("{{", i):
            end = closing(text, i)
            if end is not None:
                out += pattern.sub(block, text[last:i]) + text[i:end + 2]
                i = last = end + 2
                continue
        i += 1
    return out + pattern.sub(block, text[last:])
