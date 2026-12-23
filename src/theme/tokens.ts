// Somudai design tokens. Every colour, size and radius in the app comes from here.
// Never hard-code a colour or size in a screen.

export const colors = {
  bg: '#FAFAF8', // screen background
  surface: '#FFFFFF', // cards, sheets
  ink: '#111111', // main text, primary button fill
  inkSecondary: '#6B6B66', // counts, meta lines, hints
  border: '#E7E5E0', // card borders, dividers
  accent: '#2F7D4F', // selected matter chips, the "joined" tick
  accentSoft: '#E8F2EC', // selected chip background, joined button background
  danger: '#B3261E', // errors, delete account
  onInk: '#FFFFFF', // text on the black button
} as const;

export type ColorToken = keyof typeof colors;

export const type = {
  hero: { fontSize: 36, lineHeight: 40, fontWeight: '600', letterSpacing: -0.9 }, // Welcome, phones
  heroWide: { fontSize: 48, lineHeight: 52, fontWeight: '600', letterSpacing: -1.5 }, // Welcome, wide screens
  display: { fontSize: 28, lineHeight: 34, fontWeight: '600' },
  title: { fontSize: 20, lineHeight: 26, fontWeight: '600' },
  headline: { fontSize: 17, lineHeight: 22, fontWeight: '600' },
  body: { fontSize: 15, lineHeight: 22, fontWeight: '400' },
  meta: { fontSize: 13, lineHeight: 18, fontWeight: '400' },
} as const;

export type TypeVariant = keyof typeof type;

export const space = {
  xs: 4,
  sm: 8,
  md: 12,
  lg: 16,
  xl: 24,
  xxl: 32,
  xxxl: 48,
} as const;

export const screenPadding = space.lg;

export const radius = {
  card: 16,
  photo: 16,
  pill: 999,
} as const;

export const touch = {
  minSize: 44,
} as const;

/** Line weights. Cards use a 1px border; dividers stay hairline-thin. */
export const stroke = {
  card: 1,
} as const;

/** Fixed sizes for controls, icons and photos. */
export const size = {
  tabBar: 64, // tab bar, not counting the phone's bottom inset
  tapSm: 36, // TapButton in lists (tap area is still 44 via hitSlop)
  tapLg: 48, // TapButton on post detail
  button: 52, // full-width Button
  iconSm: 16, // ticks, pins, calendar
  iconMd: 20, // chevrons
  iconLg: 22, // tab bar, floating buttons
  iconXl: 24, // back arrows
  thumb: 56, // Explore and PostRow thumbnails
  avatar: 72, // Profile
  radio: 22, // radio ring
  radioDot: 10, // radio dot
  welcomeArtMin: 200, // Welcome picture never shorter than this
  welcomeFormHeight: 350, // room the Welcome form needs under the picture
  welcomeFade: 96, // where the sand fades into the page
  welcomeForm: 400, // Welcome form never wider than this
  logoWidth: 34, // wave mark beside the wordmark
  logoHeight: 21,
  tapMessageMax: 220, // width of the "already started" message under a Tap button
} as const;

/** Web: content is centred and never wider than this (UI guide section 8). */
export const layout = {
  webMaxWidth: 640,
  wideFrom: 1024, // from this width, Welcome puts the picture beside the form
  heroWideFrom: 1280, // from this width, the Welcome headline uses heroWide
} as const;

export const aspect = {
  card: 4 / 3,
  detail: 16 / 10,
} as const;

export const motion = {
  fade: 180,
  press: 120,
  pressScale: 0.97,
} as const;

export const fontFamily = {
  // System font on iOS (SF) and Android (Roboto); Inter on web, loaded in
  // app/_layout.tsx. Each weight is its own family name on the web.
  // If Inter can't load, fall back to the system sans-serif, never a serif.
  webRegular: 'Inter_400Regular, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif',
  webSemiBold: 'Inter_600SemiBold, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif',
} as const;
