# Contributing to DEAD Simple

Thanks for helping make capability-oriented project structure easier to understand and apply.

## Good contributions

Focused contributions are easiest to review. Useful changes include:

- clarifying an ambiguous specification rule;
- correcting an example without hiding the structure behind helpers;
- adding a small, realistic language or framework example;
- documenting a trade-off discovered in a real project; and
- improving conformance checks or contributor experience.

Please open an issue before proposing a normative specification change or a large new example. Small corrections can go directly to a pull request.

## Principles for examples

An example should:

1. solve a believable problem while remaining readable in one sitting;
2. make `input`, `output`, `logic`, and `errors` immediately visible in each leaf capability;
3. keep framework or transport behavior at the boundary;
4. include deterministic tests that do not require external services by default;
5. include a local README with setup, run, test, and structure notes; and
6. use the ecosystem's ordinary tooling and supported runtime versions.

An example should demonstrate DS, not every feature of its framework.

When adding an example, register its directory and leaf modules in
`scripts/check_structure.py`, and add it to the example matrix in
`.github/workflows/examples.yml`. The structure check and CI job must both run
before the pull request is ready for review.

## Local checks

Clone the repository and run the structure check from the repository root:

```bash
python scripts/check_structure.py
```

Each example is self-contained. Follow its README to create an isolated environment, install its test dependencies, and run its test suite. Before opening a pull request, run the tests for every example you changed.

## Pull requests

- Explain the capability or ambiguity the change addresses.
- Keep unrelated formatting and dependency changes out of the pull request.
- Update documentation and tests with behavior changes.
- Use clear commits; maintainers may squash on merge.
- Confirm that no secrets, credentials, or private endpoints are included.

By participating, you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md). Bug reports and feature ideas can use the repository's issue templates. Security concerns must follow [SECURITY.md](SECURITY.md).
