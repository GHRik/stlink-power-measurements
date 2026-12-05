// StandAlone delegates measurement, validation and cleanup to the existing CLI.
let captureInProgress = false;
let captureCursor = 0;
let captureCompletion = null;
let capturePollError = '';
window.userRequestedStop = false;

function standaloneConfiguration() {
  const value = id => document.querySelector(`#${id}`).value;
  return {
    port: value('meter-port'), name: value('test-name'), description: value('test-description'),
    repeats: value('measurement-repeats'), seconds: value('measurement-seconds'), hz: value('measurement-hz'),
    trigger_delay_ms: value('measurement-trigger-delay'),
    voltage: value('measurement-voltage'), warmup_seconds: value('measurement-warmup'),
    controller: document.querySelector('#measurement-controller').dataset.path || '',
  };
}

function validateStlinkConfiguration(config, {requireName = false} = {}) {
  const fail = message => {
    window.showRunValidationError(message, 'Check STLINK configuration');
    return false;
  };
  const seconds = Number(config.seconds);
  const repeats = Number(config.repeats);
  const hz = Number(config.hz);
  const voltage = Number(config.voltage);
  const warmup = Number(config.warmup_seconds);
  const triggerDelay = Number(config.trigger_delay_ms);
  const allowedRates = [...document.querySelector('#measurement-hz').options].map(option => Number(option.value));

  if (!config.port) return fail('Select the STLINK COM port.');
  if (requireName && !config.name.trim()) return fail('Enter a test name.');
  if (config.name.trim() && !/^[A-Za-z0-9_-]+$/.test(config.name.trim()) && currentLayout !== 'hil') {
    return fail('Test name may contain only English letters, numbers, hyphens and underscores.');
  }
  if (!Number.isInteger(hz) || !allowedRates.includes(hz)) return fail('Select a supported STLINK sampling rate.');
  if (!Number.isFinite(seconds) || seconds <= 0 || seconds > 3600) {
    return fail('Capture time must be greater than 0 and no more than 3600 seconds.');
  }
  if (!/^\d+$/.test(String(config.repeats).trim()) || !Number.isInteger(repeats) || repeats < 1) {
    return fail('Repeats must be a whole number of at least 1.');
  }
  if (!Number.isFinite(voltage) || voltage < 1.6 || voltage > 3.6
      || Math.abs(voltage * 10 - Math.round(voltage * 10)) > 1e-8) {
    return fail('OUT voltage must be from 1.6 to 3.6 V in 0.1 V steps.');
  }
  if (!Number.isFinite(warmup) || warmup < 0 || warmup > 3600) {
    return fail('Warm-up must be from 0 to 3600 seconds.');
  }
  if (String(config.warmup_seconds).trim() === '') return fail('Enter warm-up from 0 to 3600 seconds.');
  if (String(config.trigger_delay_ms).trim() === '') return fail('Enter a trigger delay from 0 to 16383 ms.');
  if (!/^\d+$/.test(String(config.trigger_delay_ms).trim())
      || !Number.isInteger(triggerDelay) || triggerDelay < 0 || triggerDelay > 16383) {
    return fail('Trigger delay must be a whole number from 0 to 16383 ms.');
  }
  if (Math.abs(seconds * hz - Math.round(seconds * hz)) > 1e-7) {
    return fail('Capture time multiplied by sampling rate must give a whole number of samples.');
  }
  return true;
}
window.validateStlinkConfiguration = validateStlinkConfiguration;

