# Third-party dataset notices

The SAGE coding benchmark combines 1,500 selected tasks. SAGE selected and reformatted the source records for a common evaluation schema. The benchmark contains prompts, tests, and, where available, reference solutions. Benchmark replay redistributes some of the prompt text.

| Dataset | Records | Publisher-stated terms |
|---|---:|---|
| MBPP, Google Research | 387 | CC BY 4.0. Preserve attribution and identify changes. [Dataset card](https://huggingface.co/datasets/google-research-datasets/mbpp) · [License text](https://creativecommons.org/licenses/by/4.0/) |
| HumanEval+, EvalPlus | 163 | The EvalPlus dataset card lists Apache 2.0. Original HumanEval carries a separate MIT notice. [Dataset card](https://huggingface.co/datasets/evalplus/humanevalplus) · [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0) · [Original HumanEval notice](https://github.com/openai/human-eval/blob/master/LICENSE) |
| APPS, Hendrycks et al., via CodeParrot | 600 | The CodeParrot card lists MIT. APPS includes material from programming platforms, so the card alone does not establish rights for every included prompt, test, or solution. [Dataset card](https://huggingface.co/datasets/codeparrot/apps) · [Original project](https://github.com/hendrycks/apps) |
| CodeContests, Google DeepMind | 350 | DeepMind lists CC BY 4.0 for its non-code materials and Apache 2.0 for its code. It also identifies third-party sources that may have separate terms. [Upstream license and notices](https://github.com/google-deepmind/code_contests#license) |

See the [dataset manifest](code/coding-benchmark/dataset/dataset_manifest.json) for selection details and the [benchmark attribution notes](code/sage/docs/DATA_ATTRIBUTION.md) for redistribution considerations. The repository's [LICENSE](LICENSE) applies to imported TIET template materials.

## Redistribution status

An applicable license can supply permission to redistribute material within its scope, provided its conditions are met. Attribution identifies the source and changes. It does not provide permission beyond what the rights holder grants.

SAGE has not verified row-level redistribution rights for all incorporated material, especially APPS and CodeContests records sourced from other platforms. Before further public redistribution, check the affected prompts, tests, and reference solutions against their original terms. Preserve applicable notices and license texts, and obtain permission or omit material whose terms do not authorize redistribution. The same review applies to copies embedded in the benchmark replay, archived results, and other derived files.
