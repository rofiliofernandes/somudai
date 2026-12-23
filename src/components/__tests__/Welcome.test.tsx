import { fireEvent, render, screen } from '@testing-library/react-native';

jest.mock('expo-router', () => ({ useLocalSearchParams: () => ({}), router: { push: jest.fn() } }));
// The components index pulls in hooks that import the Supabase client.
jest.mock('../../lib/supabase', () => ({ supabase: {} }));
jest.mock('../../lib/emailSignIn', () => ({
  ...jest.requireActual('../../lib/emailSignIn'),
  sendMagicLink: jest.fn(() => Promise.resolve()),
}));
jest.mock('../../lib/returnTo', () => ({ setReturnTo: jest.fn() }));
jest.mock('react-native-safe-area-context', () => ({
  useSafeAreaInsets: () => ({ top: 0, bottom: 0, left: 0, right: 0 }),
  SafeAreaView: 'SafeAreaView',
}));
jest.mock('../PostImage', () => ({ PostImage: () => null }));
jest.mock('@expo/vector-icons', () => ({ Ionicons: () => null }));

let mockGoogleAvailable = false;
jest.mock('../../lib/googleSignIn', () => ({
  get isGoogleSignInAvailable() {
    return mockGoogleAvailable;
  },
  signInWithGoogle: jest.fn(),
}));

// eslint-disable-next-line import/first
import Welcome from '../../../app/(auth)/welcome';

function loadWelcome(googleAvailable: boolean) {
  mockGoogleAvailable = googleAvailable;
  return Welcome;
}

it('without Google, the email field is right there', async () => {
  const Welcome = loadWelcome(false);
  await render(<Welcome />);
  expect(screen.queryByText('Continue with Google')).toBeNull();
  expect(screen.getByLabelText('Email address')).toBeTruthy();
  expect(screen.getByText('Email me a sign-in link')).toBeTruthy();
});

it('with Google, email opens on request', async () => {
  const Welcome = loadWelcome(true);
  await render(<Welcome />);
  expect(screen.getByText('Continue with Google')).toBeTruthy();
  expect(screen.queryByLabelText('Email address')).toBeNull();
  await fireEvent.press(screen.getByText('Continue with email'));
  expect(screen.getByLabelText('Email address')).toBeTruthy();
});

it('says where the link went and offers the inbox', async () => {
  const Welcome = loadWelcome(false);
  await render(<Welcome />);
  await fireEvent.changeText(screen.getByLabelText('Email address'), 'asha@gmail.com');
  await fireEvent.press(screen.getByText('Email me a sign-in link'));
  expect(await screen.findByText('Check your inbox')).toBeTruthy();
  expect(screen.getByText('asha@gmail.com')).toBeTruthy();
  expect(screen.getByText('Open Gmail')).toBeTruthy();
});
