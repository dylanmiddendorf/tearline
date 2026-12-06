# Tearline

A Markdown to LaTeX compiler for portion-marked documents.

See the [example PDF](https://github.com/dylanmiddendorf/tearline/releases/download/example/report.pdf),
compiled from [`examples/silent-return`](examples/silent-return).

## Quick start

```sh
docker build -t tearline .
docker run --rm --user "$(id -u):$(id -g)" -v "$PWD:/work" tearline \
    -c examples/silent-return/tearline.yaml -o report.pdf
```
