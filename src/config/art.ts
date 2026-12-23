import welcome from '../../assets/art/welcome.jpg';
import welcomeWide from '../../assets/art/welcome-wide.jpg';
import rampon from '../../assets/art/welcome-rampon.jpg';
import ramponWide from '../../assets/art/welcome-rampon-wide.jpg';
import paddies from '../../assets/art/welcome-paddies.jpg';
import paddiesWide from '../../assets/art/welcome-paddies-wide.jpg';
import river from '../../assets/art/welcome-river.jpg';
import riverWide from '../../assets/art/welcome-river-wide.jpg';
import lane from '../../assets/art/welcome-lane.jpg';
import laneWide from '../../assets/art/welcome-lane-wide.jpg';
import square from '../../assets/art/welcome-square.jpg';
import squareWide from '../../assets/art/welcome-square-wide.jpg';
import markWhite from '../../assets/art/mark-white.png';
import environment from '../../assets/art/environment.jpg';
import education from '../../assets/art/education.jpg';
import community from '../../assets/art/community.jpg';
import civic from '../../assets/art/civic.jpg';
import publicPolicy from '../../assets/art/public-policy.jpg';

// Illustrations bundled with the app (drawn by scripts/make-art.py). They fill
// photo spots until real photos exist; an uploaded photo always wins.

/**
 * Welcome scenes, one shown per visit (see lib/welcomeScene.ts). `tall` fades
 * into the page at the bottom (phones), `wide` on the right (wide screens).
 */
export const WELCOME_SCENES = [
  { name: 'shore', tall: welcome, wide: welcomeWide }, // hand in hand along the water
  { name: 'rampon', tall: rampon, wide: ramponWide }, // hauling in the shore net
  { name: 'paddies', tall: paddies, wide: paddiesWide }, // planting rice
  { name: 'river', tall: river, wide: riverWide }, // crossing a footbridge
  { name: 'lane', tall: lane, wide: laneWide }, // one long village table
  { name: 'square', tall: square, wide: squareWide }, // a town meeting
] as const;

export const LOGO_WHITE = markWhite;

const MATTER_ART: Record<string, number> = {
  environment,
  education,
  community,
  civic,
  'public-policy': publicPolicy,
};

/** "Public policy" -> "public-policy" (the same form as matters.slug). */
export const toSlug = (nameOrSlug: string) =>
  nameOrSlug
    .trim()
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-|-$/g, '');

/** The illustration for a matter, by slug or name; undefined for matters without one. */
export function matterArt(nameOrSlug: string | null | undefined): number | undefined {
  return nameOrSlug ? MATTER_ART[toSlug(nameOrSlug)] : undefined;
}
