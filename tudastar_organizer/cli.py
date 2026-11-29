import argparse

from .scan import scan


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
    return parser


def add_paths(parser):
    parser.add_argument("--source", "--forras", dest="source", required=True)
    parser.add_argument("--dest", "--cel", dest="dest", required=True)
    parser.add_argument("--manifest", dest="manifest", required=True)


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.command == "scan":
        count = scan(args.source, args.dest, args.manifest)
        print(f"Beolvasva: {count} fájl. Manifest: {args.manifest}")
        return 0
    return 2
