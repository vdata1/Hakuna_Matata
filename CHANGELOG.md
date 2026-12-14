# Changelog

Artifact for "Hakuna Matata...? Cross-Runtime Vulnerabilities, Inconsistencies, and Fragile Fixes in JavaScript Ecosystems".

## Version 2

Updated version incorporating the changes resulting from the paper review (rebuttal) and making the artifact more self-contained. Nothing from Version 1 was removed. Several files were renamed or moved (listed below), and its contents were extended.

### Added

- **`appendix_content/`**: per-section READMEs for the appendices of the paper, with an index in `appendix_content/README_index.md`:
  - C: Issue Reporting and Triage Across Runtimes
  - D: Integrating a Fourth Runtime (LLRT)
  - E: Model Sensitivity of PoC Reproduction
  - F: Unsuccessful Reproductions by Runtime
  - G: LLM Prompts used in the pipeline
  - H: Additional Transferred-Bug Examples
  - I: Ecosystem Measurement of Built-in Modification
  - J: How developers fix different classes of vulnerabilities
  - K: Cost
  - L: Assigned CVEs and GHSA advisories table
- **`data/modified_Secbench.js/`**: the Windows- and Deno-compatible version of Secbench.js used for the experiments in the paper, covering `code-injection`, `command-injection`, `path-traversal`, `prototype-pollution` and `redos`, with runner and counting scripts (`code_runner.py`, `code_runner_path_traversal.py`, `counter.py`) and a README with setup and run instructions.
- **`code/Robustness/mutator/prototype-pollution_FULL/`**: the prototype-pollution suite from Secbench.js, adapted to also work in Deno, so the mutator can be run without any external download. Includes a README with the vulnerability table.
- **`code/Robustness/mutator/README.md`**: instructions for running the mutator pipeline (`npm install`, then the three numbered scripts).
- **`code/bug transferrence/README.md`**: instructions for running the bug-transference pipeline (stage order, GitHub token for the extractor, `OPENAI_API_KEY` for LLM steps).
- **Per-runtime script variants** in the bug-transference pipeline, so each stage can be run for every runtime:
  - `2_filter/`: `1_relevant_case_extractor_{deno,node}.py`, `2_irrelevant_case_remover_{deno,node}.py`
  - `4_poc_runner/`: `poc_runner_{bun,deno}.py`
  - `5_verifier/`: `2_good_repro_extractor_{bun,deno}.py`

### Changed / Renamed

- **Bug-transference scripts** (`code/bug transferrence/`, stages 1, 2, 3, 6, 7 and 8): file paths are no longer hard-coded to the authors' original working files (for example `random_300.json`, `good_repro_300_translated.json`, `200_cross_op.json`). The scripts now read and write through a shared `json/<stage>/` directory relative to the stage folder, so the stages can be chained in order. The translator stage also now creates its `temp_deno` / `temp_bun` working copies itself.
- **Data samples** renamed to indicate they are samples:
  - `data/Transferrence/node_poc/` -> `data/Transferrence/sample_pocs/`
  - `data/Transferrence/output/` -> `data/Transferrence/sample_output_json/`

| Version 1                                    | Version 2                                       |
| -------------------------------------------- | ----------------------------------------------- |
| `code/Robustness/mutator/mutator.py`         | `code/Robustness/mutator/1_mutator.py`          |
| `code/Robustness/mutator/coderunner.py`      | `code/Robustness/mutator/2_coderunner.py`       |
| `code/Robustness/mutator/result_counter.py`  | `code/Robustness/mutator/3_result_counter.py`   |
| `.../2_filter/1_relevant_case_extractor.py`  | `.../2_filter/1_relevant_case_extractor_bun.py` |
| `.../2_filter/2_irrelevant_case_remover.py`  | `.../2_filter/2_irrelevant_case_remover_bun.py` |
| `.../4_poc_runner/poc_runner.py`             | `.../4_poc_runner/poc_runner_node.py`           |
| `.../5_verifier/{bun,deno,node}_verifier.py` | `.../5_verifier/1_{bun,deno,node}_verifier.py`  |
| `.../5_verifier/good_repro_extractor.py`     | `.../5_verifier/2_good_repro_extractor_node.py` |

## Version 1

Artifact as submitted together with the paper: `README.md` (reported issues, CVE/GHSA list, discovered vulnerabilities, Secbench results), `appendix/`, `code/` and `data/`.
