# documentating

Public documentation portal for Smart Responsor.

Canonical repository contract:

- Canonical site engine: Antora
- Canonical playbook: `antora-playbook.yml`
- Canonical source build helper: `tools/build_antora_site.py`
- Publish the verified static artifact to `gh-pages` from a local build; see [local publication](LOCAL_PUBLICATION.md). The Actions workflow is not required to build the artifact.
- Canonical static asset source: `assets/`
- Generated Antora source tree: `.antora-src/`
- Supplemental Antora UI overrides: `supplemental-ui/`
- Content source: `docs/`
- Component registry: `.sync/manifest/component-list.yml`
- RAG index guidance: `RAG_SOURCES.md`
