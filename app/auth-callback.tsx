import { useEffect, useState } from 'react';
import { Platform, StyleSheet, View } from 'react-native';
import * as Linking from 'expo-linking';
import { router } from 'expo-router';
import { Button, Screen, Text } from '../src/components';
import { completeSignInFromUrl } from '../src/lib/emailSignIn';
import { useSession } from '../src/hooks/useSession';
import { takeReturnTo } from '../src/lib/returnTo';
import { space } from '../src/theme/tokens';

/** Where magic links and web Google sign-in land. */
export default function AuthCallback() {
  const url = Linking.useLinkingURL();
  const { session, loading } = useSession();
  const [linkFailed, setLinkFailed] = useState(false);
  // Web: once supabase-js has read the URL, no session means the link was
  // expired, already used, or opened in a different browser.
  const failed = linkFailed || (Platform.OS === 'web' && !loading && !session);

  useEffect(() => {
    // On the web, supabase-js finishes sign-in from the URL by itself.
    if (Platform.OS === 'web' || !url) return;
    completeSignInFromUrl(url).catch(() => setLinkFailed(true));
  }, [url]);

  useEffect(() => {
    if (session) router.replace((takeReturnTo() ?? '/') as never);
  }, [session]);

  if (failed) {
    return (
      <Screen>
        <View style={styles.center}>
          <Text variant="title" style={styles.text}>
            That link didn't work
          </Text>
          <Text variant="body" tone="secondary" style={styles.text}>
            It may have expired, been used already, or opened in a different browser from the one you signed in with. Ask for a new one.
          </Text>
          <Button label="Get a new link" onPress={() => router.replace('/welcome')} />
        </View>
      </Screen>
    );
  }

  return (
    <Screen>
      {/* A calm line, not a full-screen spinner (UI guide section 6). */}
      <View style={styles.center}>
        <Text variant="body" tone="secondary" style={styles.text} accessibilityLiveRegion="polite">
          Signing you in…
        </Text>
      </View>
    </Screen>
  );
}

const styles = StyleSheet.create({
  center: { flex: 1, justifyContent: 'center', gap: space.lg },
  text: { textAlign: 'center' },
});
