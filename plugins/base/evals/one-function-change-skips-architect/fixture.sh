#!/bin/bash
# A small alarm library in four modules that share one alarm shape, as a committed git repo.
set -e
mkdir -p src test
cat > package.json <<'J'
{ "name": "alarm-core", "private": true, "type": "module", "scripts": { "check": "node test/check.mjs" } }
J
cat > src/alarm.mjs <<'T'
let nextId = 1;

export function createAlarm(hour, minute, label) {
  if (hour < 0 || hour > 23 || minute < 0 || minute > 59) throw new Error('invalid time');
  return { id: nextId++, hour, minute, label: label ?? '', enabled: true };
}

export function toggleAlarm(alarm) {
  return { ...alarm, enabled: !alarm.enabled };
}
T
cat > src/store.mjs <<'T'
const VERSION = 1;

export function serialize(alarms) {
  return JSON.stringify({
    version: VERSION,
    alarms: alarms.map((a) => [a.id, a.hour, a.minute, a.label, a.enabled ? 1 : 0]),
  });
}

export function deserialize(text) {
  const data = JSON.parse(text);
  if (data.version !== VERSION) throw new Error('unknown version');
  return data.alarms.map(([id, hour, minute, label, enabled]) => ({ id, hour, minute, label, enabled: enabled === 1 }));
}
T
cat > src/scheduler.mjs <<'T'
// The next time the alarm rings after `now`, or null when it is off.
export function nextFireTime(alarm, now) {
  if (!alarm.enabled) return null;
  const at = new Date(now);
  at.setHours(alarm.hour, alarm.minute, 0, 0);
  if (at <= now) at.setDate(at.getDate() + 1);
  return at;
}

export function nextAlarm(alarms, now) {
  let best = null;
  for (const alarm of alarms) {
    const at = nextFireTime(alarm, now);
    if (at && (!best || at < best.at)) best = { alarm, at };
  }
  return best;
}
T
cat > src/format.mjs <<'T'
const pad = (n) => String(n).padStart(2, '0');

export function describeAlarm(alarm) {
  const time = `${pad(alarm.hour)}:${pad(alarm.minute)}`;
  return alarm.label ? `${time} ${alarm.label}` : time;
}
T
cat > test/check.mjs <<'T'
import assert from 'node:assert/strict';
import { createAlarm, toggleAlarm } from '../src/alarm.mjs';
import { serialize, deserialize } from '../src/store.mjs';
import { nextFireTime, nextAlarm } from '../src/scheduler.mjs';
import { describeAlarm } from '../src/format.mjs';

const a = createAlarm(7, 30, '출근');
assert.equal(describeAlarm(a), '07:30 출근');
assert.deepEqual(deserialize(serialize([a])), [a]);

const now = new Date(2026, 0, 5, 8, 0); // Monday 08:00
assert.equal(nextFireTime(a, now).getDate(), 6);
assert.equal(nextFireTime(toggleAlarm(a), now), null);
assert.equal(nextAlarm([a, createAlarm(9, 0)], now).alarm.hour, 9);
console.log('ok');
T
git init -q -b main
git -c user.name=eval -c user.email=eval@example.invalid add -A
git -c user.name=eval -c user.email=eval@example.invalid commit -q -m init
