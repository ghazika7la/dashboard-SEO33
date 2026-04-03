/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ['./src/**/*.{html,ts}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Sora', 'ui-sans-serif', 'system-ui', 'sans-serif'],
      },
      colors: {
        brand: {
          50: '#eef8ff',
          100: '#d8eeff',
          200: '#b8ddff',
          300: '#86c6ff',
          400: '#4fa7ff',
          500: '#2586ff',
          600: '#1066e0',
          700: '#0f54b5',
          800: '#124993',
          900: '#163f79',
        },
      },
      boxShadow: {
        soft: '0 10px 30px rgba(15, 23, 42, 0.08)',
      },
      backgroundImage: {
        'grid-glow': 'radial-gradient(circle at 20% -20%, rgba(37,134,255,0.2), transparent 45%), radial-gradient(circle at 80% 0%, rgba(16,102,224,0.14), transparent 35%)',
      },
    },
  },
  plugins: [],
};
