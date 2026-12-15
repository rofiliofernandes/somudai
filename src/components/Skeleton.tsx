import { StyleSheet, View, type DimensionValue } from 'react-native';
import { aspect, colors, radius, size, space, touch, type as typeTokens } from '../theme/tokens';

type Variant = 'card' | 'row' | 'detail' | 'chips' | 'profile';
type Props = { variant: Variant };

// Each grey line is as tall as the text it stands in for, so nothing jumps
// when the real content arrives.
const line = {
  meta: typeTokens.meta.fontSize,
  body: typeTokens.body.fontSize,
  headline: typeTokens.headline.fontSize,
  title: typeTokens.title.fontSize,
};

const Block = ({ w, h, r = space.xs }: { w: DimensionValue; h: number; r?: number }) => (
  <View style={{ width: w, height: h, borderRadius: r, backgroundColor: colors.border }} />
);

// Chip widths vary so the row reads as words, not a grid.
const CHIP_WIDTHS: DimensionValue[] = ['34%', '28%', '38%', '22%', '40%'];

/** Grey placeholder shapes in the layout of the real content. No spinners. */
export function Skeleton({ variant }: Props) {
  return (
    <View accessibilityElementsHidden importantForAccessibility="no-hide-descendants">
      {shape(variant)}
    </View>
  );
}

function shape(variant: Variant) {
  switch (variant) {
    case 'row':
      return (
        <View style={styles.row}>
          <Block w={size.thumb} h={size.thumb} r={radius.photo} />
          <View style={styles.rowText}>
            <Block w="80%" h={line.headline} />
            <Block w="40%" h={line.meta} />
          </View>
        </View>
      );
    case 'chips':
      return (
        <View style={styles.chips}>
          {CHIP_WIDTHS.map((w, i) => (
            <Block key={i} w={w} h={touch.minSize} r={radius.pill} />
          ))}
        </View>
      );
    case 'profile':
      return (
        <View style={styles.profile}>
          <View style={styles.profileTop}>
            <Block w={size.avatar} h={size.avatar} r={radius.pill} />
            <View style={styles.rowText}>
              <Block w="60%" h={line.title} />
              <Block w="30%" h={line.meta} />
            </View>
          </View>
          <Block w="90%" h={line.body} />
          <Block w="35%" h={line.headline} />
          <View style={styles.chips}>
            {CHIP_WIDTHS.slice(0, 3).map((w, i) => (
              <Block key={i} w={w} h={touch.minSize} r={radius.pill} />
            ))}
          </View>
        </View>
      );
    case 'card':
    case 'detail':
      return (
        <View style={styles.card}>
          <View
            style={{
              aspectRatio: variant === 'detail' ? aspect.detail : aspect.card,
              backgroundColor: colors.border,
              borderRadius: variant === 'detail' ? 0 : radius.photo,
            }}
          />
          <View style={styles.cardText}>
            <Block w="45%" h={line.meta} />
            <Block w="85%" h={line.headline} />
            <Block w="100%" h={line.body} />
            <Block w="70%" h={line.body} />
          </View>
        </View>
      );
  }
}

const styles = StyleSheet.create({
  card: { marginBottom: space.xl },
  cardText: { gap: space.sm, paddingTop: space.md },
  row: { flexDirection: 'row', alignItems: 'center', gap: space.md, paddingVertical: space.md },
  rowText: { flex: 1, gap: space.sm },
  chips: { flexDirection: 'row', flexWrap: 'wrap', gap: space.sm },
  profile: { gap: space.lg, paddingTop: space.xl },
  profileTop: { flexDirection: 'row', alignItems: 'center', gap: space.lg },
});
