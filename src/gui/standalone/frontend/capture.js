// StandAlone delegates measurement, validation and cleanup to the existing CLI.
let captureInProgress = false;
let captureCursor = 0;
let captureCompletion = null;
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

async function startStandaloneCapture(preserveLog = false, config = standaloneConfiguration(), startMethod = 'start_capture', onComplete = null) {
  window.userRequestedStop = false;
  captureCompletion = onComplete;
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
    showCriticalAlert(status.textContent, 'Measurement could not start');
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
      const completionCode = incomplete ? 1 : result.returncode;
      const complete=captureCompletion;captureCompletion=null;
      captureInProgress = false;
      stopButton.disabled = false;
      if (!complete) setRunning(false);
      displayMeterPower(result.returncode === 0 ? false : null);
      updateMeterControls();
      status.classList.toggle('error', unexpectedStop || result.returncode !== 0 && !expectedStop);
      status.textContent = expectedStop ? 'Measurement stopped.'
        : incomplete ? 'Measurement ended before all configured repeats completed.'
        : unexpectedStop ? 'Measurement stopped unexpectedly while capture was active.'
        : result.returncode === 0 ? 'Measurement completed. Results location is in the log.'
        : `Capture exited with code ${result.returncode}. See the log below.`;
      if (unexpectedStop) showCriticalAlert(status.textContent, 'Measurement interrupted');
      finishRunProgress(expectedStop ? 'Stopped' : unexpectedStop || result.returncode !== 0 ? 'Failed' : 'Completed');
      complete?.({code:completionCode,stopped:expectedStop,unexpectedStop});
      return;
    }
  } catch (error) {
    status.classList.add('error');
    status.textContent = `Could not read capture log: ${error.message || error}`;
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
  }
}
