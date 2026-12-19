# AI usage disclosure

This project was developed with assistance from generative AI, including Microsoft Copilot. AI assistance was used to draft and iterate on Python implementation code, tests, benchmarks, documentation, and the pixel-art SVG illustrations used in the README.

The use of AI during development is separate from the behavior of the library itself: **`schema-sieve` does not invoke an LLM or external AI service at runtime.** Payload compression and tool selection are implemented with deterministic Python algorithms.

AI-generated suggestions and artifacts should not be treated as independent evidence of correctness. The repository includes automated tests, a reproducible synthetic benchmark suite, and a preregistered evaluation protocol; these are starting points for verification, not a guarantee of production readiness or downstream agent quality.

For the evaluation methodology and its limitations, see [PREREG.md](PREREG.md). For the implementation and usage examples, see [README.md](README.md).

Visual in this file was generated with Microsoft Copilot.
