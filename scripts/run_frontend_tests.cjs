const { spawnSync } = require('node:child_process');
const { readdirSync } = require('node:fs');
const path = require('node:path');

const root = path.resolve(__dirname, '..');
const testDirectory = path.join(root, 'tests', 'frontend');
const files = readdirSync(testDirectory)
  .filter((name) => name.startsWith('test_') && name.endsWith('.cjs'))
  .sort()
  .map((name) => path.join(testDirectory, name));

if (files.length === 0) {
  console.error(`No frontend tests found in ${testDirectory}`);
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
