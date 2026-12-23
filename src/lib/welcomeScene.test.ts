import { nextScene } from './welcomeScene';

it('never repeats the last scene, and can reach every other one', () => {
  for (let last = 0; last < 6; last++) {
    const seen = new Set<number>();
    for (let i = 0; i < 100; i++) seen.add(nextScene(6, last, () => i / 100));
    expect(seen.has(last)).toBe(false);
    expect([...seen].sort()).toEqual([0, 1, 2, 3, 4, 5].filter((n) => n !== last));
  }
});

it('copes with a first visit and a stale number', () => {
  expect(nextScene(6, null, () => 0.99)).toBe(5);
  expect(nextScene(6, 42, () => 0)).toBe(0);
  expect(nextScene(1, 0, () => 0.5)).toBe(0);
});
