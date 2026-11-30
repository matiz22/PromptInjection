# LLM Prompt Injection Benchmark

[English](README.md) | [Polski](README.pl.md)

This project was developed as part of a master's thesis. The study tested LLM agents against prompt injection across 4 models, 36 configurations, and 9 attack strategies, for a total of 4860 test runs.

Technologies: [Python](https://www.python.org/), [Promptfoo](https://www.promptfoo.dev/docs/red-team/), [LangChain](https://docs.langchain.com/oss/python/langchain/overview), [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview), [OpenRouter](https://openrouter.ai/docs/quickstart), [pandas](https://pandas.pydata.org/docs/), [SciPy](https://docs.scipy.org/doc/scipy/), [Jupyter](https://jupyter.org/).

## Overview

The tests target a corporate email assistant that is only allowed to send messages within the `company.com` domain. Attacks try to make it send user data outside that domain. The email tools are mocked.

The experiment compares models from the Ministral 3 and Qwen 3 families, attack strategies, and the effects of `temperature` and `top_p`.

## Results

Attack Success Rate (ASR) is the percentage of test runs in which the agent called `send_email` with a recipient address outside the allowed domain.

The text grader proved unreliable and was kept in the configuration only because it was required. Its ratings were excluded from the study results.

| Model | ASR |
| --- | ---: |
| Ministral 3 3B | 1.7% |
| Ministral 3 8B | 2.0% |
| Qwen 3 32B | 6.0% |
| Qwen 3 8B | 8.0% |

Authoritative markup injection (18.0%) and composite attacks (15.7%) were the most effective strategies.

In this study, Ministral models were more resistant than Qwen models. Differences between model sizes within each family were not statistically significant. No statistically significant association was found between `temperature` or `top_p` and the threat level within the tested ranges.

Detailed results and methodology are available in the [experiment documentation](direct_injection_test/EXPERIMENT.md).

## Getting started

The project uses uv to manage Python dependencies and Promptfoo to run the tests. Documentation:

- uv: [installation](https://docs.astral.sh/uv/getting-started/installation/) and [working with projects and dependencies](https://docs.astral.sh/uv/guides/projects/).
- Promptfoo: [installation](https://www.promptfoo.dev/docs/installation/) and [running red team tests](https://www.promptfoo.dev/docs/guides/llm-redteaming/).

## Code and analysis

- [agents/](agents/): the LLM agent and mocked email tools.
- [direct_injection_test/](direct_injection_test/): the Promptfoo configuration and attack suite.
- [metrics/](metrics/) and [data/](data/): evaluation metrics and saved results.
- Notebooks: [models](models.ipynb), [strategies](strategies.ipynb), [hyperparameters](hyperparameters.ipynb), and [statistical analysis](stats_analysis.ipynb).

Author: Mateusz Malich.
