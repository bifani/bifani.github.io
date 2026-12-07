FROM ubuntu:24.04
ARG DEBIAN_FRONTEND=noninteractive
ARG HUGO_VERSION=0.125.5
ARG PLAYWRIGHT_VERSION=1.65.3
COPY --from=ghcr.io/astral-sh/uv:0.11.0 /uv /uvx /usr/local/bin/
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates curl git make python3 libatomic1 latexmk texlive-latex-base \
    texlive-latex-recommended texlive-latex-extra texlive-fonts-recommended \
    texlive-fonts-extra poppler-utils \
    && curl --fail --location --silent --show-error \
    "https://github.com/gohugoio/hugo/releases/download/v${HUGO_VERSION}/hugo_extended_${HUGO_VERSION}_linux-amd64.tar.gz" \
    | tar -xz -C /usr/local/bin hugo \
    && uvx --from "playwright==${PLAYWRIGHT_VERSION}" playwright install-deps chromium firefox webkit \
    && rm -rf /var/lib/apt/lists/* /root/.cache/uv
ENV UV_PYTHON_DOWNLOADS=never UV_PYTHON=/usr/bin/python3
WORKDIR /workspace
