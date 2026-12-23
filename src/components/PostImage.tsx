import { useState } from 'react';
import { StyleSheet, View, type StyleProp, type ViewStyle } from 'react-native';
import { Image } from 'expo-image';
import { colors, motion } from '../theme/tokens';
import { imageUrl } from '../lib/images';

type Props = {
  path: string | null;
  /** A bundled illustration shown when there's no photo, or the photo fails to load. */
  fallback?: number;
  aspectRatio?: number;
  size?: number;
  rounded?: number;
  style?: StyleProp<ViewStyle>;
};

/** A cropped, never-stretched photo with a fixed shape so lists don't jump. */
export function PostImage({ path, fallback, aspectRatio, size, rounded = 0, style }: Props) {
  const uri = imageUrl(path);
  const [failed, setFailed] = useState(false);
  const source = uri && !failed ? { uri } : fallback;
  const shape: ViewStyle = size ? { width: size, height: size } : { width: '100%', aspectRatio };
  return (
    <View style={[shape, { borderRadius: rounded, overflow: 'hidden', backgroundColor: colors.border }, style]}>
      {source !== undefined ? (
        <Image
          source={source}
          style={StyleSheet.absoluteFill}
          contentFit="cover"
          transition={motion.fade}
          cachePolicy="memory-disk"
          onError={() => setFailed(true)}
          accessibilityIgnoresInvertColors
        />
      ) : null}
    </View>
  );
}
