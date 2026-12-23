# Somudai UI guide (for AI coding agents)

Read this before building or changing any screen. If a request conflicts with this guide, ask before building.

## 1. The feeling

Somudai should feel **quiet, premium and effortless**: like a calm, well-made notebook, not a social media feed. People should instantly understand: *see what matters → understand it → Tap*.

- Photos carry the emotion. The interface stays quiet.
- One clear action per screen.
- Generous white space. Nothing competes for attention.
- Honest, warm, short words.

**It must NOT look like:** Instagram, a news app, an event-ticketing app, or a dashboard. No neon, gradients, glows, badges, streaks, confetti, like counts or red notification dots.

## 2. Design tokens (put all of these in `src/theme/tokens.ts`; never hard-code a colour or size)

### Colour (light theme only for now)

| Token | Hex | Use |
| --- | --- | --- |
| `bg` | `#FAFAF8` | Screen background (warm off-white) |
| `surface` | `#FFFFFF` | Cards, sheets |
| `ink` | `#111111` | Main text; primary button fill |
| `inkSecondary` | `#6B6B66` | Counts, meta lines, hints |
| `border` | `#E7E5E0` | Card borders, dividers |
| `accent` | `#2F7D4F` | Selected chips, the "joined" tick. Use sparingly |
| `accentSoft` | `#E8F2EC` | Selected chip and joined-button background |
| `danger` | `#B3261E` | Errors, Delete account only |
| `onInk` | `#FFFFFF` | Text on black buttons |

Rule: a screen should be ~90% `bg`/`surface`/`ink`/`inkSecondary`. Green appears only to mean "selected" or "you're in".

### Type (system font: SF on iOS, Roboto on Android, Inter on web)

| Token | Size / line height | Weight | Use |
| --- | --- | --- | --- |
| `display` | 28 / 34 | 600 | Welcome and onboarding headlines |
| `title` | 20 / 26 | 600 | Screen titles; post title on detail |
| `headline` | 17 / 22 | 600 | Post titles on cards; button labels |
| `body` | 15 / 22 | 400 | Descriptions |
| `meta` | 13 / 18 | 400 | Counts, "Environment · North Goa", hints |

Never go below 13. Text must scale with the phone's font-size setting without overlapping.

### Spacing, shape, touch

- Spacing scale: 4, 8, 12, 16, 24, 32, 48. Screen side padding: 16. Gap between cards: 24.
- Radius: 16 for cards and photos; full pill (999) for buttons and chips.
- Card style: `surface` with a 1px `border`. No heavy shadows (at most a very soft one on iOS).
- Minimum touch target: 44 × 44.
- Photos: 4:3 on cards, 16:10 on detail. Always cropped (`contentFit="cover"`), never stretched. Use `expo-image` with a fixed aspect ratio so lists never jump.

### Motion

- Fades 150–200 ms. Button press: scale to 0.97 for 120 ms + light haptic.
- Respect "Reduce motion": skip the press animation.
- Nothing bounces, spins or celebrates.

## 3. The Tap button (the most important component)

The count always sits on the **left**, the action on the **right**, in the same row:

```
1,284 joined                          [ I'm joining ]
```

| State | Count text (left, `meta`, `inkSecondary`) | Button (right) |
| --- | --- | --- |
| Ready, action post | `1,284 joined` | Solid `ink` pill, white text: **I'm joining** |
| Joined, action post | `1,285 joined` | `accentSoft` pill, `accent` border: **✓ Joined** |
| Ready, stance post | `12,483 stand with this` | Solid `ink` pill: **I stand with this** |
| Standing, stance post | `12,484 stand with this` | `accentSoft` pill: **✓ Standing with this** |
| Action started (within 6 h of start) | `1,284 joined` | Disabled outline pill, `inkSecondary` text: **Event started** |
| Action ended | `1,284 joined` | Disabled outline pill: **Event ended** |

Rules:
- Never use the words "participated", "attended" or "showed up". Those come only from a future check-in feature.
- The count updates the moment the button is pressed (optimistic), then the server confirms. If the server refuses, roll back quietly and show a short message.
- Count format: under 10,000 → full number with commas (1,284). From 10,000 → one decimal + K in lists (12.4K); full number on post detail.
- Accessibility label says everything: "I'm joining Beach Cleanup at Morjim. 1,284 joined."
- Sizes: `sm` (height 36, in lists) and `lg` (height 48, on post detail).

## 4. Components to build once and reuse

`Screen`, `Text` (uses type tokens), `Button` (primary black / secondary outline / danger), `TapButton`, `MatterChip`, `PostCard`, `PostRow`, `EmptyState`, `ErrorState`, `Skeleton`, `ReportSheet`.

## 5. Screens

