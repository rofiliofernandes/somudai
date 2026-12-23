import { useEffect, useState } from 'react';
import {
  KeyboardAvoidingView,
  Linking,
  Platform,
  Pressable,
  ScrollView,
  StyleSheet,
  TextInput,
  View,
  useWindowDimensions,
} from 'react-native';
import { router, useLocalSearchParams } from 'expo-router';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { Image } from 'expo-image';
import { LinearGradient } from 'expo-linear-gradient';
import { Button, Text } from '../../src/components';
import { isGoogleSignInAvailable, signInWithGoogle } from '../../src/lib/googleSignIn';
import { inboxFor, isValidEmail, sendLinkErrorMessage, sendMagicLink } from '../../src/lib/emailSignIn';
import { setReturnTo } from '../../src/lib/returnTo';
import { pickWelcomeScene } from '../../src/lib/welcomeScene';
import { LOGO_WHITE, WELCOME_SCENES } from '../../src/config/art';
import {
  colors,
  fontFamily,
  layout,
  radius,
  screenPadding,
  size,
  space,
  stroke,
  touch,
  type as typeTokens,
} from '../../src/theme/tokens';

const RESEND_AFTER_SECONDS = 30;
const CLEAR = `${colors.bg}00`;

type Mode = 'start' | 'sent';

/**
 * Sign in, set in a scene of Goa from above: people doing something together,
 * with the ground fading into the page the form sits on. Phones: scene above,
 * form below. Wide screens: scene on the left, form on the right.
 */
