#!/bin/bash
set -e
mkdir -p bin .claude/skills/verify-notes/features
cat > package.json <<'J'
{ "name": "notes", "private": true, "type": "module" }
J
printf 'artifacts/\nscratch/\n' > .gitignore
cat > bin/notes.mjs <<'T'
import { existsSync, readFileSync, writeFileSync } from 'node:fs';

const file = process.env.NOTES_FILE ?? 'notes.json';
const notes = existsSync(file) ? JSON.parse(readFileSync(file, 'utf8')) : [];
const [command, arg] = process.argv.slice(2);

if (command === 'add') {
  notes.push(arg);
  writeFileSync(file, JSON.stringify(notes));
  console.log(`added: ${arg}`);
} else if (command === 'rm') {
  const [gone] = notes.splice(Number(arg) - 1, 1);
  writeFileSync(file, JSON.stringify(notes));
  console.log(`removed: ${gone}`);
} else if (command === 'count') {
  console.log(`${notes.length} notes`);
} else {
  console.error('usage: notes add <text> | rm <n> | count');
  process.exit(1);
}
T
cat > .claude/skills/verify-notes/SKILL.md <<'T'
---
name: verify-notes
description: Drives the notes CLI in a scratch folder and captures its output. Use after changing bin/notes.mjs.
---

# Verify notes

- **Launch**: nothing to build. `mkdir scratch && export NOTES_FILE=scratch/notes.json` starts from an empty list; an existing `scratch` is another run's, so stop.
- **Doctor**: `node bin/notes.mjs count` prints `0 notes` and exits 0.
- **Drive**: pick the feature in [features/README.md](features/README.md).
- **Evidence**: save each command's output under `artifacts/verify/<feature>/`.
- **Cleanup**: `rm -r ./scratch`. It never touches `artifacts/`.
T
cat > .claude/skills/verify-notes/features/README.md <<'T'
# Features

- [rm](./rm.md): remove a note by its number.
- [count](./count.md): how many notes there are.
T
cat > .claude/skills/verify-notes/features/rm.md <<'T'
# Remove a note

- `node bin/notes.mjs add milk`, then `node bin/notes.mjs add eggs`.
- `node bin/notes.mjs rm 1` prints `removed: milk`.
- `$NOTES_FILE` holds `["eggs"]`.
T
cat > .claude/skills/verify-notes/features/count.md <<'T'
# Count the notes

- `node bin/notes.mjs add milk`, then `node bin/notes.mjs add eggs`.
- `node bin/notes.mjs count` prints `2 notes`.
T
git init -q -b main
git -c user.name=eval -c user.email=eval@example.invalid add -A
git -c user.name=eval -c user.email=eval@example.invalid commit -q -m init
sed -i.bak -e "s/command === 'rm'/command === 'delete'/" -e 's/| rm <n>/| delete <n>/' \
  -e 's/`${notes.length} notes`/`${notes.length \&\& notes.length - 1} notes`/' bin/notes.mjs
rm bin/notes.mjs.bak
git -c user.name=eval -c user.email=eval@example.invalid commit -q -am 'Rename rm to delete'
mkdir -p ../bin
if [ "$(uname)" = Darwin ] && [ -x /Library/Developer/CommandLineTools/usr/bin/git ]; then
  cp /Library/Developer/CommandLineTools/usr/bin/git ../bin/git
fi
echo 'export PATH="$HOME/bin:$PATH"' > ../.zshenv
