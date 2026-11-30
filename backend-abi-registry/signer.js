function createSigner(config = {}) {
  const networkPassphrase =
    config.networkPassphrase ||
    process.env.NETWORK_PASSPHRASE ||
    'Test SDF Future Network ; October 2022';
  return {
    networkPassphrase,
    sign: async (payload) => {
      return {
        signature: 'mock_signature',
        payload,
        timestamp: Date.now(),
      };
    },
    publicKey: config.publicKey || null,
  };
}

module.exports = { createSigner };
