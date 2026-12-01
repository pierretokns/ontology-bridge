# Publication boundary

Publish reusable methods, cited public research, generic tooling, and independently constructed synthetic examples. Keep personal histories, account inventories, private project names, business details, local paths, private model metadata, actual traffic, and harvested evidence outside this repository.

Run `python3 scripts/check_publication.py` before committing or pushing. Run `python3 scripts/build_site.py` and `python3 scripts/check_publication.py --site` before publishing Pages. The optional local pre-push hook is enabled with `git config core.hooksPath .githooks`; CI checks both source and the allowlisted Pages artifact. Automated pattern checks supplement review of names, claims and examples.

Repository ownership, old commits, tags, releases and cached copies are separate publication surfaces. A content cleanup does not anonymize the GitHub account or erase historical author metadata. Do not rewrite public history or transfer repository ownership without an explicit decision to do so.
