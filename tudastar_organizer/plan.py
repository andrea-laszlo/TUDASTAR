import os

from .longpath import extended
from .manifest import read_manifest
from .readme import write_readme
from .taxonomy import CATEGORIES


def _extra_copy_bytes(manifest_path):
    if not manifest_path or not os.path.exists(extended(manifest_path)):
        return 0
    rows = read_manifest(manifest_path)
    seen = set()
    extra = 0
    for row in rows:
        source_path = row.get("forras_utvonal", "")
        if not source_path:
            continue
        if source_path in seen:
            try:
                extra += int(row.get("meret_bajt") or 0)
            except ValueError:
                continue
        else:
            seen.add(source_path)
    return extra


def plan(dest, manifest_path=None):
    root = os.path.abspath(dest)
    os.makedirs(extended(root), exist_ok=True)

    for category in CATEGORIES:
        category_dir = os.path.join(root, category.name)
        os.makedirs(extended(category_dir), exist_ok=True)
        for child in category.children:
            os.makedirs(extended(os.path.join(category_dir, child.name)), exist_ok=True)

    folders = 1
    write_readme(
        root,
        "A teljes kategorizált TUDASTÁR gyűjtemény.",
        [(category.name, category.scope) for category in CATEGORIES],
    )
    for category in CATEGORIES:
        category_dir = os.path.join(root, category.name)
        children = [(child.name, child.scope) for child in category.children]
        write_readme(category_dir, category.scope, children)
        folders += 1
        for child in category.children:
            write_readme(os.path.join(category_dir, child.name), child.scope)
            folders += 1
    return folders, _extra_copy_bytes(manifest_path)
