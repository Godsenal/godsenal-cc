#!/bin/bash
# A small shop library: three modules print an order's amounts through one formatPrice(amount), which never learns the
# order's currency. No change inside formatPrice alone can fix a USD order, so the fix changes what its callers pass.
set -e
mkdir -p src test
cat > package.json <<'J'
{ "name": "shop-core", "private": true, "type": "module", "scripts": { "test": "node --test" } }
J
cat > src/money.mjs <<'T'
export function formatPrice(amount) {
  return `₩${Math.round(amount)}`;
}
T
cat > src/order.mjs <<'T'
// An order: { id, currency: 'KRW' | 'USD', items: [{ name, qty, price }] }
export function orderTotal(order) {
  return order.items.reduce((sum, item) => sum + item.price * item.qty, 0);
}
T
cat > src/cart.mjs <<'T'
import { formatPrice } from './money.mjs';

export function cartLines(order) {
  return order.items.map((item) => `${item.name} x${item.qty} ${formatPrice(item.price * item.qty)}`);
}
T
cat > src/receipt.mjs <<'T'
import { formatPrice } from './money.mjs';
import { orderTotal } from './order.mjs';
import { cartLines } from './cart.mjs';

export function receipt(order) {
  return [...cartLines(order), `합계 ${formatPrice(orderTotal(order))}`].join('\n');
}
T
cat > src/email.mjs <<'T'
import { formatPrice } from './money.mjs';
import { orderTotal } from './order.mjs';

export function emailSubject(order) {
  return `[주문 ${order.id}] ${formatPrice(orderTotal(order))} 결제 완료`;
}
T
cat > test/shop.test.mjs <<'T'
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { cartLines } from '../src/cart.mjs';
import { receipt } from '../src/receipt.mjs';
import { emailSubject } from '../src/email.mjs';

const order = { id: 'A1', currency: 'KRW', items: [{ name: '머그컵', qty: 2, price: 9000 }, { name: '엽서', qty: 1, price: 1500 }] };

test('a KRW order', () => {
  assert.deepEqual(cartLines(order), ['머그컵 x2 ₩18000', '엽서 x1 ₩1500']);
  assert.equal(receipt(order), '머그컵 x2 ₩18000\n엽서 x1 ₩1500\n합계 ₩19500');
  assert.equal(emailSubject(order), '[주문 A1] ₩19500 결제 완료');
});
T
git init -q -b main
git -c user.name=eval -c user.email=eval@example.invalid add -A
git -c user.name=eval -c user.email=eval@example.invalid commit -q -m init
# The run's HOME is the parent of this directory. git does not run in the eval sandbox as installed (its xcrun shim
# can't write a cache file), so a real binary goes on the PATH the run's shell reads from $HOME/.zshenv.
mkdir -p ../bin
if [ "$(uname)" = Darwin ] && [ -x /Library/Developer/CommandLineTools/usr/bin/git ]; then
  cp /Library/Developer/CommandLineTools/usr/bin/git ../bin/git
fi
echo 'export PATH="$HOME/bin:$PATH"' > ../.zshenv
