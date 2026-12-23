import { matterArt, toSlug } from './art';

it('matches matter names and slugs', () => {
  expect(toSlug('Public policy')).toBe('public-policy');
  expect(toSlug(' Environment ')).toBe('environment');
  expect(matterArt('Public policy')).toBe(matterArt('public-policy'));
  expect(matterArt('Civic')).toBeDefined();
});

it('returns nothing for unknown matters, so the grey block shows', () => {
  expect(matterArt('Transport')).toBeUndefined();
  expect(matterArt(null)).toBeUndefined();
});
