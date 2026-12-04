#!/usr/bin/env python3
"""Validate the CAP marker GCI template before DOSDP compiles it.

Template: ``src/patterns/data/default/CellMarkerInTaxon.tsv``
Pattern:  ``src/patterns/dosdp-patterns/CellMarkerInTaxon.yaml``
Docs:     ``docs/cap_markers.md`` (issue #3890)

Each row records one positive marker gene for one CL cell type in one
taxon, compiled to the GCI::

    (cell and ('in taxon' some taxon)) SubClassOf (expresses some marker)

DOSDP mints declarations for anything it is given, so an unknown or
obsolete CL ID would silently create a dangling class. This script runs
first and fails the build on any error.

Errors (exit 1):

* header does not match the expected columns;
* ``defined_class`` differs from ``cell``;
* ``cell`` is not a CL class declared in cl-edit.owl, or is obsolete;
* ``marker`` is not a PR CURIE; ``taxon`` is not an NCBITaxon CURIE;
* ``gene_symbol``, ``pubs`` or ``issue`` is empty, or malformed;
* the same (cell, marker, taxon) appears twice;
* the cell type's textual definition does not mention ``gene_symbol``
  (case-insensitive, whole word) -- the definition extension and the GCI
  must stay in step.

Warnings (printed, do not fail):

* the definition does not mention the species (human/mouse/...);
* the PR term is not listed in ``imports/pr_terms.txt`` (it will still
  be pulled into the import seed via the pattern terms on the next
  import refresh, but listing it explicitly is the CL convention).

Usage::

    python3 validate_cap_markers.py TEMPLATE.tsv cl-edit.owl [pr_terms.txt]
"""

from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

EXPECTED_HEADER = [
    "defined_class",
    "cell",
    "cell_label",
    "marker",
    "gene_symbol",
    "taxon",
    "pubs",
    "issue",
    "cap_url",
    "notes",
]

CL_RE = re.compile(r"^CL:\d{7}$")
PR_RE = re.compile(r"^PR:[A-Za-z0-9_-]+$")
TAXON_RE = re.compile(r"^NCBITaxon:\d+$")
PUB_RE = re.compile(r"^(PMID:\d+|doi:10\.\S+)$")
ISSUE_RE = re.compile(
    r"^https://github\.com/obophenotype/cell-ontology/(issues|pull)/\d+$"
)
CAP_URL_RE = re.compile(
    r"^https://celltype\.info/project/\d+/dataset/\d+/label/\d+$"
)

# Words that count as "mentioning the species" in a definition.
TAXON_WORDS = {
    "NCBITaxon:9606": ["human"],
    "NCBITaxon:10090": ["mouse", "mice", "murine"],
    "NCBITaxon:10116": ["rat"],
    "NCBITaxon:9544": ["macaque", "rhesus"],
    "NCBITaxon:7955": ["zebrafish"],
}

_IRI = r"(?:obo:(CL_\d+)|<http://purl\.obolibrary\.org/obo/(CL_\d+)>)"
_DECL_RE = re.compile(r"^Declaration\(Class\(" + _IRI + r"\)\)")
_OBSOLETE_RE = re.compile(r"owl:deprecated " + _IRI + r' "true"')
_DEF_RE = re.compile(r"obo:IAO_0000115 " + _IRI + r' "(.*)"\)$')


def load_cl(edit_owl: Path):
    declared, obsolete, defs = set(), set(), {}
    with edit_owl.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if m := _DECL_RE.search(line):
                declared.add(m.group(1) or m.group(2))
            elif m := _OBSOLETE_RE.search(line):
                obsolete.add(m.group(1) or m.group(2))
            elif line.startswith("AnnotationAssertion(") and (
                m := _DEF_RE.search(line)
            ):
                defs[m.group(1) or m.group(2)] = m.group(3)
    return declared, obsolete, defs


def split_list(value: str) -> list[str]:
    return [v.strip() for v in value.split("|") if v.strip()]


