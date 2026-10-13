// STT adapter declarations for voice-control/v1.
//
// `transcribe` is a non-binding stub: this module ships the declared engine,
// offline flag, license, and model set, not a live audio binding. A real
// deployment supplies a transcribe() that runs the engine and returns a
// voice-control/v1 stt_result. Until then it returns status:"unknown", which the
// fail-closed gate treats as not forwardable.

const stub = (adapter_id) => async ({ request_id }) => ({
  status: 'unknown',
  error: `no live binding: ${adapter_id} declared but no audio engine wired in this runtime`,
  request_id,
});

// Vosk — offline STT from Alpha Cephei. Apache-2.0; Kaldi-based; runs on-device
// in Termux. The STT engine Dicio uses. Apache-2.0 keeps a commercial build clear
// (unlike openWakeWord's NC-licensed pretrained models).
export const vosk = {
  adapter_id: 'vosk',
  engine: 'alphacep/vosk-api (Kaldi)',
  offline: true,
  license: 'Apache-2.0',
  models: [
    { id: 'vosk-model-small-en-us-0.15', size_mb: 40, note: 'small on-device model' },
    { id: 'vosk-model-en-us-0.22', size_mb: 1800, note: 'large, higher accuracy' },
  ],
  notes: [
    'Offline: transcribe() must not reach the network.',
    'Pair with the fail-closed floor so a low-confidence transcript never reaches an actuate capability.',
  ],
  transcribe: stub('vosk'),
};

export const STT_ADAPTERS = [vosk];
export default { vosk, STT_ADAPTERS };
