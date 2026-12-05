// Export the selected DUT mappings; Python fills the existing runner defaults.
function hilConfiguration() {
  const value = id => document.querySelector(`#${id}`).value;
  return {
    ...standaloneConfiguration(),
    hub: {driver: value('hub-model'), serial: value('hub-serial')},
    relay: {driver: value('relay-model'), port: value('relay-port')},
    boards: relaySwitches.flatMap((button, index) => button.hidden ? [] : [{
      upload_profile: value(`dut${index + 1}-profile`),
      sketch: document.querySelector(`#dut${index + 1}-sketch`).dataset.path
        || (demoMode ? document.querySelector(`#dut${index + 1}-sketch`).dataset.demoPath
          || document.querySelector(`#dut${index + 1}-sketch`).files[0]?.name || '' : '') || '',
      com: value(`dut${index + 1}-port`),
      ykush_usb_port: Number(hub2Switches[index].dataset.port),
      relay: Number(button.dataset.channel),
      dut: index + 1,
    }]),
  };
}

function startHilCapture() {
  const config = hilConfiguration();
  if (!hubConfigured(document.querySelector('.upload-hub'))) {
    window.showRunValidationError('Select the DUT hub model and serial number before running.');
    return;
  }
  if (!['numato', 'lcus2'].includes(config.relay.driver) || !config.relay.port) {
    window.showRunValidationError('Select the relay model and controller port before running.');
    return;
  }
  if (document.querySelector('#hil-use-hub').checked
      && !hubConfigured(document.querySelector('.primary-hub'))) {
    window.showRunValidationError('Select the Hub 1 model and serial number, or disable Connect via USB HUB.');
    return;
  }
  if (config.boards.some(board => !board.upload_profile)) {
    window.showRunValidationError('Select a board profile for each active DUT.');
    return;
  }
  if (config.boards.some(board => !board.sketch)) {
    window.showRunValidationError('Select a sketch for each active DUT before running.', 'No sketch selected');
    return;
  }
  startStandaloneCapture(false, config, 'start_hil');
}
