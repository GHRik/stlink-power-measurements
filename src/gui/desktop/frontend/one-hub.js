// One-hub preparation reuses the existing upload runner and StandAlone capture.
let oneHubPreparing = false;
let oneHubCancelled = false;

async function startOneHubCapture(options = {}) {
  window.userRequestedStop = false;
  const api = window.pywebview.api;
  const config = options.config || standaloneConfiguration();
  const value = id => document.querySelector(`#${id}`).value;
  const hub = options.hub || {driver: value('hub-model'), serial: value('hub-serial'),
    port: Number(hub2Switches[0].dataset.port)};
  const sketchInput = document.querySelector('#dut1-sketch');
  const sketch = options.sketch || sketchInput.dataset.path
    || (demoMode ? sketchInput.dataset.demoPath || sketchInput.files[0]?.name || '' : '');
  if (!hubConfigured(document.querySelector('.upload-hub'))) {
    window.showRunValidationError('Select the hub model and serial number before running.');
    options.onComplete?.({code:1,stopped:false,error:new Error(status.textContent)});
    return;
  }
  if (!sketch) {
    window.showRunValidationError('Select a DUT sketch before running.', 'No sketch selected');
    options.onComplete?.({code:1,stopped:false,error:new Error(status.textContent)});
    return;
  }
  const board = options.board || value('dut1-profile');
  const uploadPort = options.uploadPort || value('dut1-port');
  if (!board) {
    window.showRunValidationError('Select a board profile for DUT 1.');
    options.onComplete?.({code:1,stopped:false,error:new Error(status.textContent)});
    return;
  }
  if (!uploadPort) {
    window.showRunValidationError('Select the DUT upload port before running.');
    options.onComplete?.({code:1,stopped:false,error:new Error(status.textContent)});
    return;
  }
  oneHubPreparing = true;
  beginRunProgress(config, [config.name], true);
  oneHubCancelled = false;
  setRunning(true);
  stopButton.disabled = false;
  const output = document.querySelector('#capture-log-output');
  output.textContent = '';
  document.querySelector('#capture-log').hidden = false;
  const checkStop = () => { if (oneHubCancelled) throw new Error('Setup stopped.'); };
  const log = message => {
    status.textContent = message;
    output.textContent += message + '\n';
    output.scrollTop = output.scrollHeight;
  };
  const pause = async milliseconds => {
    for (let remaining = milliseconds; remaining > 0; remaining -= 100) {
      checkStop();
      await new Promise(resolve => setTimeout(resolve, Math.min(100, remaining)));
    }
    checkStop();
  };
  const switchHub = async enabled => {
    const result = await api.set_hub_port(hub.driver, hub.serial, hub.port, enabled);
    log(`Hub ${hub.serial}, physical port ${hub.port}: ${result?.readback || (enabled ? 'ON confirmed' : 'OFF confirmed')}`);
    hub2Switches[0].setAttribute('aria-pressed', String(enabled));
    hub2Switches[0].querySelector('.port-state').textContent = enabled ? 'ON' : 'OFF';
    updateConnectionFlows();
  };
  const probe = async () => {
    try {
      await api.set_meter_power(config.port, config.voltage, true);
      displayMeterPower(true);
    } finally {
      await api.set_meter_power(config.port, config.voltage, false);
      displayMeterPower(false);
    }
  };
  const confirm = async message => {
    checkStop();
    log(message);
    if (!await api.confirm_connection(message)) oneHubCancelled = true;
    checkStop();
  };
  try {
    log('Disabling DUT USB port...');
    await switchHub(false);
    checkStop();
    log('Checking STLINK: OUT ON / OFF...');
    await probe();
    await confirm('Please disconnect STLINK from the PC before uploading firmware. Leaving it connected during upload can damage STLINK. Disconnect it, then click OK.');
    log('Enabling DUT USB port...');
    await switchHub(true);
    await pause(2000);
    log('Compiling and uploading firmware...');
    await applyRunEvents({events: [{type: 'upload', name: config.name, state: 'started'}]});
    await api.start_upload(board, uploadPort, sketch);
    let cursor = 0;
    while (true) {
      const result = await api.capture_status(cursor);
      await applyRunEvents(result);
      cursor = result.cursor;
      if (result.lines.length) {
        output.textContent = (output.textContent + result.lines.join('\n') + '\n').slice(-100000);
        output.scrollTop = output.scrollHeight;
      }
      if (!result.running) {
        checkStop();
        if (result.returncode !== 0) {
          const logTail = output.textContent.trim().split('\n').slice(-8).join('\n');
          throw new Error(`Upload exited with code ${result.returncode}.${logTail ? `\n${logTail}` : ''}`);
        }
        break;
      }
      await new Promise(resolve => setTimeout(resolve, 500));
    }
    await switchHub(false);
    await applyRunEvents({events: [{type: 'upload', name: config.name, state: 'completed'}]});
    await confirm('Firmware uploaded. The DUT USB port is now OFF. Please connect STLINK to the PC, then click OK.');
    for (let attempt = 1; attempt <= 3; attempt++) {
      checkStop();
      log(`Checking STLINK: OUT ON / OFF (attempt ${attempt}/3)...`);
      try { await probe(); break; }
      catch (error) {
        displayMeterPower(null);
        if (attempt === 3) throw error;
        log(`STLINK check failed: ${error.message || error}. Retrying in 5 seconds...`);
        await pause(5000);
      }
    }
    checkStop();
    oneHubPreparing = false;
    await startStandaloneCapture(true, config, 'start_capture', options.onComplete);
  } catch (error) {
    // Do not enable measurement power after an incomplete preparation.
    try { await switchHub(false); } catch (cleanupError) { log(`USB cleanup failed: ${cleanupError.message || cleanupError}`); }
    oneHubPreparing = false;
    if (!options.onComplete) setRunning(false);
    updateMeterControls();
    status.classList.toggle('error', !oneHubCancelled);
    log(oneHubCancelled ? 'Setup stopped. Measurement was not started.' : `One hub setup failed: ${error.message || error}`);
    if (!oneHubCancelled) showCriticalAlert(error.message || String(error), 'One hub setup failed');
    finishRunProgress(oneHubCancelled ? 'Stopped' : 'Failed');
    options.onComplete?.({code:oneHubCancelled?130:1,stopped:oneHubCancelled,error});
  }
}

function stopOneHubPreparation() {
  oneHubCancelled = true;
  stopButton.disabled = true;
  status.textContent = 'Stopping setup. If upload is active, waiting for it to finish...';
}