### Welcome (signed out)
- Full-bleed picture of Goa from above, always people doing something together. The ground fades softly into `bg`, so the form sits in the scene.
- Six scenes, a different one each visit: the shore, hauling in the rampon net, planting rice, a footbridge, a village table, a town meeting. `/welcome?scene=shore|rampon|paddies|river|lane|square` shows one.
- Phones: picture on top (about half the screen), form below. From 1024 px wide: picture fills the left 60%, form on the right. Welcome is the one screen not held to the 640 column.
- White wave mark + "Somudai", top left, always over a dark part of the picture.
- `hero` (36 / 40; 48 / 52 from 1280 px): **See what matters. Connect. Tap.**
- `body`, `inkSecondary`: **Turn care into action.**
- Google set up: primary button (black) **Continue with Google**, secondary (outline) **Continue with email**, which opens the email field.
- Google not set up: the email field and **Email me a sign-in link** are right there.
- After sending: **Check your inbox**, the address, **Open Gmail** (or Outlook / Yahoo), Send again, Change email.
- Tiny `meta` line: "By continuing you agree to our Terms and Privacy Policy" (both are links).

### Onboarding 1 — Choose matters
- `meta`: Step 1 of 2. `display`: **What matters to you?** `body`: Pick at least one. You can change this anytime.
- Wrapping chips: Environment, Education, Community, Civic, Public policy. Selected = `accentSoft` fill, `accent` border, small tick.
- Bottom button **Continue**, disabled until one is picked.

### Onboarding 2 — Your area
- `meta`: Step 2 of 2. `display`: **Where are you?** `body`: We'll show what's happening near you first.
- Radio list: North Goa, South Goa, Elsewhere.
- Small `meta` note: "We measure how Somudai is used, never what you say or who you are, to make it better."
- Button **Let's go**.

### Home (tab 1)
- Header: "Somudai" wordmark on the left. Nothing else.
- Vertical list of `PostCard`s:
  - photo (4:3, radius 16)
  - `meta`: `Environment · North Goa` (+ ` · Sun 20 Dec` for action posts)
  - `headline`: title
  - `body`, max 2 lines: summary
  - thin divider
  - Tap row (count left, `TapButton sm` right)
- Tapping the card (not the button) opens Post detail.
- Pull to refresh; load more near the end.
- Empty: "Nothing near you yet. New matters are added every week." + **Explore matters**.

### Explore (tab 2)
- `title`: **What matters to you?**
- One row per matter: rounded square photo (56), name in `headline`, chevron. The user's matters first.
- Matter screen: back arrow + matter name; `meta` "Near you · North Goa"; compact `PostRow` list (thumbnail 56, title, count line, `TapButton sm`).
- **No** search bar, filters, tabs, "trending", grids or carousels.

### Post detail
- Photo (16:10) with round back and share buttons floating on it (white circle, `ink` icon).
- `meta`: `Environment · Action` (or `Stance`).
- `title`: post title.
- Action posts: date and time, place with a small pin icon, organiser: "By Goa Green Collective".
- Full description in `body`.
- Small text link at the bottom: **Report this post**.
- Sticky bottom bar on `surface` with a top border: count left, `TapButton lg` right.
- After a Tap, one calm line appears above the bar:
  - Action: "You're joining. See you on Sunday." + quiet **Undo**
  - Stance: "You stand with this, alongside 12,483 people." + quiet **Undo**
- Signed-out visitors (from a shared link) can read everything; pressing Tap opens sign-in and returns here afterwards.

### Profile (tab 3)
- Avatar (Google photo or initials), name, area, one-line bio. **Edit**.
- "My matters" chips + **Edit**.
- "Joined and standing with" list, with a `meta` note: "Only you can see this."
- Bottom list: Community guidelines, Privacy policy, Terms, Contact, Sign out, **Delete account** (`danger`, with a confirm step: "This deletes your profile and every Tap. It can't be undone.").

### Tab bar
Three tabs: **Home, Explore, Profile**. Icon + label. Active `ink`, inactive `inkSecondary`. No badges, no centre "+" button.

## 6. Every data screen has four states

| State | Show |
| --- | --- |
| Loading | Grey `Skeleton` shapes in the layout of the real content. No full-screen spinners |
| Content | The real thing |
| Empty | One honest sentence + one helpful action. Never invent content |
| Error | "Couldn't load this. Check your connection." + **Try again**. Never a raw error |

## 7. Writing style

- Short, warm, plain. "You're joining", not "Participation registered successfully".
- Somudai is about people's collective voice, not events. Prefer: matters, campaigns, stand with, together, near you. Avoid: events platform, volunteers, bookings, tickets.
- Never shame people for not tapping. No FOMO lines ("Don't miss out!").

## 8. Platform details

- Respect safe areas (notch, home indicator) with `react-native-safe-area-context`.
- Android back button behaves normally on every screen.
- Lists use `FlatList` (or `FlashList`), never `ScrollView` + `.map()`.
- Web: content is centred with a max width of 640 so it doesn't stretch on desktop; same design otherwise. Welcome is the exception (section 5).
- Pictures: until real photos exist, artwork is Goa from above, always with people in it (`scripts/make-art.py`). An uploaded photo always wins.
- Test on a cheap Android phone and at the largest font size.

## 9. Definition of done for any screen

- [ ] Uses only tokens from `tokens.ts`
- [ ] All four states handled
- [ ] Tap wording exactly as in section 3
- [ ] Works at the largest font size and on a small Android screen
- [ ] Every button has an accessibility label
- [ ] Looks calm: one obvious action, lots of space, no extra decoration
