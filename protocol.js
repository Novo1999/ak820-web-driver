export const VENDOR_ID = 0x1a2c;
export const PRODUCT_ID = 0x9605;
export const USAGE_PAGE = 0xff01;
export const REPORT_ID = 7;
export const MAX_BRIGHTNESS = 4;
export const MAX_SPEED = 5;
export const FACTORY = { power: true, mode: 5, brightness: 4, speed: 4 };

// Mode 2 is absent from the reference mode table, so it is never sent.
export const MODES = [
  [1, 'Static'], [3, 'Breathing'], [4, 'Rotation'], [5, 'Wave'], [6, 'Flow'],
  [7, 'Shimmer'], [8, 'Raindrops'], [9, 'Echo on press'], [10, 'Flash on press'],
  [11, 'Trails'], [12, 'Ripple on press'], [13, 'Bloom'], [14, 'Running fire'],
  [15, 'Vortex'], [16, 'Snake'], [17, 'Stars'], [18, 'River'], [19, 'Diagonal'],
  [20, 'Sine wave'],
].map(([id, name]) => ({ id, name }));

const isStep = (value, max) => Number.isInteger(value) && value >= 1 && value <= max;

export const isValidState = (s) =>
  !!s && typeof s.power === 'boolean' && MODES.some((m) => m.id === s.mode) &&
  isStep(s.brightness, MAX_BRIGHTNESS) && isStep(s.speed, MAX_SPEED);

export const getLightingPayload = (s) => {
  if (!isValidState(s)) {
    throw new RangeError('Refusing to send an invalid lighting state');
  }
  return new Uint8Array([0xff, 0xff, s.mode - 1, s.power ? s.brightness : 0, s.speed - 1, 0, 0]);
};

// Browsers differ on whether the report ID is the first byte of the reply.
export const getFirmwareVersion = (view) => {
  const at = view.byteLength === 8 && view.getUint8(0) === REPORT_ID ? 1 : 0;
  return `${view.getUint8(at)}.${view.getUint8(at + 1).toString(16).padStart(2, '0')}`;
};

export const isLightingInterface = (d) =>
  d.vendorId === VENDOR_ID && d.productId === PRODUCT_ID &&
  d.collections.some((c) => c.usagePage === USAGE_PAGE && c.usage === 1 &&
    (c.featureReports ?? []).some((r) => r.reportId === REPORT_ID));
