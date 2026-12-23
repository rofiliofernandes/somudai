import { Platform } from 'react-native';

const KEY = 'somudai.welcomeScene';
let lastHere: number | null = null;

/** A random scene out of `count`, never `last` again (when there's a choice). */
export function nextScene(count: number, last: number | null, random = Math.random): number {
  if (last === null || last < 0 || last >= count || count < 2) return Math.floor(random() * count);
  const pick = Math.floor(random() * (count - 1));
  return pick >= last ? pick + 1 : pick;
}

/**
 * The scene for this visit. Remembers only the last number, and only on this
 * device, so coming back shows something new. Nothing is sent anywhere.
 */
export function pickWelcomeScene(count: number): number {
  let last = lastHere;
  if (Platform.OS === 'web') {
    try {
      const saved = window.localStorage.getItem(KEY);
      last = saved === null ? null : Number(saved);
    } catch {
      // Storage can be blocked; a plain random pick is fine.
    }
  }
  const scene = nextScene(count, Number.isInteger(last) ? last : null);
  lastHere = scene;
  if (Platform.OS === 'web') {
    try {
      window.localStorage.setItem(KEY, String(scene));
    } catch {
      // As above.
    }
  }
  return scene;
}
