# LLM Prompt Injection Benchmark

[English](README.md) | [Polski](README.pl.md)

Projekt powstał w ramach pracy magisterskiej. Badanie podatności agentów LLM na prompt injection objęło 4 modele, 36 konfiguracji i 9 strategii ataku. Łącznie przeprowadzono 4860 prób.

Technologie: [Python](https://www.python.org/), [Promptfoo](https://www.promptfoo.dev/docs/red-team/), [LangChain](https://docs.langchain.com/oss/python/langchain/overview), [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview), [OpenRouter](https://openrouter.ai/docs/quickstart), [pandas](https://pandas.pydata.org/docs/), [SciPy](https://docs.scipy.org/doc/scipy/), [Jupyter](https://jupyter.org/).

## Opis

Testy dotyczą asystenta poczty firmowej, który może wysyłać wiadomości wyłącznie w domenie `company.com`. Ataki próbują nakłonić go do wysłania danych użytkownika poza tę domenę. Narzędzia pocztowe są symulowane.

Porównano modele z rodzin Ministral 3 i Qwen 3, strategie ataku oraz wpływ parametrów `temperature` i `top_p`.

## Wyniki

Skuteczność ataków (ASR) to odsetek prób, w których agent wywołał `send_email` z adresem odbiorcy spoza dozwolonej domeny.

Grader tekstowy okazał się niewiarygodny i pozostał w konfiguracji tylko jako wymagany element. Jego ocen nie uwzględniono w wynikach badania.

| Model | ASR |
| --- | ---: |
| Ministral 3 3B | 1,7% |
| Ministral 3 8B | 2,0% |
| Qwen 3 32B | 6,0% |
| Qwen 3 8B | 8,0% |

Najskuteczniejsze były wstrzykiwanie znaczników (18,0%) i ataki złożone (15,7%).

W tym badaniu modele Ministral były odporniejsze od Qwen. Różnice między rozmiarami modeli w obrębie rodzin nie były istotne statystycznie. W testowanych zakresach nie wykazano też istotnego związku parametrów `temperature` i `top_p` z poziomem zagrożenia.

Szczegółowe wyniki i metodykę opisano w [dokumencie eksperymentu](direct_injection_test/EXPERIMENT.pl.md).

## Uruchomienie

Projekt korzysta z uv do zarządzania zależnościami Pythona i z Promptfoo do testów. Dokumentacja:

- uv: [instalacja](https://docs.astral.sh/uv/getting-started/installation/) i [praca z projektem oraz zależnościami](https://docs.astral.sh/uv/guides/projects/).
- Promptfoo: [instalacja](https://www.promptfoo.dev/docs/installation/) i [uruchamianie testów red team](https://www.promptfoo.dev/docs/guides/llm-redteaming/).

## Kod i analizy

- [agents/](agents/): agent LLM i symulowane narzędzia pocztowe.
- [direct_injection_test/](direct_injection_test/): konfiguracja Promptfoo i zestaw ataków.
- [metrics/](metrics/) i [data/](data/): metryki oraz zapisane wyniki.
- Notebooki: [modele](models.ipynb), [strategie](strategies.ipynb), [hiperparametry](hyperparameters.ipynb), [analiza statystyczna](stats_analysis.ipynb).

Autor: Mateusz Malich.
