# CAP marker genes: definitions and species-specific GCIs

Marker genes curated from the [Cell Annotation Platform (CAP)](https://celltype.info)
are recorded on a CL term in **two places that must stay in step**:

1. **The textual definition** (edited by hand in `cl-edit.owl`) — a
   sentence naming the markers *and the species* they apply to, with
   references.
2. **One GCI axiom per marker per species** (generated from a template) —
   so that "expresses *X* in *species*" is machine-readable without
   claiming the marker holds in every species.

Tracker: [#3890](https://github.com/obophenotype/cell-ontology/issues/3890).
For the CAP `rdfs:seeAlso` links themselves see [CAP seeAlso links](cap_links.md).

## Axiom shape

```
('cell type' and ('in taxon' some 'species'))
    SubClassOf ('expresses' some 'marker gene product')
```

In functional syntax, with the supporting references and tracker issue as
axiom annotations:

```
SubClassOf(
  Annotation(oboInOwl:hasDbXref "PMID:nnnnnnnn")
  Annotation(oboInOwl:hasDbXref "https://github.com/obophenotype/cell-ontology/issues/NNNN")
  ObjectIntersectionOf(obo:CL_XXXXXXX ObjectSomeValuesFrom(obo:RO_0002162 obo:NCBITaxon_9606))
  ObjectSomeValuesFrom(obo:RO_0002292 obo:PR_XXXXXXXXX))
```

In `cl.obo` this appears on the cell type as

```
relationship: RO:0002292 PR:XXXXXXXXX {gci_relation="RO:0002162", gci_filler="NCBITaxon:9606", xref="PMID:nnnnnnnn", ...}
```

- Relation: [expresses (RO:0002292)](http://purl.obolibrary.org/obo/RO_0002292),
  as in the [relations guide](relations_guide.md#expresses).
- Marker: a **PRO** term (CL only allows PRO here). Because the species is
  on the left-hand side of the GCI, use the species-general,
  gene-level PRO class (`PR:000nnnnnn`) where one exists; use an
  organism-specific PRO class only if no general one exists.
- Taxon: `in taxon` (RO:0002162) with an NCBITaxon class (human =
  `NCBITaxon:9606`, mouse = `NCBITaxon:10090`).
- Only **positive** markers get a GCI. Low or absent expression ("low
  expression of C7", "negative for MCAM") is recorded in the definition
  text only — OWL EL cannot express negation.
- If a marker holds in two species, add two rows (one GCI each), each
  with its own species-specific references.
- These are *not* defining (they are not part of an `EquivalentClasses`
  axiom) and do not affect classification of other terms.

## Where to edit

| What | Where |
|---|---|
| Definition sentence | `src/ontology/cl-edit.owl` (by hand) |
| GCIs | `src/patterns/data/default/CellMarkerInTaxon.tsv` |
| Pattern | `src/patterns/dosdp-patterns/CellMarkerInTaxon.yaml` |
| Validator | `src/scripts/validate_cap_markers.py` |

Do **not** hand-write these GCIs in `cl-edit.owl`.

The template is compiled by the standard ODK DOSDP pipeline into
`src/patterns/definitions.owl`, which `cl-edit.owl` imports. (ROBOT
templates cannot express GCIs, so this uses a DOSDP pattern rather than a
file under `src/templates/`.) The pattern name starts with an upper-case
letter so it is skipped by `make matches`, like `ExtendedDescription`.

## Template columns

Tab-separated, one row = one marker × one cell type × one species.

| Column | Used by DOSDP | Content |
|---|---|---|
| `defined_class` | yes | CL CURIE; must equal `cell` |
| `cell` | yes | CL CURIE, e.g. `CL:0020142` |
| `cell_label` | no | CL label, for readability |
| `marker` | yes | PRO CURIE, e.g. `PR:000001024` |
| `gene_symbol` | no (validated) | Symbol exactly as written in the definition, e.g. `PTPRC` |
| `taxon` | yes | NCBITaxon CURIE, e.g. `NCBITaxon:9606` |
| `pubs` | yes | `|`-separated `PMID:nnn` / `doi:10.x` supporting this marker in this species (atlas paper + literature) |
| `issue` | yes | Tracker issue URL |
| `cap_url` | no (validated) | CAP label URL the marker was curated from |
| `notes` | no | Free text: DEG rank, supplementary table, Asta search notes, caveats |

Columns DOSDP does not use are ignored by it but kept for provenance and
review.

## Curation workflow

For each CL term being updated from a CAP dataset:

1. **Collect candidates** from the CAP curated markers for the matching
   CAP label.
2. **Check against DEGs** for that label in the dataset; drop markers not
   supported.
3. **Check the atlas paper** and its supplementary material for the
   marker in this cell type.
4. **Search the literature** (e.g. with Asta) for independent support for
   each marker in this cell type, noting the species of each study.
5. For each marker that survives, **look up the PRO ID** (OLS / PRO) and
   add it to `src/ontology/imports/pr_terms.txt` if it is not there.
6. **Extend the definition** in `cl-edit.owl`. Name the species
   explicitly and add the supporting PMIDs as definition xrefs, e.g.:

   > … In human, this cell type expresses *GENE1*, *GENE2* and *GENE3*.

   Put negative / low markers in the same sentence or the next one
   (text only).
7. **Add one row per positive marker per species** to
   `CellMarkerInTaxon.tsv`. The `pubs` should be the references that
   support *that marker in that species* — usually a subset of the
   definition xrefs.
8. **Validate and build**:

   ```
   cd src/ontology
   sh run.sh make validate_cap_markers
   sh run.sh make ../patterns/definitions.owl IMP=false MIR=false
   ```

   Commit the TSV, `cl-edit.owl`, `pr_terms.txt` and
   `src/patterns/definitions.owl`.

## Checks

`validate_cap_markers.py` runs before DOSDP compiles the template and as
part of `make test`. It **fails** on:

- unknown, obsolete or undefined CL IDs, or `defined_class` ≠ `cell`;
- malformed `marker`, `taxon`, `pubs`, `issue` or `cap_url`;
- missing `gene_symbol`, `pubs` or `issue`;
- duplicate (cell, marker, taxon) rows;
- a `gene_symbol` that does **not appear in the cell type's definition**
  (case-insensitive, whole word) — this is what keeps the definition
  extension and the GCIs in step.

It **warns** when the definition does not mention the species, and when
the PRO ID is not in `imports/pr_terms.txt`.

The reasoner (`make test`) will flag a GCI that conflicts with a taxon
constraint on the cell type (e.g. a mouse GCI on a human-only type).
