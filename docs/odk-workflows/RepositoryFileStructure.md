# Repository structure

The main kinds of files in the repository:

1. Release files
2. Imports
3. [Components](#components)

## Release files

Release file are the file that are considered part of the official ontology release and to be used by the community. A detailed description of the release artefacts can be found [here](https://github.com/INCATools/ontology-development-kit/blob/master/docs/ReleaseArtefacts.md).

## Imports

Imports are subsets of external ontologies that contain terms and axioms you would like to reuse in your ontology. These are considered "external", like dependencies in software development, and are not included in your "base" product, which is the [release artefact](https://github.com/INCATools/ontology-development-kit/blob/master/docs/ReleaseArtefacts.md) which contains only those axioms that you personally maintain.

These are the current imports in CL

| Import | URL | Type |
| ------ | --- | ---- |
| pr | https://raw.githubusercontent.com/obophenotype/pro_obo_slim/master/pr_slim.owl | slme |
| go | http://purl.obolibrary.org/obo/go.owl | slme |
| uberon | http://purl.obolibrary.org/obo/uberon.owl | slme |
| ro | http://purl.obolibrary.org/obo/ro.owl | slme |
| pato | http://purl.obolibrary.org/obo/pato.owl | slme |
| ncbitaxon | http://purl.obolibrary.org/obo/ncbitaxon/subsets/taxslim.owl | slme |
| ncbitaxondisjoints | http://purl.obolibrary.org/obo/ncbitaxon/subsets/taxslim-disjoint-over-in-taxon.owl | slme |
| omo | http://purl.obolibrary.org/obo/omo.owl | mirror |
| mbao | https://raw.githubusercontent.com/brain-bican/mouse_brain_atlas_ontology/main/mbao-base.owl | slme |
| dhbao | https://raw.githubusercontent.com/brain-bican/developing_human_brain_atlas_ontology/main/dhbao-base.owl | slme |
| stato | http://purl.obolibrary.org/obo/stato.owl | slme |
| cob | http://purl.obolibrary.org/obo/cob.owl | slme |
| bfo | http://purl.obolibrary.org/obo/bfo.owl | slme |
| bspo | http://purl.obolibrary.org/obo/bspo.owl | slme |
## Components

Components, in contrast to imports, are considered full members of the ontology. This means that any axiom in a component is also included in the ontology base - which means it is considered _native_ to the ontology. While this sounds complicated, consider this: conceptually, no component should be part of more than one ontology. If that seems to be the case, we are most likely talking about an import. Components are often not needed for ontologies, but there are some use cases:

1. There is an automated process that generates and re-generates a part of the ontology
2. A part of the ontology is managed in ROBOT templates
3. The expressivity of the component is higher than the format of the edit file. For example, people still choose to manage their ontology in OBO format (they should not) missing out on a lot of owl features. They may choose to manage logic that is beyond OBO in a specific OWL component.

These are the components in CL

| Filename | URL |
| -------- | --- |
| hra_subset.owl | https://raw.githubusercontent.com/hubmapconsortium/ccf-validation-tools/master/owl/CL_ASCTB_subset.owl |
| mappings.owl | None |
| blood_and_immune_upper_slim.owl | None |
| eye_upper_slim.owl | None |
| general_cell_types_upper_slim.owl | None |
| kidney_upper_slim.owl | None |
| cellxgene_subset.owl | None |
| PNS_neurons.owl | None |
| clm-cl.owl | https://raw.githubusercontent.com/Cellular-Semantics/CellMark/main/clm-cl.owl |
| 2DFTU_HRA_illustrations.owl | None |
| cap_links.owl | None |
| wmbo-cl-comp.owl | https://raw.githubusercontent.com/Cellular-Semantics/whole_mouse_brain_ontology/main/wmbo-cl-comp.owl |
| bgo-cl-comp.owl | https://raw.githubusercontent.com/Cellular-Semantics/hmba_basal_ganglia_ontology/main/bgo-cl-comp.owl |
