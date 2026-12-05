// Measure each mapped DUT in order, keeping all GUI controls locked between captures.
let relaySequenceRunning = false;
let relaySequenceCancelled = false;

async function startOneRelayCapture() {
  window.userRequestedStop = false;
  const api = window.pywebview.api;
  const config = standaloneConfiguration();
  const driver = document.querySelector('#relay-model').value;
  const port = document.querySelector('#relay-port').value;
  const channels = relaySwitches.filter(button => !button.hidden).map(button => Number(button.dataset.channel));
  if (!['numato', 'lcus2'].includes(driver) || !port) {
    window.showRunValidationError('Select the relay model and controller port before running.');
    return;
  }
  if (!channels.length) {
    window.showRunValidationError('Enable at least one relay channel before running.');
    return;
  }
  beginRunProgress(config, channels.map(channel => `${config.name.trim()}_relay${relayChannelNumber(channel,driver)}`));
  const totalChannels = driver === 'lcus2' ? 2 : 4;
  const output = document.querySelector('#capture-log-output');
  output.textContent = '';
  document.querySelector('#capture-log').hidden = false;
  relaySequenceRunning = true;
  relaySequenceCancelled = false;
  setRunning(true);
  stopButton.disabled = false;
  status.classList.remove('error');
  const checkStop = () => { if (relaySequenceCancelled) throw new Error('Sequence stopped.'); };
  const log = message => {
    status.textContent = message;
    output.textContent += message + '\n';
    output.scrollTop = output.scrollHeight;
  };
  const pause = async () => {
    for (let i = 0; i < 20; i++) {
      checkStop();
      await new Promise(resolve => setTimeout(resolve, 100));
    }
    checkStop();
  };
  const switchRelayChannel = async (channel, enabled) => {
    await api.set_relay(driver, port, channel, enabled);
    relaySwitches.filter(button => Number(button.dataset.channel) === channel).forEach(button => {
      button.setAttribute('aria-pressed', String(enabled));
      button.querySelector('.port-state').textContent = enabled ? 'ON' : 'OFF';
    });
    updateConnectionFlows();
  };
  try {
    log('Disabling all relay channels...');
    for (let channel = 0; channel < totalChannels; channel++) {
      await switchRelayChannel(channel, false);
    }
    await api.set_meter_power(config.port, config.voltage, false);
    displayMeterPower(false);
    for (const channel of channels) {
      checkStop();
      let cursor = 0;
      try {
        log(`Relay ${relayChannelNumber(channel,driver)} ON. Waiting 2 seconds...`);
        await switchRelayChannel(channel, true);
        await pause();
        const measurement = {...config, name: `${config.name.trim()}_relay${relayChannelNumber(channel,driver)}`};
        log(`Measuring ${measurement.name}...`);
        try { await api.start_capture(measurement); }
        catch (error) {
          throw error;
        }
        captureInProgress = true;
        displayMeterPower(null);
        while (true) {
          const result = await api.capture_status(cursor);
          await applyRunEvents(result);
          cursor = result.cursor;
          if (result.lines.length) {
            output.textContent = (output.textContent + result.lines.join('\n') + '\n').slice(-100000);
            output.scrollTop = output.scrollHeight;
          }
          if (!result.running) {
            captureInProgress = false;
            displayMeterPower(result.returncode === 0 ? false : null);
            checkStop();
            const activeBoard = runProgress?.boards.find(board => board.name === runProgress.current);
            const incomplete = result.returncode === 0
              && activeBoard && activeBoard.completed < activeBoard.repeats;
            if (result.returncode !== 0 || incomplete) {
              const message = incomplete
                ? 'Measurement ended before all configured repeats completed.'
                : `Capture exited with code ${result.returncode}.${output.textContent.trim() ? `\n${output.textContent.trim().split('\n').slice(-8).join('\n')}` : ''}`;
              throw new Error(message);
            }
            break;
          }
          await new Promise(resolve => setTimeout(resolve, 500));
        }
      } finally {
        // Capture cleanup must finish before disconnecting the DUT.
        if (captureInProgress) {
          await api.stop_capture();
          let cleanup;
          do {
            cleanup = await api.capture_status(cursor);
            cursor = cleanup.cursor;
            await applyRunEvents(cleanup);
            if (!cleanup.running) break;
            await new Promise(resolve => setTimeout(resolve, 500));
          } while (cleanup.running);
          captureInProgress = false;
        }
        await switchRelayChannel(channel, false);
      }
      log(`Relay ${relayChannelNumber(channel,driver)} OFF. Waiting 2 seconds...`);
      await pause();
    }
    log('Relay sequence completed. Results locations are in the log.');
    finishRunProgress('Completed');
  } catch (error) {
    status.classList.toggle('error', !relaySequenceCancelled);
    log(relaySequenceCancelled ? 'Relay sequence stopped.' : `Relay sequence failed: ${error.message || error}`);
    if (!relaySequenceCancelled) showCriticalAlert(error.message || String(error), 'Relay sequence failed');
    finishRunProgress(relaySequenceCancelled ? 'Stopped' : 'Failed');
  } finally {
    relaySequenceRunning = false;
    setRunning(false);
    stopButton.disabled = false;
    updateMeterControls();
    updateRelayControls();
  }
}

async function stopOneRelayCapture() {
  relaySequenceCancelled = true;
  stopButton.disabled = true;
  status.textContent = 'Stopping relay sequence; waiting for capture cleanup...';
  if (captureInProgress) await stopStandaloneCapture();
}
