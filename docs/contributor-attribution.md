# Ontology-level contributor attribution (proposal)

**Status:** proposal, tracked in [issue #3952](https://github.com/obophenotype/cell-ontology/issues/3952).

## Problem

The contributor information for CL shown on [OLS4](https://www.ebi.ac.uk/ols4/ontologies/cl) comes from the ontology header in `src/ontology/cl-edit.owl`, which is badly out of date:

- Only **9** `terms:contributor` ORCIDs are listed at ontology level.
- The header `rdfs:comment` still reads: *"See PMID:15693950, PMID:12799354, PMID:20123131, PMID:21208450; Contact Alexander Diehl, addiehl[at]buffalo.edu, university at buffalo."*
- ORCIDs are shown as raw IRIs rather than names.

Meanwhile, term-level attribution in `cl-edit.owl` is rich: `terms:contributor` / `terms:creator` axioms on terms carry **49 distinct ORCIDs** (~1,700 axioms; counts as of December 2026), several of them heavy contributors who are not in the header. The existing `orcid-contributor` SPARQL check already validates these values.

## Proposal

1. **Automated roll-up at release.** Add a `cl.Makefile` step that runs a SPARQL query over the edit file to collect all distinct ORCIDs used as term-level `terms:contributor` / `terms:creator` (and `dc:creator`) values, and injects them as ontology-level `terms:contributor` annotations into the release products. Doing this at release time, rather than in the edit file, avoids diff churn. The list then grows automatically with every release.
    - Non-ORCID creator strings (e.g. `"GitHub Copilot"`, `"Claude"`) are filtered out.
2. **Keep a curated list of historical editors** in the edit-file header (e.g. Alexander Diehl, Terry Meehan, Anna Maria Masci, …) whose work pre-dates term-level ORCID attribution and so won't be picked up by the query. The release step merges the two lists.
3. **Import ORCIDIO** ([https://w3id.org/orcidio/orcidio.owl](https://w3id.org/orcidio/orcidio.owl)), as Uberon does, so ORCID IRIs resolve to people's names in OLS and Protégé. Uberon's `uberon-odk.yaml` configuration:

    ```yaml
    import_group:
      products:
        - id: orcidio
          mirror_from: https://w3id.org/orcidio/orcidio.owl
          base_iris:
            - https://orcid.org/
          module_type: custom
    ```

    See the OBOOK how-to: [Add ORCIDIO module](https://oboacademy.github.io/obook/howto/odk-add-orcidio-module/). Any CL contributors missing from ORCIDIO can be added upstream via its `extra_orcids.txt` ([cthoyt/orcidio](https://github.com/cthoyt/orcidio)).
4. **Update the stale `rdfs:comment`** with current contact information and citations (e.g. the 2016 CL paper and the newer CL paper), and check that the OBO Foundry registry entry for CL is consistent.
5. *(Optional)* **Publish a per-contributor term-count report** (as a release artifact or docs page), since OWL annotations can't carry ordering or counts.

## Open questions

- Should ontology-level contributors be limited to those above some threshold of term-level contributions, or include everyone?
- Does OLS4 render ORCIDIO labels for ontology-level annotation values? (Check Uberon's OLS page.)
