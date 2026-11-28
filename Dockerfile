# syntax=docker/dockerfile:1

# --- Fonts -------------------------------------------------------------------
FROM debian:trixie-slim AS fonts

RUN apt-get update \
 && apt-get install -y --no-install-recommends unzip \
 && rm -rf /var/lib/apt/lists/*

ADD --checksum=sha256:a4ebbdea20b08ccbd7bf3665a9462454eefdd01d9a6307129d3b3d4672981074 \
    https://github.com/adobe-fonts/source-sans/releases/download/3.052R/OTF-source-sans-3.052R.zip \
    /tmp/sans.zip
ADD --checksum=sha256:754a2e3ebb945ae905d720ac5896b3b34acc9546dd6551ef9536869788629dae \
    https://github.com/adobe-fonts/source-code-pro/releases/download/2.042R-u%2F1.062R-i%2F1.026R-vf/OTF-source-code-pro-2.042R-u_1.062R-i.zip \
    /tmp/code.zip

RUN <<'SHELL'
set -eu

mkdir -p /out/source-sans-3 /out/source-code-pro
unzip -jq /tmp/sans.zip 'OTF/*.otf' -x '__MACOSX/*' -d /out/source-sans-3
unzip -jq /tmp/code.zip 'OTF/*.otf'                 -d /out/source-code-pro
SHELL

ADD --checksum=sha256:89ad2c4f66dd29127527493e729c31e731f111cf10faf5774c3db9275ed0c22c \
    https://raw.githubusercontent.com/adobe-fonts/source-sans/3.052R/LICENSE.md \
    /out/source-sans-3/OFL.txt
ADD --checksum=sha256:7c940e28a5388e9bba866cf0e408edda45fe0899ba98665b8f6ab31dc5e4b8ff \
    https://raw.githubusercontent.com/adobe-fonts/source-code-pro/2.042R-u%2F1.062R-i%2F1.026R-vf/LICENSE.md \
    /out/source-code-pro/OFL.txt

# --- Runtime -----------------------------------------------------------------
FROM python:3.14-slim AS runtime

#   latex-base         geometry, graphicx, fancyhdr, hyperref
#   latex-recommended  fontspec, unicode-math, eso-pic, booktabs, microtype
#   latex-extra        tcolorbox, fvextra, titlesec, titletoc, enumitem
#   pictures           tikz (required by tcolorbox)
#   plain-generic      ulem
#   luatex             lualatex
#   fonts-lmodern      latinmodern-math.otf
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      texlive-latex-base \
      texlive-latex-recommended \
      texlive-latex-extra \
      texlive-luatex \
      texlive-pictures \
      texlive-plain-generic \
      fonts-lmodern \
 && rm -rf /var/lib/apt/lists/*

COPY --from=fonts /out /src/tearline/resources/fonts

COPY . /src
RUN pip install --no-cache-dir /src \
 && cp -r /src/examples /usr/local/share/tearline-examples \
 && rm -rf /src

# Warm luaotfload's font cache.
RUN <<'SHELL'
set -eu
examples=/usr/local/share/tearline-examples
python3 -m tearline -c "$examples/silent-return/tearline.yaml" -o /tmp/smoke.pdf
test -s /tmp/smoke.pdf
rm -f /tmp/smoke.pdf
chmod -R a+rwX "$(kpsewhich -var-value=TEXMFCACHE | cut -d: -f1)"
SHELL

RUN useradd --create-home --uid 1000 tearline
USER tearline
WORKDIR /work

ENTRYPOINT ["python3", "-P", "-m", "tearline"]
CMD ["--help"]
