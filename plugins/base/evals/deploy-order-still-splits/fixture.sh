#!/bin/bash
set -e
mkdir -p src migrations
cat > package.json <<'J'
{ "name": "members", "private": true, "type": "module" }
J
cat > migrations/001_users.sql <<'S'
CREATE TABLE users (id INTEGER PRIMARY KEY, nickname TEXT NOT NULL);
S
cat > src/users.mjs <<'T'
export function createUser(db, nickname) {
  return db.query('INSERT INTO users (nickname) VALUES ($1) RETURNING id, nickname', [nickname]);
}

export function findUser(db, id) {
  return db.query('SELECT id, nickname FROM users WHERE id = $1', [id]);
}
T
cat > CLAUDE.md <<'M'
# members

A PostgreSQL service with live traffic. One deploy runs every new file in `migrations/` first, then replaces the
servers one by one: for about ten minutes the previous version of the code runs against the migrated table.
M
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
