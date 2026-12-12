import type { ExpoConfig } from 'expo/config';
import site from './site.config.json';

// The domain lives only in site.config.json. Change it there.
//
// Env: EXPO_PUBLIC_* values are read from process.env at build time. On EAS
// they come from the EAS environment named in eas.json (preview -> dev
// Supabase); locally they come from .env. Nothing secret goes in EXPO_PUBLIC_.

// Paste the ID that `eas init` prints here (one line, not secret).
const EAS_PROJECT_ID = '';
const config: ExpoConfig = {
  name: 'Somudai',
  slug: 'somudai',
  version: '1.0.0',
  orientation: 'portrait',
  scheme: 'somudai',
  icon: './assets/icon.png',
  userInterfaceStyle: 'light',
  backgroundColor: '#FAFAF8',
  ios: {
    supportsTablet: false,
    bundleIdentifier: 'app.somudai',
    associatedDomains: [`applinks:${site.domain}`],
  },
  android: {
    package: 'app.somudai',
    // Starting value only: eas.json uses appVersionSource "remote", so EAS
    // keeps the real versionCode on its servers and bumps it for production.
    versionCode: 1,
    adaptiveIcon: {
      backgroundColor: '#FAFAF8',
      foregroundImage: './assets/android-icon-foreground.png',
      backgroundImage: './assets/android-icon-background.png',
      monochromeImage: './assets/android-icon-monochrome.png',
    },
    predictiveBackGestureEnabled: false,
    intentFilters: [
      {
        action: 'VIEW',
        autoVerify: true,
        data: [{ scheme: 'https', host: site.domain, pathPrefix: '/post' }],
        category: ['BROWSABLE', 'DEFAULT'],
      },
    ],
  },
  web: {
    output: 'single',
    favicon: './assets/favicon.png',
    bundler: 'metro',
  },
  plugins: [
    'expo-router',
    [
      'expo-splash-screen',
      {
        image: './assets/splash-icon.png',
        imageWidth: 120,
        resizeMode: 'contain',
        backgroundColor: '#FAFAF8',
      },
    ],
    'expo-secure-store',
    'expo-image',
    'expo-web-browser',
    // iOS needs the reversed iOS client ID as a URL scheme for native Google sign-in.
    ...(process.env.EXPO_PUBLIC_GOOGLE_IOS_URL_SCHEME
      ? [
          [
            '@react-native-google-signin/google-signin',
            { iosUrlScheme: process.env.EXPO_PUBLIC_GOOGLE_IOS_URL_SCHEME },
          ] as [string, object],
        ]
      : []),
    'expo-localization',
    // Upload source maps to Sentry only when a SENTRY_AUTH_TOKEN exists;
    // without one the upload step would fail the Android build.
    ['@sentry/react-native', { disableAutoUpload: !process.env.SENTRY_AUTH_TOKEN }],
  ],
  experiments: {
    typedRoutes: true,
  },
  extra: {
    domain: site.domain,
    ...(EAS_PROJECT_ID ? { eas: { projectId: EAS_PROJECT_ID } } : {}),
  },
};

export default config;
