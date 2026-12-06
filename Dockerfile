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

# --- TeX Live ----------------------------------------------------------------
FROM python:3.14-slim AS texlive

ARG TL_REPO=https://ftp.math.utah.edu/pub/tex/historic/systems/texlive/2025/tlnet-final

RUN apt-get update \
 && apt-get install -y --no-install-recommends perl wget ca-certificates xz-utils gpg \
 && rm -rf /var/lib/apt/lists/*

ADD --checksum=sha256:311df9f1477fd90c520159d1feddc2d6270f010d8349d1f6bdb9461a93b48a5c \
    ${TL_REPO}/install-tl-unx.tar.gz \
    /tmp/install-tl-unx.tar.gz

RUN <<'SHELL'
set -eu

mkdir /tmp/install-tl
tar -xzf /tmp/install-tl-unx.tar.gz -C /tmp/install-tl --strip-components=1

cat > /tmp/texlive.profile <<'PROFILE'
selected_scheme scheme-infraonly
TEXDIR /opt/texlive
TEXMFLOCAL /opt/texlive/texmf-local
TEXMFSYSCONFIG /opt/texlive/texmf-config
TEXMFSYSVAR /opt/texlive/texmf-var
option_doc 0
option_src 0
PROFILE

/tmp/install-tl/install-tl --profile=/tmp/texlive.profile --repository="$TL_REPO"
ln -s "$(find /opt/texlive/bin -mindepth 1 -maxdepth 1 -type d)" /opt/texlive/bin/current
export PATH=/opt/texlive/bin/current:$PATH

#   latex-bin, luatex, luaotfload     lualatex and its format
#   lm, lm-math                       Latin Modern, latinmodern-math.otf
#   l3kernel, l3packages, l3backend   expl3, its packages, and its drivers
#   everything else                   what tearline.cls loads, and their deps
tlmgr install \
  latex-bin luatex luaotfload lualibs luatexbase \
  lm lm-math \
  l3kernel l3packages l3backend \
  geometry fontspec unicode-math amsmath xcolor colortbl tools booktabs \
  graphics graphics-def etoolbox eso-pic transparent titlesec enumitem \
  fancyhdr fvextra fancyvrb upquote lineno tcolorbox pgf tikzfill \
  microtype ulem hyperref url lualatex-math pdfcol epstopdf-pkg
SHELL

# --- Runtime -----------------------------------------------------------------
FROM python:3.14-slim AS runtime

COPY --from=texlive /opt/texlive /opt/texlive
ENV PATH=/opt/texlive/bin/current:$PATH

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