async function startStandaloneCapture(preserveLog = false, config = standaloneConfiguration(), startMethod = 'start_capture', onComplete = null) {
  window.userRequestedStop = false;
  captureCompletion = onComplete;
  capturePollError = '';
  if (!preserveLog) beginRunProgress(config, startMethod === 'start_hil'
    ? config.boards.map(board => `${config.name.trim()}_${board.upload_profile}-relay${relayChannelNumber(board.relay,config.relay.driver)}`) : [config.name], startMethod === 'start_hil');
  if (!isRunning) setRunning(true);
  stopButton.disabled = true;
  captureCursor = 0;
  const output = document.querySelector('#capture-log-output');
  if (!preserveLog) output.textContent = '';
  document.querySelector('#capture-log').hidden = false;
  status.classList.remove('error');
  status.textContent = 'Starting measurement…';
  try {
    const started = await window.pywebview.api[startMethod](config);
    if (started?.board_names && runProgress) {
      runProgress.boards.forEach((board, index) => { board.name = started.board_names[index]; });
      renderRunProgress();
    }
    displayMeterPower(null);
    captureInProgress = true;
    stopButton.disabled = false;
    status.textContent = 'Measurement running. See the log below.';
    pollCapture();
  } catch (error) {
    stopButton.disabled = false;
    if (!onComplete) setRunning(false);
    displayMeterPower(null);
    updateMeterControls();
    status.classList.add('error');
    status.textContent = `Could not start capture: ${error.message || error}`;
    if (!onComplete) showCriticalAlert(status.textContent, 'Measurement could not start');
    finishRunProgress('Failed to start');
    captureCompletion = null;
    onComplete?.({code:1,stopped:false,error});
  }
}

async function pollCapture() {
  if (!captureInProgress) return;
  try {
    const result = await window.pywebview.api.capture_status(captureCursor);
    await applyRunEvents(result);
    captureCursor = result.cursor;
    const output = document.querySelector('#capture-log-output');
    if (result.lines.length) {
      output.textContent = (output.textContent + result.lines.join('\n') + '\n').slice(-100000);
      output.scrollTop = output.scrollHeight;
    }
    if (!result.running) {
      const stopped=result.stopping || result.returncode===130;
      const expectedStop = stopped && window.userRequestedStop;
      const incomplete = result.returncode === 0 && !stopped
        && runProgress?.boards.some(board => board.completed < board.repeats);
      const unexpectedStop = stopped && !expectedStop || Boolean(incomplete);
      const failed = result.returncode !== 0 && !expectedStop && !stopped;
      const completionCode = incomplete ? 1 : result.returncode;
      const complete=captureCompletion;captureCompletion=null;
      captureInProgress = false;
      stopButton.disabled = false;
      if (!complete) setRunning(false);
      displayMeterPower(result.returncode === 0 ? false : null);
      updateMeterControls();
      status.classList.toggle('error', unexpectedStop || result.returncode !== 0 && !expectedStop);
      const logTail = output.textContent.trim().split('\n').slice(-8).join('\n');
      const failureMessage = capturePollError || (incomplete
        ? 'Measurement ended before all configured repeats completed.'
        : `Capture exited with code ${result.returncode}.${logTail ? `\n${logTail}` : ''}`);
      status.textContent = expectedStop ? 'Measurement stopped.'
        : incomplete ? 'Measurement ended before all configured repeats completed.'
        : unexpectedStop ? (capturePollError || 'Measurement stopped unexpectedly while capture was active.')
        : result.returncode === 0 ? 'Measurement completed. Results location is in the log.'
        : failureMessage;
      if ((unexpectedStop || failed) && !complete) {
        showCriticalAlert(failureMessage, failed ? 'Measurement failed' : 'Measurement interrupted');
      }
      finishRunProgress(expectedStop ? 'Stopped' : unexpectedStop || failed ? 'Failed' : 'Completed');
      complete?.({code:completionCode,stopped:expectedStop,unexpectedStop:unexpectedStop || failed,
        error: failed || unexpectedStop ? new Error(failureMessage) : undefined});
      return;
    }
  } catch (error) {
    capturePollError = `Could not read capture status: ${error.message || error}`;
    status.classList.add('error');
    status.textContent = `${capturePollError} Stopping capture...`;
    showCriticalAlert(capturePollError, 'Capture monitoring failed');
    try { await window.pywebview.api.stop_capture(); }
    catch (stopError) { capturePollError += `\nCould not stop capture: ${stopError.message || stopError}`; }
  }
  setTimeout(pollCapture, 500);
}

async function stopStandaloneCapture() {
  stopButton.disabled = true;
  status.textContent = 'Stopping measurement; waiting for cleanup…';
  try {
    await window.pywebview.api.stop_capture();
  } catch (error) {
    stopButton.disabled = false;
    status.classList.add('error');
    status.textContent = `Could not stop capture: ${error.message || error}`;
    showCriticalAlert(status.textContent, 'Could not stop measurement');
  }
}
