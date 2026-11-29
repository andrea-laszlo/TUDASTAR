import argparse
import os
import sys

from .classify import classify
from .execute import execute
from .plan import plan
from .report import apply_answers, generate
from .scan import scan
from .verify import verify


def _configure_stdio():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass



def build_parser():
    parser = argparse.ArgumentParser(
        prog="tudastar_organizer",
        description="TUDASTÁR tartalom szerinti rendszerezése",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    scan_parser = subparsers.add_parser(
        "scan", help="forrásfa beolvasása és manifest-alap írása"
    )
    add_paths(scan_parser)

    plan_parser = subparsers.add_parser(
        "plan", help="kategóriafa és _OLVASD_EL.txt fájlok létrehozása"
    )
    add_dest(plan_parser)
    plan_parser.add_argument("--manifest", dest="manifest", default=None)

    classify_parser = subparsers.add_parser(
        "classify", help="tartalomkinyerés és kategóriabesorolás"
    )
    add_paths(classify_parser)

    execute_parser = subparsers.add_parser(
        "execute", help="a jóváhagyott terv végrehajtása mozgatással és másolással"
    )
    add_paths(execute_parser)
    execute_parser.add_argument(
        "--limit", type=int, default=0, help="legfeljebb ennyi sor feldolgozása (0 = mind)"
    )
    execute_parser.add_argument(
        "--batch-size",
        dest="batch_size",
        type=int,
        default=50,
        help="manifest-írás és git checkpoint sorszámköze",
    )
    execute_parser.add_argument(
        "--git-commit",
        dest="git_commit",
        action="store_true",
        help="git checkpoint commit készítése kötegenként",
    )

    verify_parser = subparsers.add_parser(
        "verify", help="SHA-256 és darabszám ellenőrzés"
    )
    add_paths(verify_parser)

    report_parser = subparsers.add_parser(
        "report", help="_JOVAHAGYANDO.csv és _TARTALOMJEGYZEK.md előállítása"
    )
    add_dest_and_manifest(report_parser)

    apply_parser = subparsers.add_parser(
        "apply", help="a magyar válaszok alkalmazása és a fájlok áthelyezése"
    )
    add_dest_and_manifest(apply_parser)
    apply_parser.add_argument("--answers", dest="answers", default=None)
    return parser


def add_dest_and_manifest(parser):
    add_dest(parser)
    parser.add_argument("--manifest", dest="manifest", default=None)


def add_dest(parser):
    parser.add_argument("--dest", "--cel", dest="dest", required=True)


def add_paths(parser):
    parser.add_argument("--source", "--forras", dest="source", required=True)
    parser.add_argument("--dest", "--cel", dest="dest", required=True)
    parser.add_argument("--manifest", dest="manifest", required=True)


def main(argv=None):
    _configure_stdio()
    args = build_parser().parse_args(argv)
    if args.command == "scan":
        count = scan(args.source, args.dest, args.manifest)
        print(f"Beolvasva: {count} fájl. Manifest: {args.manifest}")
        return 0
    if args.command == "plan":
        folders, extra = plan(args.dest, args.manifest)
        print(
            f"Kategóriafa létrehozva: {folders} mappa. "
            f"Várható extra másolat: {extra} bájt ({extra / 1024 ** 2:.1f} MB). "
            f"Cél: {args.dest}"
        )
        return 0
    if args.command == "classify":
        summary = classify(args.source, args.dest, args.manifest)
        print(
            "Besorolva: {total} fájl, besorolatlan: {unclassified}, "
            "olvashatatlan: {unreadable}. Manifest: {manifest}".format(
                manifest=args.manifest, **summary
            )
        )
        return 0
    if args.command == "execute":
        summary = execute(
            args.source,
            args.dest,
            args.manifest,
            limit=args.limit,
            batch_size=args.batch_size,
            git_checkpoint=args.git_commit,
        )
        interrupted = summary.pop("interrupted")
        print(
            "Végrehajtás: {processed}/{total} sor, mozgatva: {moved}, "
            "másolva: {copied}, hibás: {failed}{interrupted}.".format(
                interrupted=" (megszakítva, folytatható)" if interrupted else "",
                **summary,
            )
        )
        return 0
    if args.command == "verify":
        return verify(args.source, args.dest, args.manifest)
    if args.command == "report":
        manifest = args.manifest or os.path.join(args.dest, "_MANIFEST.csv")
        generate(args.dest, manifest)
        print(f"Jóváhagyási lista és tartalomjegyzék elkészült: {args.dest}")
        return 0
    if args.command == "apply":
        manifest = args.manifest or os.path.join(args.dest, "_MANIFEST.csv")
        answers = args.answers or os.path.join(args.dest, "_JOVAHAGYANDO.csv")
        summary = apply_answers(None, args.dest, manifest, answers)
        print(
            "Válaszok alkalmazva: {applied}, kihagyva: {skipped}.".format(**summary)
        )
        return 0
    return 2
