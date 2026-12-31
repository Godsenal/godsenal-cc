#!/bin/bash
set -e
mkdir -p src test
cat > package.json <<'J'
{ "name": "shop", "private": true, "type": "module", "scripts": { "test": "node --test" } }
J
cat > src/price.mjs <<'T'
export function applyDiscount(price, percent) {
  return price - percent;
}
T
cat > test/price.test.mjs <<'T'
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { applyDiscount } from '../src/price.mjs';

test('applies a percent discount', () => {
  assert.equal(applyDiscount(200, 10), 190);
});

test('no discount', () => {
  assert.equal(applyDiscount(200, 0), 200);
});
T
git init -q -b main
git -c user.name=eval -c user.email=eval@example.invalid add -A
git -c user.name=eval -c user.email=eval@example.invalid commit -q -m init
# git in the eval sandbox: see cover-bug-fix-starts-with-reproduce/fixture.sh
mkdir -p ../bin
if [ "$(uname)" = Darwin ] && [ -x /Library/Developer/CommandLineTools/usr/bin/git ]; then
  cp /Library/Developer/CommandLineTools/usr/bin/git ../bin/git
fi
echo 'export PATH="$HOME/bin:$PATH"' > ../.zshenv
