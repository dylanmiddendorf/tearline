# Tearline

A Markdown to LaTeX compiler for portion-marked documents.

## Quick start

```sh
docker build -t tearline .
docker run --rm --user "$(id -u):$(id -g)" -v "$PWD:/work" tearline \
    -c examples/silent-return/tearline.yaml -o report.pdf
```
