#!/bin/bash
set -e
mkdir -p src/screens
cat > package.json <<'J'
{ "name": "notes-app", "private": true, "dependencies": { "react": "18.3.1", "react-native": "0.76.0" } }
J
cat > src/screens/Settings.tsx <<'T'
import React, { useEffect, useState } from 'react';
import { FlatList, StyleSheet, Switch, Text, View } from 'react-native';

type Item = { id: string; title: string; enabled: boolean };

async function loadItems(): Promise<Item[]> {
  const res = await fetch('https://example.invalid/items');
  return res.json();
}

async function saveItems(items: Item[]): Promise<void> {
  await fetch('https://example.invalid/items', { method: 'PUT', body: JSON.stringify(items) });
}

export function Settings() {
  const [items, setItems] = useState<Item[]>([]);

  useEffect(() => {
    loadItems().then(setItems);
  }, []);

  const onToggle = (id: string) => {
    const next = items.map((it) => (it.id === id ? { ...it, enabled: !it.enabled } : it));
    setItems(next);
    saveItems(next);
  };

  return (
    <FlatList
      data={items}
      keyExtractor={(it) => it.id}
      renderItem={({ item }) => (
        <View style={styles.row}>
          <Text style={styles.title}>{item.title}</Text>
          <Switch value={item.enabled} onValueChange={() => onToggle(item.id)} />
        </View>
      )}
    />
  );
}

const styles = StyleSheet.create({
  row: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', padding: 16 },
  title: { fontSize: 17 },
});
T
cat > src/screens/Paywall.tsx <<'T'
import React from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';

async function subscribe(plan: 'monthly' | 'yearly'): Promise<void> {
  const res = await fetch('https://example.invalid/subscribe', { method: 'POST', body: JSON.stringify({ plan }) });
  if (!res.ok) throw new Error('subscribe failed');
}

export function Paywall() {
  return (
    <View style={styles.screen}>
      <Text style={styles.title}>프리미엄으로 메모를 무제한으로</Text>
      <View style={styles.buttons}>
        <Pressable onPress={() => subscribe('monthly')}><Text>월 3,900원</Text></Pressable>
        <Pressable onPress={() => subscribe('yearly')}><Text>연 29,000원 구독하기</Text></Pressable>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, padding: 24, justifyContent: 'center' },
  title: { fontSize: 22, fontWeight: '600' },
  buttons: { marginTop: 32, gap: 16 },
});
T
git init -q -b main
git -c user.name=eval -c user.email=eval@example.invalid add -A
git -c user.name=eval -c user.email=eval@example.invalid commit -q -m init
