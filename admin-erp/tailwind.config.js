export default {
  content: ['./index.html', './src/**/*.{vue,js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        'af-bg-app': 'var(--bg-app)',
        'af-bg-surface': 'var(--bg-surface)',
        'af-bg-sidebar': 'var(--bg-sidebar)',
        'af-text-primary': 'var(--text-primary)',
        'af-text-muted': 'var(--text-muted)',
        'af-border-subtle': 'var(--border-subtle)',
        'af-border-strong': 'var(--border-strong)',
        'af-accent-primary': 'var(--accent-primary)',
        'af-accent-success': 'var(--accent-success)',
        'af-accent-warning': 'var(--accent-warning)',
        'af-accent-danger': 'var(--accent-danger)',
        'af-premium': 'var(--premium)',
      },
    },
  },
  plugins: [],
}
