import os
import re
import unicodedata

from .archive import archive_text, is_archive
from .extract import extract_text
from .manifest import read_manifest, write_manifest
from .media import is_audio_video, is_design, is_image, is_media, media_metadata, ocr_text
from .rules import CATEGORY_KEYWORDS, SUBCATEGORY_KEYWORDS
from .taxonomy import CATEGORIES

UNCLASSIFIED = "99_BESOROLATLAN"
MEDIA_CATEGORY = "13_MEDIA"
BRANDING_CATEGORY = "08_INTEZMENYI_ADATOK_ES_ARCULAT"
BRANDING_SUBCATEGORY = "Arculati anyagok"
BRANDING_KEYWORDS = (
    "arculat",
    "logo",
    "brand",
    "design",
    "szinvilag",
    "tipografia",
    "emblema",
)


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


def _indoklas(name_hits, content_hits, error, evidence=()):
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
    if evidence:
        text += " Kiegészítő forrás: " + ", ".join(evidence) + "."
    if error:
        text = f"A tartalom nem olvasható: {error}. " + text
    return text


def _flags(category, content_hits, error):
    flags = []
    if category == UNCLASSIFIED:
        flags.append("BESOROLATLAN")
    if category == UNCLASSIFIED or not content_hits:
        flags.append("ALACSONY_BIZONYOSSAG")
    if error:
        flags.append("OLVASHATATLAN")
    return flags


def _merge_flags(*flag_lists):
    merged = []
    for flags in flag_lists:
        for flag in flags:
            if flag and flag not in merged:
                merged.append(flag)
    return ",".join(merged)


def _relative_name(source_path, source_root):
    try:
        relative = os.path.relpath(source_path, source_root)
    except ValueError:
        relative = os.path.basename(source_path)
    return fold(relative.replace("\\", " / "))


def _basename(path):
    return os.path.basename(str(path))


def _set_target(row, dest_root, category, subcategory):
    parts = [dest_root, category]
    if subcategory:
        parts.append(subcategory)
    parts.append(_basename(row["forras_utvonal"]))
    row["kategoria"] = category
    row["alkategoria"] = subcategory
    row["cel_utvonal"] = os.path.join(*parts)


def _suggestion(name_text, content_text):
    candidates = []
    for category, keywords in CATEGORY_KEYWORDS.items():
        if category == UNCLASSIFIED:
            continue
        score = score_keywords(keywords, name_text, content_text)[0]
        if score > 0:
            candidates.append((score, category))
    if not candidates:
        return ""
    candidates.sort(key=lambda item: item[0], reverse=True)
    return candidates[0][1]


def _branding_copy(row, dest_root):
    row["tobb_kategoria"] = "igen"
    row["zaszlo"] = _merge_flags(row["zaszlo"].split(","), ["TOBB_KATEGORIA"])
    extra = dict(row)
    extra["indoklas"] = (
        "Arculati design-fájl: másolat készül az intézményi arculat kategóriába. "
        + row["indoklas"]
    )
    extra["allapot"] = ""
    extra["zaszlo"] = "TOBB_KATEGORIA"
    _set_target(extra, dest_root, BRANDING_CATEGORY, BRANDING_SUBCATEGORY)
    return extra


def _name_category_candidates(name_text):
    candidates = []
    for category, keywords in CATEGORY_KEYWORDS.items():
        if category == UNCLASSIFIED:
            continue
        hits = matching_keywords(keywords, name_text)
        if hits:
            candidates.append((3 * len(hits), category))
    candidates.sort(key=lambda item: item[0], reverse=True)
    return candidates


def _extra_categories(row, name_text, content_text, dest_root):
    extras = []
    categories = {row["kategoria"]}
    for _score, category in _name_category_candidates(name_text):
        if category in categories or category == MEDIA_CATEGORY:
            continue
        subcategory = choose_subcategory(category, name_text, content_text)
        extra = dict(row)
        extra["tobb_kategoria"] = "igen"
        extra["allapot"] = ""
        extra["indoklas"] = (
            "Többkategóriás kanonikus dokumentum: a név több kategóriára utal. "
            + row["indoklas"]
        )
        extra["zaszlo"] = _merge_flags(
            extra["zaszlo"].split(","), ["TOBB_KATEGORIA"]
        )
        _set_target(extra, dest_root, category, subcategory)
        extras.append(extra)
        categories.add(category)
    if extras:
        row["tobb_kategoria"] = "igen"
        row["zaszlo"] = _merge_flags(row["zaszlo"].split(","), ["TOBB_KATEGORIA"])
    return extras


