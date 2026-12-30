import type { Config } from 'tailwindcss';

/**
 * Tailwind CSS configuration for Memory Illusion Lab frontend.
 * Includes the custom colour palette and font families required by the design system.
 */
const config: Config = {
  // Paths to all of the template files in the project
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
    './src/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      // Custom colour palette (primary dark, accent, light surfaces)
      colors: {
        midnightNavy: '#0B1020',
        deepIndigo: '#17152F',
        electricLavender: '#A78BFA',
        softViolet: '#8B5CF6',
        cyanAccent: '#67E8F9',
        warmIvory: '#F7F5F0',
        softWhite: '#FFFFFF',
        mutedLavenderBg: '#F0EDFA',
        // Preserve existing palette for compatibility
        background: '#F8FAFC',
        surface: '#FFFFFF',
        primary: {
          50: '#EEF2F6',
          100: '#E2E8F0',
          500: '#334155',
          800: '#1E293B',
          900: '#0F172A',
          950: '#0A0F1D',
        },
        accent: {
          50: '#F0FDFA',
          100: '#CCFBF1',
          500: '#14B8A6',
          600: '#0D9488',
          700: '#0F766E',
        },
        lavender: {
          50: '#EEF2FF',
          100: '#E0E7FF',
          200: '#C7D2FE',
          500: '#6366F1',
          600: '#4F46E5',
        },
      },
      // Font families used throughout the app (Space Grotesk for headings, Inter for body)
      fontFamily: {
        display: ['"Space Grotesk"', 'sans-serif'],
        body: ['Inter', 'sans-serif'],
      },
    },
  },
  plugins: [],
};

export default config;
