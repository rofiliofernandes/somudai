// Import each weight on its own path so only these two files are bundled.
import { Inter_400Regular } from '@expo-google-fonts/inter/400Regular';
import { Inter_600SemiBold } from '@expo-google-fonts/inter/600SemiBold';

// Inter for the web build only (phones use the system font: SF / Roboto).
// The .web.ts suffix keeps these font files out of the Android and iOS apps.
export const appFonts = { Inter_400Regular, Inter_600SemiBold };
