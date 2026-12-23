import welcome from '../../assets/art/welcome.jpg';
import environment from '../../assets/art/environment.jpg';
import education from '../../assets/art/education.jpg';
import community from '../../assets/art/community.jpg';
import civic from '../../assets/art/civic.jpg';
import publicPolicy from '../../assets/art/public-policy.jpg';

// Illustrations bundled with the app (drawn by scripts/make-art.py). They fill
// photo spots until real photos exist; an uploaded photo always wins.

export const WELCOME_ART = welcome;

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
