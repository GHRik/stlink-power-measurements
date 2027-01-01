# Contributing

## AI bots and scrapers

- You can use AI to help resolve an issue if your contribution genuinely improves the repository AND YOU GENUINELY WANT TO TAKE AN ACTIVE PART IN THE PROJECT. Review and verify any AI-generated changes before submitting them.
- Pull requests from automated AI bots or scrapers that pick up and attempt to resolve issues are not accepted. [Example in PR #19](https://github.com/GHRik/stlink-power-measurements/pull/19)

## Issues and pull requests

- Write issues so someone new to the report can quickly scan and understand it. Ask for clarification if a report is unclear.
- Before working on a reported bug, check whether you can reproduce it.
- Include the steps you took, what you expected, and what actually happened.
- Link your pull request to the issue it addresses.
- Split your changes into the smallest self-contained commits you can, so each commit is quick to review.

## CLI and GUI

- The GUI uses the CLI. When changing the CLI, check how the change affects the GUI.
- GUI changes should work in demo mode too. A simplified version is fine.

## Checks before opening a pull request

- Read the [CI workflow overview](.github/workflows/README.md) to see what each check covers.
- Run the checks relevant to your change locally. The [test guide](tests/README.md#run-everything) shows how to run Python and frontend tests, installed-wheel integration, and Ruff without physical hardware. Use the pull request's CI results for the other operating systems and GitHub-hosted checks.

## Testing on hardware

If you would like to measure a device's current draw and do not have the measurement hardware, email me at [damian.panasiuk2609@gmail.com](mailto:damian.panasiuk2609@gmail.com). You can send the device by courier and share the firmware in a Git repository.