export default function Welcome() {
  const { returnTo, scene: sceneName } = useLocalSearchParams<{ returnTo?: string; scene?: string }>();
  const { width, height } = useWindowDimensions();
  const insets = useSafeAreaInsets();
  const wide = width >= layout.wideFrom;

  // One scene per visit. /welcome?scene=river shows a particular one.
  const [picked] = useState(() => pickWelcomeScene(WELCOME_SCENES.length));
  const scene = WELCOME_SCENES.find((s) => s.name === sceneName) ?? WELCOME_SCENES[picked] ?? WELCOME_SCENES[0];

  const [mode, setMode] = useState<Mode>('start');
  // With Google on, email is the second choice and opens on request.
  const [emailOpen, setEmailOpen] = useState(!isGoogleSignInAvailable);
  const [email, setEmail] = useState('');
  const [focused, setFocused] = useState(false);
  const [busy, setBusy] = useState<'google' | 'email' | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [resendIn, setResendIn] = useState(0);

  useEffect(() => {
    if (returnTo) setReturnTo(returnTo);
  }, [returnTo]);

  useEffect(() => {
    if (resendIn <= 0) return;
    const t = setTimeout(() => setResendIn((s) => s - 1), 1000);
    return () => clearTimeout(t);
  }, [resendIn]);

  const google = async () => {
    setError(null);
    setBusy('google');
    try {
      await signInWithGoogle();
      // The gate moves us on once the session arrives.
    } catch {
      setError("Google sign-in didn't work. Try again.");
    } finally {
      setBusy(null);
    }
  };

  const sendLink = async () => {
    setError(null);
    if (!isValidEmail(email)) {
      setError('Enter your full email address, like name@example.com.');
      return;
    }
    setBusy('email');
    try {
      await sendMagicLink(email);
      setMode('sent');
      setResendIn(RESEND_AFTER_SECONDS);
    } catch (e) {
      setError(sendLinkErrorMessage(e));
    } finally {
      setBusy(null);
    }
  };

  const hero = width >= layout.heroWideFrom ? 'heroWide' : 'hero';
  // Short phones give up picture before they give up any of the form.
  const artHeight = Math.max(size.welcomeArtMin, Math.min(height * 0.52, height - size.welcomeFormHeight));
  const inbox = inboxFor(email);

  const start = (
    <>
      <Text variant={hero} accessibilityRole="header">
        See what matters.{'\n'}Connect. Tap.
      </Text>
      <Text variant="body" tone="secondary" style={styles.sub}>
        Turn care into action.
      </Text>
      <View style={styles.actions}>
        {isGoogleSignInAvailable ? (
          <Button label="Continue with Google" onPress={google} loading={busy === 'google'} disabled={busy === 'email'} />
        ) : null}
        {emailOpen ? (
          <>
            <TextInput
              value={email}
              onChangeText={(v) => {
                setEmail(v);
                setError(null);
              }}
              onFocus={() => setFocused(true)}
              onBlur={() => setFocused(false)}
              placeholder="Your email address"
              placeholderTextColor={colors.inkSecondary}
              autoCapitalize="none"
              autoComplete="email"
              autoCorrect={false}
              inputMode="email"
              textContentType="emailAddress"
              returnKeyType="send"
              onSubmitEditing={sendLink}
              accessibilityLabel="Email address"
              style={[styles.input, focused && styles.inputFocused, !!error && styles.inputError]}
            />
            <Button
              label="Email me a sign-in link"
              variant={isGoogleSignInAvailable ? 'secondary' : 'primary'}
              onPress={sendLink}
              loading={busy === 'email'}
            />
          </>
        ) : (
          <Button
            label="Continue with email"
            variant="secondary"
            onPress={() => {
              setError(null);
              setEmailOpen(true);
            }}
            disabled={busy !== null}
          />
        )}
      </View>
    </>
  );

  const sent = (
    <>
      <Text variant={hero} accessibilityRole="header">
        Check your inbox
      </Text>
      <Text variant="body" tone="secondary" style={styles.sub}>
        We sent a sign-in link to{' '}
        <Text variant="body" style={styles.strong}>
          {email.trim()}
        </Text>
        . Open it in this same browser or phone.
      </Text>
      <View style={styles.actions}>
        {inbox ? <Button label={inbox.label} onPress={() => void Linking.openURL(inbox.url)} /> : null}
        <View style={styles.links}>
          <TextLink
            label={resendIn > 0 ? `Send again in ${resendIn}s` : 'Send again'}
            onPress={sendLink}
            disabled={resendIn > 0 || busy !== null}
          />
          <TextLink
            label="Change email"
            onPress={() => {
              setError(null);
              setMode('start');
            }}
          />
        </View>
      </View>
    </>
  );

  const form = (
    <View style={styles.form}>
      {mode === 'start' ? start : sent}
      {error ? (
        <Text variant="meta" tone="danger" style={styles.error} accessibilityLiveRegion="polite">
          {error}
        </Text>
      ) : null}
    </View>
  );

  const legal = (
    <Text variant="meta" tone="secondary">
      By continuing you agree to our{' '}
      <Text variant="meta" tone="secondary" style={styles.link} onPress={() => router.push('/terms')} accessibilityRole="link">
        Terms
      </Text>{' '}
      and{' '}
      <Text variant="meta" tone="secondary" style={styles.link} onPress={() => router.push('/privacy')} accessibilityRole="link">
        Privacy Policy
      </Text>
    </Text>
  );

  const wordmark = (
    <View style={[styles.wordmark, wide ? styles.wordmarkWide : { top: insets.top + space.lg }]}>
      <Image source={LOGO_WHITE} style={styles.logo} contentFit="contain" accessible={false} />
      <Text variant="title" tone="onInk">
        Somudai
      </Text>
    </View>
  );

  if (wide) {
    return (
      <View style={[styles.root, styles.row]}>
        <View style={styles.artWide}>
          <Image source={scene.wide} style={StyleSheet.absoluteFill} contentFit="cover" contentPosition="right" accessible={false} />
          <LinearGradient colors={[CLEAR, colors.bg]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 0 }} style={styles.fadeRight} />
          {wordmark}
        </View>
        <View style={styles.panel}>
          <ScrollView contentContainerStyle={styles.panelContent} keyboardShouldPersistTaps="handled">
            <View style={styles.panelMiddle}>{form}</View>
            <View style={styles.form}>{legal}</View>
          </ScrollView>
        </View>
      </View>
    );
  }

  return (
    <KeyboardAvoidingView style={styles.root} behavior={Platform.OS === 'ios' ? 'padding' : undefined}>
      <ScrollView contentContainerStyle={styles.scroll} keyboardShouldPersistTaps="handled" bounces={false}>
        <View style={{ height: artHeight }}>
          <Image source={scene.tall} style={StyleSheet.absoluteFill} contentFit="cover" contentPosition={{ top: '70%', left: '50%' }} accessible={false} />
          <LinearGradient colors={[CLEAR, colors.bg]} style={styles.fadeDown} />
          {wordmark}
        </View>
        <View style={[styles.content, { paddingBottom: Math.max(insets.bottom, space.lg) }]}>
          {form}
          <View style={[styles.form, styles.bottom]}>{legal}</View>
        </View>
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

function TextLink({ label, onPress, disabled }: { label: string; onPress: () => void; disabled?: boolean }) {
  return (
    <Pressable
      onPress={onPress}
      disabled={disabled}
      accessibilityRole="button"
      accessibilityState={{ disabled: !!disabled }}
      style={styles.textLink}
    >
      <Text variant="body" tone={disabled ? 'secondary' : 'ink'} style={disabled ? null : styles.strong}>
        {label}
      </Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1, backgroundColor: colors.bg },
  row: { flexDirection: 'row' },
  scroll: { flexGrow: 1 },
  artWide: { width: '60%', overflow: 'hidden' },
  fadeRight: { position: 'absolute', top: 0, bottom: 0, right: 0, width: size.welcomeFade },
  fadeDown: { position: 'absolute', left: 0, right: 0, bottom: 0, height: size.welcomeFade },
  wordmark: { position: 'absolute', left: screenPadding, flexDirection: 'row', alignItems: 'center', gap: space.sm },
  wordmarkWide: { left: space.xxl, top: space.xxl },
  logo: { width: size.logoWidth, height: size.logoHeight },
  panel: { width: '40%' },
  panelContent: { flexGrow: 1, paddingLeft: space.xl, paddingRight: space.xxxl, paddingVertical: space.xxl },
  panelMiddle: { flex: 1, justifyContent: 'center' },
  content: { flex: 1, paddingHorizontal: screenPadding, paddingTop: space.xs },
  form: { width: '100%', maxWidth: size.welcomeForm, alignSelf: 'center' },
  bottom: { marginTop: 'auto', paddingTop: space.xl },
  sub: { marginTop: space.md },
  strong: { fontWeight: '600', color: colors.ink },
  actions: { marginTop: space.xl, gap: space.md },
  input: {
    fontSize: typeTokens.headline.fontSize, // 16+ also stops phones zooming into the field
    minHeight: size.button,
    borderWidth: stroke.card,
    borderColor: colors.border,
    borderRadius: radius.pill,
    paddingHorizontal: space.xl,
    backgroundColor: colors.surface,
    color: colors.ink,
    ...(Platform.OS === 'web' ? { fontFamily: fontFamily.webRegular, outlineWidth: 0 } : null),
  },
  inputFocused: { borderColor: colors.ink },
  inputError: { borderColor: colors.danger },
  links: { flexDirection: 'row', justifyContent: 'space-between' },
  textLink: { minHeight: touch.minSize, justifyContent: 'center' },
  error: { marginTop: space.md },
  link: { textDecorationLine: 'underline' },
});
