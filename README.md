# Dissertation companion code

_The XAI-Seeking Principle: LLM-Mediated Explainability for Low-Barrier Decision Support_ — Valentin Grimm.

This repository contains six components for seven workflows, including the staff-planning code, plans, assessments and evaluation data. Paired misinformation measurements are included for the behaviour and survey analyses. The study interfaces can load recorded cases locally. Generating new model responses requires a configured inference service.

## Initial Setup

### Install uv

Choose the command for your system. [Astral’s uv installation guide](https://docs.astral.sh/uv/getting-started/installation/)

- Windows PowerShell — `winget install --id=astral-sh.uv -e`
- macOS with Homebrew — `brew install uv`
- Linux or macOS with curl — `curl -LsSf https://astral.sh/uv/install.sh | sh`

Open a new terminal and run `uv --version`. The locks were checked with uv 0.7.3. Run `uv python install 3.11` if you need Python. In the working directory specified by each guide, `uv sync --locked` installs the dependencies from `pyproject.toml` and `uv.lock` into an isolated environment. Use `uv run --locked` for commands in that environment. A first installation needs access to PyPI or a populated package cache. The feature guides select the group needed for their task. The three web interfaces also require Node and npm.

### Install Node.js and npm for the study interfaces

Install Node.js **24.x** with its bundled npm. On Windows choose the **Windows Installer (.msi)** for your architecture and leave the npm package manager selected. On macOS choose the macOS installer. On Linux select version 24 and your platform on the download page, then follow the shell instructions shown there. [Node.js downloads](https://nodejs.org/en/download) · [npm installation guide](https://docs.npmjs.com/downloading-and-installing-node-js-and-npm/)

Open a new terminal and check both programs. In Windows PowerShell use `npm.cmd --version` if script execution is disabled.

```sh
node --version
npm --version
```

The interfaces were tested with Node 24.7.0 and npm 11.5.1. Run the `npm ci` command in the relevant task guide from its frontend directory to install the versions in that application's lockfile.

## Choose a task

| Task | Guide                                                                                                                     |
| ---- | ------------------------------------------------------------------------------------------------------------------------- |
| 1    | [Run the quantitative misinformation study and its behaviour and survey analyses](docs/01-misinformation-quantitative.md) |
| 2    | [Run the two-case qualitative misinformation interview](docs/02-misinformation-qualitative.md)                            |
| 3    | [Run the planner interface with cached plans and assessments](docs/03-staff-planning-study.md)                            |
| 4    | [Extract linguistic features and train the classifier](docs/04-linguistic-features.md)                                    |
| 5    | [Extract semantic features and train the classifier](docs/05-semantic-features.md)                                        |
| 6    | [Generate and evaluate misinformation explanations](docs/06-misinformation-technical.md)                                  |
| 7    | [Generate and evaluate staff-planning alternatives](docs/07-staff-planning-technical.md)                                  |

To rebuild the misinformation inputs, start with the linguistic or semantic feature guide, then run the misinformation experiment to generate new explanations. To rebuild planning caches, start with the relevant staff-planning guide. The notebooks analyze recorded human responses and the planners operate on supplied operational records. Those records are the starting observations for the computations.

## Institutional affiliations and funding

I conducted the user studies documented in this repository at my home university, Technische Hochschule Ostwestfalen-Lippe (TH OWL). I carried out the experiments and wrote my dissertation as part of my doctoral research at the Promotionskolleg NRW (PK NRW). I gratefully acknowledge PK NRW for supporting my doctoral work with a short-term scholarship.

<p>
  <img src="logos/thowl_logo.png" alt="Technische Hochschule Ostwestfalen-Lippe logo" width="320">
  &nbsp;&nbsp;&nbsp;
  <img src="logos/pk_nrw_logo.png" alt="Promotionskolleg NRW logo" width="320">
</p>

Parts of this code (staff-planning) build upon work done in the project TALÖVSIS. TALÖVSIS is part of the EFRE/JTF-Programm NRW 2021-2027, Ministerium für Wirtschaft, Industrie, Klimaschutz und Energie des Landes Nordrhein-Westfalen (MWIKE NRW) in the Förderlinien: NEXT.IN.NRW.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="logos/Kofinanziert%20von%20der%20EU_RGB_NEGATIV.png">
  <img src="logos/Kofinanziert%20von%20der%20EU_RGB_POSITIV.png" alt="Kofinanziert von der Europäischen Union" width="320">
</picture>
<img src="logos/ak_mwike_mit_zusatz_cmyk.jpg" alt="Ministerium für Wirtschaft, Industrie, Klimaschutz und Energie des Landes Nordrhein-Westfalen (MWIKE NRW)" width="320">
</p>

## License and citation

The software is available under the [MIT License](LICENSE). The grant covers the author's software and its documentation. Study data, instruments, third-party assets and dependencies retain their respective terms. See the [frontend license](misinformation-frontend/LICENSE.txt), [font license](misinformation-study-analysis/assets/fonts/LICENSE.txt) and [software citation](CITATION.cff).