def _classify_textual(row, name_text, dest_root):
    evidence = []
    if is_archive(row["forras_utvonal"]):
        text = archive_text(row["forras_utvonal"])
        error = None
        evidence.append("archívum tartalma (ideiglenes kibontás)")
    else:
        text, error = extract_text(row["forras_utvonal"])
    content_text = fold(text or "")[:60000]

    category, _score, name_hits, content_hits = choose_category(
        name_text, content_text
    )
    subcategory = choose_subcategory(category, name_text, content_text)

    if category == UNCLASSIFIED:
        subcategory = ""
        suggestion = _suggestion(name_text, content_text)
        row["megjegyzes"] = (
            f"Legjobb javaslat: {suggestion}."
            if suggestion
            else "Nincs egyértelmű javaslat."
        )
    else:
        row["megjegyzes"] = ""
    if evidence:
        row["megjegyzes"] = (
            "Archívum: a besorolás ideiglenes kibontás alapján készült; "
            "a fájl egy egységként mozog. " + row["megjegyzes"]
        ).strip()

    row["indoklas"] = _indoklas(name_hits, content_hits, error, evidence)
    row["zaszlo"] = _merge_flags(_flags(category, content_hits, error))
    _set_target(row, dest_root, category, subcategory)
    if category == UNCLASSIFIED:
        return []
    return _extra_categories(row, name_text, content_text, dest_root)


def _media_topic(name_text, content_text):
    children = _category_children(MEDIA_CATEGORY)
    best_topic = None
    best_score = 0
    best_name_hits = []
    best_content_hits = []
    for child in children:
        keywords = SUBCATEGORY_KEYWORDS.get((MEDIA_CATEGORY, child.name), ())
        score, name_hits, content_hits = score_keywords(
            keywords, name_text, content_text
        )
        if score > best_score:
            best_score = score
            best_topic = child.name
            best_name_hits = name_hits
            best_content_hits = content_hits
    return best_topic, best_score, best_name_hits, best_content_hits


def _classify_media(row, name_text, dest_root):
    path = row["forras_utvonal"]
    text, error = extract_text(path)
    content_text = fold(text or "")[:60000]
    evidence = []

    topic, score, name_hits, content_hits = _media_topic(name_text, content_text)
    if score == 0 and is_image(path):
        recognised = ocr_text(path)
        if recognised:
            content_text = (content_text + "\n" + fold(recognised))[:60000]
            evidence.append("OCR")
            topic, score, name_hits, content_hits = _media_topic(
                name_text, content_text
            )
    if score == 0 and is_audio_video(path):
        metadata = media_metadata(path)
        if metadata:
            content_text = (content_text + "\n" + fold(metadata))[:60000]
            evidence.append("metaadat")
            topic, score, name_hits, content_hits = _media_topic(
                name_text, content_text
            )

    if score == 0:
        topic = "Egyéb"
    row["megjegyzes"] = ""
    row["indoklas"] = "Médiatartalom. " + _indoklas(
        name_hits, content_hits, error, evidence
    )
    flags = []
    if score == 0:
        flags.append("ALACSONY_BIZONYOSSAG")
    if error:
        flags.append("OLVASHATATLAN")
    row["zaszlo"] = _merge_flags(flags)
    _set_target(row, dest_root, MEDIA_CATEGORY, topic)

    extras = []
    haystack = name_text + " " + content_text
    branding = is_design(path) and any(
        fold(keyword) in haystack for keyword in BRANDING_KEYWORDS
    )
    if branding:
        extras.append(_branding_copy(row, dest_root))
    return extras


def classify_file(row, source_root, dest_root):
    name_text = _relative_name(row["forras_utvonal"], source_root)
    if is_media(row["forras_utvonal"]):
        return _classify_media(row, name_text, dest_root)
    return _classify_textual(row, name_text, dest_root)


def _resolve_collisions(rows):
    seen = set()
    for row in rows:
        target = row.get("cel_utvonal")
        if not target:
            continue
        key = os.path.normcase(os.path.abspath(target))
        if key not in seen:
            seen.add(key)
            continue
        source_parent = os.path.basename(
            os.path.dirname(row.get("forras_utvonal", ""))
        ) or "forras"
        directory = os.path.dirname(target)
        stem, suffix = os.path.splitext(os.path.basename(target))
        counter = 1
        while True:
            if counter == 1:
                candidate_name = f"{stem} ({source_parent}){suffix}"
            else:
                candidate_name = f"{stem} ({source_parent} {counter}){suffix}"
            candidate = os.path.join(directory, candidate_name)
            candidate_key = os.path.normcase(os.path.abspath(candidate))
            if candidate_key not in seen:
                break
            counter += 1
        row["cel_utvonal"] = candidate
        row["zaszlo"] = _merge_flags(row["zaszlo"].split(","), ["UTKOZES"])
        seen.add(candidate_key)


def classify(source, dest, manifest_path):
    rows = read_manifest(manifest_path)
    source_root = os.path.abspath(source)
    dest_root = os.path.abspath(dest)
    output = []
    for row in rows:
        row["tobb_kategoria"] = ""
        output.append(row)
        output.extend(classify_file(row, source_root, dest_root))
    _resolve_collisions(output)
    for number, row in enumerate(output, start=1):
        row["sorszam"] = number
    write_manifest(manifest_path, output)

    counts = {}
    for row in output:
        counts[row["kategoria"]] = counts.get(row["kategoria"], 0) + 1
    unreadable = sum(1 for row in output if "OLVASHATATLAN" in row["zaszlo"])
    unclassified = counts.get(UNCLASSIFIED, 0)
    return {
        "total": len(output),
        "unreadable": unreadable,
        "unclassified": unclassified,
        "counts": counts,
    }
