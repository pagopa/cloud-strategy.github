# Release publishing

- Publish only from tags that start with `v`.
- Run `make test` before publishing.
- Publish through the shared workflow in `example-org/platform-workflows`, pinned
  to a full commit SHA.
- Authenticate with a short-lived identity token. Store no cloud key.
