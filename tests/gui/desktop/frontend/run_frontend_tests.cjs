const { spawnSync } = require('node:child_process');
const { readdirSync } = require('node:fs');
const path = require('node:path');

const root = path.resolve(__dirname, '..', '..', '..', '..');
const groups = {
  gui: [__dirname],
  demo: [path.join(root, 'tests', 'gui_demo', 'frontend')],
  all: [__dirname, path.join(root, 'tests', 'gui_demo', 'frontend')],
};
const selection = process.argv[2] || 'all';
const testDirectories = groups[selection];
if (!testDirectories) {
  console.error(`Unknown frontend test group: ${selection}. Choose gui, demo, or all.`);
  process.exit(2);
}
const files = testDirectories.flatMap((directory) =>
  readdirSync(directory)
    .filter((name) => name.startsWith('test_') && name.endsWith('.cjs'))
    .sort()
    .map((name) => path.join(directory, name)),
);

if (files.length === 0) {
  console.error(`No frontend tests found in ${testDirectories.join(', ')}`);
  process.exit(1);
}

const result = spawnSync(process.execPath, ['--test', ...files], {
  cwd: root,
  stdio: 'inherit',
});

if (result.error) {
  console.error(result.error.message);
  process.exit(1);
}
process.exit(result.status ?? 1);
