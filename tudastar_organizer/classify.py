import os
import re
import unicodedata

from .extract import extract_text
from .manifest import read_manifest, write_manifest
from .rules import CATEGORY_KEYWORDS, SUBCATEGORY_KEYWORDS
from .taxonomy import CATEGORIES

UNCLASSIFIED = "99_BESOROLATLAN"


def fold(text):
    decomposed = unicodedata.normalize("NFKD", text)
    stripped = "".join(char for char in decomposed if not unicodedata.combining(char))
    return stripped.casefold()


def matching_keywords(keywords, text):
    hits = []
    for keyword in keywords:
        folded = fold(keyword)
        if not folded:
            continue
        if len(folded) <= 3:
            pattern = r"(?<![a-z0-9])" + re.escape(folded) + r"(?![a-z0-9])"
            if re.search(pattern, text):
                hits.append(keyword)
        elif folded in text:
            hits.append(keyword)
    return hits


def score_keywords(keywords, name_text, content_text):
    name_hits = matching_keywords(keywords, name_text)
    content_hits = matching_keywords(keywords, content_text)
    return 3 * len(name_hits) + len(content_hits), name_hits, content_hits


def choose_category(name_text, content_text):
    scores = []
    for category, keywords in CATEGORY_KEYWORDS.items():
        score = score_keywords(keywords, name_text, content_text)[0]
        scores.append((score, category))
    scores.sort(key=lambda item: item[0], reverse=True)
    best_score, best_category = scores[0]
    if best_score == 0:
        return UNCLASSIFIED, 0, [], []
    _, name_hits, content_hits = score_keywords(
        CATEGORY_KEYWORDS[best_category], name_text, content_text
    )
    return best_category, best_score, name_hits, content_hits


def _category_children(category_name):
    for category in CATEGORIES:
        if category.name == category_name:
            return category.children
    return ()


def choose_subcategory(category_name, name_text, content_text):
    children = _category_children(category_name)
    if not children:
        return ""
    best_name = None
    best_score = 0
    for child in children:
        keywords = SUBCATEGORY_KEYWORDS.get((category_name, child.name), ())
        score = score_keywords(keywords, name_text, content_text)[0]
        if score > best_score:
            best_score = score
            best_name = child.name
    if best_name is not None:
        return best_name
    names = [child.name for child in children]
    if "Általános" in names:
        return "Általános"
    if "Egyéb" in names:
        return "Egyéb"
    return names[0]


def _indoklas(name_hits, content_hits, error):
    parts = []
    if name_hits:
        parts.append("Név/útvonal jelöltek: " + ", ".join(name_hits[:5]))
    else:
        parts.append("Név/útvonal jelöltek: nincs")
    if content_hits:
        parts.append(
            "tartalom megerősítés: "
            + ", ".join(content_hits[:5])
            + f" ({len(content_hits)} találat)"
        )
    else:
        parts.append("tartalom megerősítés: nincs")
    text = "; ".join(parts) + "."
    if error:
        text = f"A tartalom nem olvasható: {error}. " + text
    return text


def _flags(category, name_hits, content_hits, error):
    flags = []
    if category == UNCLASSIFIED:
        flags.append("BESOROLATLAN")
    low_confidence = category == UNCLASSIFIED or not content_hits
    if low_confidence:
        flags.append("ALACSONY_BIZONYOSSAG")
    if error:
        flags.append("OLVASHATATLAN")
    return ",".join(flags)


def classify_file(row, source_root, dest_root):
    source_path = row["forras_utvonal"]
    try:
        relative = os.path.relpath(source_path, source_root)
    except ValueError:
        relative = os.path.basename(source_path)
    name_text = fold(relative.replace("\\", " / "))

    text, error = extract_text(source_path)
    content_text = fold(text or "")[:60000]

    category, _score, name_hits, content_hits = choose_category(
        name_text, content_text
    )
    subcategory = choose_subcategory(category, name_text, content_text)

    if category == UNCLASSIFIED:
        subcategory = ""
        suggestion = ""
        for score, candidate in sorted(
            (
                (score_keywords(keywords, name_text, content_text)[0], name)
                for name, keywords in CATEGORY_KEYWORDS.items()
                if name != UNCLASSIFIED
            ),
            reverse=True,
        ):
            if score > 0:
                suggestion = candidate
                break
        row["megjegyzes"] = (
            f"Legjobb javaslat: {suggestion}." if suggestion else "Nincs egyértelmű javaslat."
        )
    else:
        row["megjegyzes"] = ""

    basename = os.path.basename(source_path)
    parts = [dest_root, category]
    if subcategory:
        parts.append(subcategory)
    parts.append(basename)

    row["kategoria"] = category
    row["alkategoria"] = subcategory
    row["cel_utvonal"] = os.path.join(*parts)
    row["indoklas"] = _indoklas(name_hits, content_hits, error)
    row["zaszlo"] = _flags(category, name_hits, content_hits, error)
    return row


def classify(source, dest, manifest_path):
    rows = read_manifest(manifest_path)
    source_root = os.path.abspath(source)
    dest_root = os.path.abspath(dest)
    for row in rows:
        classify_file(row, source_root, dest_root)
    write_manifest(manifest_path, rows)

    counts = {}
    for row in rows:
        counts[row["kategoria"]] = counts.get(row["kategoria"], 0) + 1
    unreadable = sum(1 for row in rows if "OLVASHATATLAN" in row["zaszlo"])
    unclassified = counts.get(UNCLASSIFIED, 0)
    return {
        "total": len(rows),
        "unreadable": unreadable,
        "unclassified": unclassified,
        "counts": counts,
    }
