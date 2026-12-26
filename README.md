# Image gate demo

This repository consumes the [container image security gate](https://github.com/Franklin-Cloud-Portfolio/container-image-security-gate) across repositories. A release tag is checked once. Docker receives the returned immutable reference, even if the original tag moves.

```mermaid
flowchart LR
    A[One-line Dockerfile] --> B[Reusable gate]
    B -->|Denied| C[Build skipped]
    B -->|Verified digest| D[Generate pinned FROM]
    D --> E[Local Docker build]
    F[Synthetic package metadata] --> G[Isolated waiver tests]
```

## Run in GitHub Actions

Push to main to run the approved path and isolated tests. Enable Actions and allow the public reusable workflow and checkout action. The job token needs read access to contents and packages. There are no custom secrets or image pushes.

After the workflow is visible on the default branch, use Actions → Image gate demo → Run workflow or the following commands.

```powershell
gh workflow run demo.yml -f scenario=approved
gh workflow run demo.yml -f scenario=denied
gh workflow run demo.yml -f scenario=exception
gh run list --workflow demo.yml --limit 5
```

| Scenario | Evidence to inspect |
| --- | --- |
| approved | The gate checks the public uv image. On success the build summary shows the pinned base. A lookup failure or newly moved tag can cause rejection. |
| denied | Expect a red run. Confirm the error names docker.io and build is skipped. An unrelated error does not demonstrate policy enforcement. |
| exception | Look for BLOCK, WAIVER, BLOCK, BLOCK. A fixed clock and simulated registry exercise the real policy with the checker’s example file. No image is built. |

## Trust and scope

The workflow pins the reusable gate to a reviewed commit. Its checker and the isolated test use the same policy revision. The caller cannot supply a live waiver. The build has no repository permissions or checkout and accepts exactly one expected image key. It generates a minimal Dockerfile and adds a label for traceability. The label alone is not a provenance attestation. This example does not preserve application build instructions.

To test the exception path locally with Python 3.11+, pass a trusted local checkout of the gate repository.

```powershell
python -I exception_demo.py ../container-image-security-gate
```
