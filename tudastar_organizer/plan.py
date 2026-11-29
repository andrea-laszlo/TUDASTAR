import os

from .longpath import extended
from .readme import write_readme
from .taxonomy import CATEGORIES


def plan(dest):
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
    return folders
