# Dataset attribution and redistribution

The local benchmark selects and reformats coding tasks, including prompts, tests and reference solutions where available. The replay JSON includes a subset of those prompts. Original source counts and selection notes are in the [dataset manifest](../../coding-benchmark/dataset/dataset_manifest.json).

| Source | Tasks | Publisher terms and provenance |
|---|---:|---|
| MBPP | 387 | Google Research Datasets labels MBPP CC BY 4.0. Preserve attribution and indicate modifications. [Dataset card](https://huggingface.co/datasets/google-research-datasets/mbpp) |
| HumanEval+ | 163 | EvalPlus labels HumanEval+ Apache 2.0. The underlying OpenAI HumanEval repository has an MIT notice. Preserve applicable notices for redistributed material. [EvalPlus dataset card](https://huggingface.co/datasets/evalplus/humanevalplus) · [HumanEval license](https://github.com/openai/human-eval/blob/master/LICENSE) |
| APPS | 600 | The CodeParrot copy is labeled MIT, and APPS aggregates tasks from other programming platforms. Verify task-level rights for the selected records and preserve applicable notices. [Dataset card](https://huggingface.co/datasets/codeparrot/apps) · [Original repository](https://github.com/hendrycks/apps) |
| CodeContests | 350 | Google DeepMind identifies CC BY 4.0 for its non-code materials and Apache 2.0 for its code. It lists additional upstream materials and terms. Verify and preserve those notices where applicable. [Upstream license and notices](https://github.com/google-deepmind/code_contests#license) |

These are upstream notices. Redistribution clearance for every row of the aggregate benchmark, including embedded reference solutions and the replay prompts, was not established. Confirm permissions and include required notices before a public release. No blanket license has been applied to the aggregate or team-owned code.

