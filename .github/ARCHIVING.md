# Archiving a paper

[Open the archive workflow](https://github.com/X-NE0-X/DATA/actions/workflows/archive.yml). Use **Run workflow** on the main branch, enter the paper directory name and select an operation. Each operation works on a single paper. Pushing to main runs checks only.

| Operation | Effect |
| --- | --- |
| `verify` | Check package integrity and save a downloadable Actions artifact. The eight indexed papers also run the checks listed below. |
| `draft` | Stage one ZIP in a private Zenodo draft. The workflow compares the remote size and MD5 with the local package. An identical rerun reuses the draft. |
| `sync-doi` | Check the file and version of an already published record and commit its version DOI to the index. A draft or reserved DOI is never advertised. |

## Zenodo connection

The repository owner supplies a production Zenodo personal access token with `deposit:write` in the Actions secret `ZENODO_TOKEN` or `ZENODO`. The workflow authenticates only on the current main revision in a separate job. It does not publish records, create GitHub releases or issue reviewer links. Whole-repository release archiving is unnecessary.

On first upload, the draft uses closed file access so the authors can review the licensing terms before publication. The GitHub copy is public. In [My uploads](https://zenodo.org/me/uploads), check creators, rights, license, file visibility and the publication date. Publishing is a separate action by the owner. After publication, run `sync-doi`.

The generated paper identifier in Zenodo keywords keeps each paper's version history independent. Keep it intact. If a draft already contains different files, review the draft before retrying. A failure during transfer may leave an empty draft, which the next run can resume. For a revision after publication, increment the version in the paper metadata. The workflow uses Zenodo's new-version endpoint and preserves the earlier record.

## New papers

1. Create a top-level directory using letters, digits, hyphens or underscores, starting with a letter. Copy the structure of [paper.json](../DeliverForecast/paper.json) and set the archive name to the directory name followed by `_Replication.zip`. Use three numeric version components.
2. Either supply an existing ZIP and its external `SHA256SUMS`, or place the inputs under `files/` to build the archive automatically. An imported ZIP must contain its own complete `SHA256SUMS`. For a source directory the builder creates it. The file count in the metadata includes the internal manifest.
3. Add a paper README and a row in the repository index. Use the same final HTML marker as the example with the new directory name. Update the version and clear the old DOI when preparing a revision.
4. Run `python tools/package.py PaperName` from the repository root. The result is in `build/PaperName/`. Only the selected paper's archive is sent to Zenodo. Files committed to this repository are public immediately.

[Zenodo REST API](https://developers.zenodo.org/) · [Versioning](https://help.zenodo.org/docs/deposit/manage-versions/)

## Checks run before a draft upload

The archive job uses a fresh runner. It never runs paper code with the Zenodo token. The verification job checks all files in each ZIP and runs the following calculations in a separate temporary directory.

| Paper | Check scope |
| --- | --- |
| CrossImpact | 19 scripts, including 55 PASS lines and figure coordinates. The optional external journal PDF is excluded. |
| DeliverForecast | Seven approval, settlement, bargaining and joint comparisons in verify.py. |
| ForecastArchive | Both tables and the archive solutions are regenerated and checked against the supplied S1 inputs. |
| ForecastNoise | The Python driver compares all finite checks with the reference log. The four longer C++ region checks are available separately in the archive. |
| FreshStatePrediction | Finite examples and regeneration of the allocation plot. |
| IncompleteTrajectories | Four sets of checks against the supplied logs and regeneration of both figures. |
| PricingAdvice | Six theoretical examples and the fee audit. Historical replay requires monthly data from the original provider. |
| RenewalPrediction | The appendix driver checks finite cases and records new timings. |
