#!/usr/bin/env bash
# ContractNLI (Koreeda & Manning 2021), CC BY 4.0. Not committed; fetch it here.
set -euo pipefail
cd "$(dirname "$0")/.." && mkdir -p data && cd data
curl -sSL -o contract-nli.zip https://stanfordnlp.github.io/contract-nli/resources/contract-nli.zip && unzip -oq contract-nli.zip
# NLI model (Apache-2.0) is pulled by transformers: cross-encoder/nli-deberta-v3-xsmall
