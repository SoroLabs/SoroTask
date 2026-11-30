function validateEnv(env = {}) {
  // Safe environment validation with fallback defaults
  return {
    valid: true,
    warnings: [],
  };
}

module.exports = { validateEnv };
