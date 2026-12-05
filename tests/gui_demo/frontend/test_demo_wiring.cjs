const {test}=require('node:test'),assert=require('node:assert/strict');
const fs=require('node:fs');

test('Demo uses the shared GUI frontend and supplies synthetic results through its API',()=>{
  const html=fs.readFileSync('src/gui/desktop/frontend/index.html','utf8');
  const demo=fs.readFileSync('src/gui_demo/frontend/demo.js','utf8');
  const api=fs.readFileSync('src/gui_demo/backend/api.py','utf8');
  assert.match(html,/src="\.\.\/\.\.\/\.\.\/gui_demo\/frontend\/demo\.js"/);
  assert.doesNotMatch(html,/startDemoRun/);
  assert.match(html,/\(desktopReady \|\| demoMode\) && currentLayout === 'hil'/);
  assert.doesNotMatch(demo,/function saveDemoCaptureResult/);
  assert.match(demo,/updateResult\(`demo:\$\{session\}`\)/);
  assert.doesNotMatch(demo,/function startDemoRun/);
  assert.match(api,/def start_capture\(/);
  assert.match(api,/def start_hil\(/);
  assert.match(api,/def capture_status\(/);
  assert.match(api,/"demo_result_ready"/);
  assert.match(api,/"results_ready"[\s\S]*session=f"demo:\{result_session\}"/);
  assert.match(api,/def is_demo\(/);
  assert.match(api,/def list_ports\(/);
});