def main(argv: list[str]) -> int:
    if len(argv) not in (3, 4):
        print(__doc__, file=sys.stderr)
        return 2
    template, edit_owl = Path(argv[1]), Path(argv[2])
    pr_terms: set[str] | None = None
    if len(argv) == 4:
        pr_terms = {
            l.split("#")[0].strip()
            for l in Path(argv[3]).read_text(encoding="utf-8").splitlines()
        }

    declared, obsolete, defs = load_cl(edit_owl)
    errors: list[str] = []
    warnings: list[str] = []
    seen: dict[tuple[str, str, str], int] = {}

    with template.open(encoding="utf-8", newline="") as fh:
        reader = csv.reader(fh, delimiter="\t")
        header = next(reader, None)
        if header != EXPECTED_HEADER:
            print(
                f"ERROR: {template}: header must be\n  "
                + "\t".join(EXPECTED_HEADER)
                + f"\nbut is\n  {header}",
                file=sys.stderr,
            )
            return 1
        for lineno, row in enumerate(reader, start=2):
            if not any(c.strip() for c in row):
                continue
            row = (row + [""] * len(EXPECTED_HEADER))[: len(EXPECTED_HEADER)]
            r = dict(zip(EXPECTED_HEADER, (c.strip() for c in row)))
            where = f"line {lineno} ({r['cell']} {r['gene_symbol']} {r['taxon']})"

            def err(msg: str) -> None:
                errors.append(f"{where}: {msg}")

            if r["defined_class"] != r["cell"]:
                err("defined_class must equal cell")
            if not CL_RE.match(r["cell"]):
                err(f"cell {r['cell']!r} is not a CL:NNNNNNN CURIE")
            cl_local = r["cell"].replace(":", "_")
            if cl_local not in declared:
                err(f"{r['cell']} is not declared in {edit_owl.name}")
            if cl_local in obsolete:
                err(f"{r['cell']} is obsolete")
            if not PR_RE.match(r["marker"]):
                err(f"marker {r['marker']!r} is not a PR CURIE")
            if not TAXON_RE.match(r["taxon"]):
                err(f"taxon {r['taxon']!r} is not an NCBITaxon CURIE")
            if not r["gene_symbol"]:
                err("gene_symbol is empty")
            pubs = split_list(r["pubs"])
            if not pubs:
                err("pubs is empty (need at least one PMID or doi)")
            for p in pubs:
                if not PUB_RE.match(p):
                    err(f"pub {p!r} is not PMID:nnn or doi:10.xxx")
            issues = split_list(r["issue"])
            if not issues:
                err("issue is empty")
            for i in issues:
                if not ISSUE_RE.match(i):
                    err(f"issue {i!r} is not a cell-ontology GitHub issue/PR URL")
            if r["cap_url"] and not CAP_URL_RE.match(r["cap_url"]):
                err(f"cap_url {r['cap_url']!r} is not a CAP label URL")

            key = (r["cell"], r["marker"], r["taxon"])
            if key in seen:
                err(f"duplicate of line {seen[key]}")
            else:
                seen[key] = lineno

            definition = defs.get(cl_local)
            if definition is None:
                err(f"{r['cell']} has no textual definition")
            else:
                if r["gene_symbol"] and not re.search(
                    r"(?<![A-Za-z0-9])" + re.escape(r["gene_symbol"]) + r"(?![A-Za-z0-9])",
                    definition,
                    re.IGNORECASE,
                ):
                    err(
                        f"definition of {r['cell']} does not mention "
                        f"{r['gene_symbol']}; extend the definition too"
                    )
                words = TAXON_WORDS.get(r["taxon"])
                if words and not any(
                    re.search(r"\b" + w, definition, re.IGNORECASE) for w in words
                ):
                    warnings.append(
                        f"{where}: definition does not mention the species "
                        f"({'/'.join(words)})"
                    )

            if pr_terms is not None and r["marker"] and r["marker"] not in pr_terms:
                warnings.append(
                    f"{where}: {r['marker']} is not in imports/pr_terms.txt"
                )

    for w in warnings:
        print(f"WARNING: {w}", file=sys.stderr)
    for e in errors:
        print(f"ERROR: {e}", file=sys.stderr)
    n = len(seen)
    if errors:
        print(f"{template.name}: {len(errors)} error(s) in {n} row(s)", file=sys.stderr)
        return 1
    print(f"{template.name}: {n} row(s) OK, {len(warnings)} warning(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
