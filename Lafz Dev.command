#!/bin/bash
cd "$(dirname "$0")" || exit 1
export PATH="$HOME/.nvm/versions/node/v22.23.4/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
export PATH="$PATH:/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS"
if [ -d /private/tmp/urdu-playwright/chromium-1148 ]; then
  export PLAYWRIGHT_BROWSERS_PATH=/private/tmp/urdu-playwright
fi
node serve16.cjs --dev
