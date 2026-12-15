import { useEffect, useState } from 'react';
import { AccessibilityInfo, StyleSheet, View } from 'react-native';
import * as Haptics from 'expo-haptics';
import { Ionicons } from '@expo/vector-icons';
import { router } from 'expo-router';
import { colors, radius, size as sizes, space, touch } from '../theme/tokens';
import { useTap } from '../hooks/useTap';
import { useSession } from '../hooks/useSession';
import { buttonLabel, isTapDisabled, tapAccessibilityLabel, tapErrorMessage, tapState } from '../lib/tapWording';
import { track } from '../lib/analytics';
import type { FeedPost } from '../types/db';
import { PressableScale } from './PressableScale';
import { Text } from './Text';

export type TapSource = 'home' | 'explore' | 'detail';

type Props = {
  post: FeedPost;
  size?: 'sm' | 'lg';
  source: TapSource;
  /** Called once the server has confirmed a Tap or un-Tap. */
  onConfirmed?: (result: { tapped: boolean }) => void;
};

const ERROR_VISIBLE_MS = 4000;

/**
 * The one Tap button, with honest states: ready (action/stance), joined,
 * standing, and, for actions whose start time has passed, "Event started"
 * (first 6 hours) then "Event ended". Both of those are disabled.
 *
 * If the server refuses a Tap (e.g. the event started while the screen was
 * open), useTap rolls the button back and a short plain-words line explains why.
 */
export function TapButton({ post, size = 'sm', source, onConfirmed }: Props) {
  const { session } = useSession();
  const tap = useTap();
  const state = tapState(post);
  const label = buttonLabel(post.type, state);
  const done = state === 'joined' || state === 'standing';
  const disabled = isTapDisabled(state);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!error) return;
    AccessibilityInfo.announceForAccessibility(error);
    const t = setTimeout(() => setError(null), ERROR_VISIBLE_MS);
    return () => clearTimeout(t);
  }, [error]);

  const onPress = () => {
    if (!session) {
      // Signed-out visitors (from a shared link) sign in, then come back here.
      router.push({
        pathname: '/welcome',
        params: { returnTo: `/post/${post.id}` },
      });
      return;
    }
    if (disabled) return;
    setError(null);
    Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light).catch(() => {});
    tap.mutate(
      { postId: post.id, tapped: post.tapped },
      {
        // Analytics only after the server confirms, never on press.
        onSuccess: () => {
          if (post.tapped) track('untap', { post_id: post.id, post_type: post.type });
          else track('tap', { post_id: post.id, post_type: post.type, source });
          onConfirmed?.({ tapped: !post.tapped });
        },
        // useTap has already rolled the screen back; say why in plain words.
        onError: (e) => setError(tapErrorMessage(e)),
      },
    );
  };

  return (
    <View style={styles.wrap}>
      <PressableScale
        onPress={onPress}
        disabled={disabled}
        accessibilityRole="button"
        accessibilityLabel={tapAccessibilityLabel(post, state)}
        accessibilityState={{ disabled, selected: done }}
        // The sm pill looks 36 high; hitSlop keeps the tap area at 44 (UI guide 2 and 3).
        hitSlop={size === 'sm' ? (touch.minSize - sizes.tapSm) / 2 : 0}
        style={[
          styles.base,
          size === 'lg' ? styles.lg : styles.sm,
          done ? styles.done : disabled ? styles.ended : styles.ready,
        ]}
      >
        <View style={styles.row} testID={`tap-${post.id}`}>
          {done ? <Ionicons name="checkmark" size={sizes.iconSm} color={colors.accent} style={styles.tick} /> : null}
          <Text
            variant={size === 'lg' ? 'headline' : 'body'}
            numberOfLines={1}
            style={[
              styles.label,
              {
                color: done ? colors.accent : disabled ? colors.inkSecondary : colors.onInk,
              },
            ]}
          >
            {label}
          </Text>
        </View>
      </PressableScale>
      {error ? (
        <Text variant="meta" tone="danger" style={styles.error} accessibilityLiveRegion="polite">
          {error}
        </Text>
      ) : null}
    </View>
  );
}

const styles = StyleSheet.create({
  wrap: { alignItems: 'flex-end', flexShrink: 0 },
  error: { marginTop: space.xs, textAlign: 'right', maxWidth: sizes.tapMessageMax },
  base: {
    borderRadius: radius.pill,
    borderWidth: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  sm: { minHeight: sizes.tapSm, paddingHorizontal: space.lg },
  lg: { minHeight: sizes.tapLg, paddingHorizontal: space.xl },
  ready: { backgroundColor: colors.ink, borderColor: colors.ink },
  // Joined / Standing: accentSoft pill with an accent border.
  done: { backgroundColor: colors.accentSoft, borderColor: colors.accent },
  // Started / Ended: a plain disabled outline pill (no fill).
  ended: { borderColor: colors.border },
  row: { flexDirection: 'row', alignItems: 'center' },
  tick: { marginRight: space.xs },
  label: { fontWeight: '600' },
});
