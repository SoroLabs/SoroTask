import { create } from "zustand";
import type { VaultSample } from "@/src/lib/gas/vault";

export interface GasFeeTier {
  tier: "fast" | "standard" | "safe-low";
  baseFeeXlm: number;
  multiplier: number;
  etaSeconds: number;
}

export interface SimulationResult {
  txHash?: string;
  status: "success" | "failure";
  gasConsumed: number;
  feePaidXlm: number;
  eventsCount: number;
  errorMessage?: string;
}

export interface BatchOpportunity {
  id: string;
  contractId: string;
  methodsCount: number;
  potentialSavingXlm: number;
}

export type GasVaultNotificationPermission = NotificationPermission | "unsupported";

export interface GasOptimizationStoreState {
  // Gas Metrics
  congestionLevel: "low" | "medium" | "high";
  baseFee: number; // in XLM
  activeTxCount: number;
  feeTiers: GasFeeTier[];

  // Optimization suggestions
  bestHourUtc: number;
  potentialOffpeakSavingsPercent: number;
  batchOpportunities: BatchOpportunity[];

  // Simulation Status
  isSimulating: boolean;
  simulationResult: SimulationResult | null;

  // Vault state
  vaultBalanceXlm: number;
  vaultSamples: VaultSample[];
  alertThresholdHours: number;
  lastAlertedHours: number | null;
  notificationsEnabled: boolean;
  notificationPermission: GasVaultNotificationPermission;

  // Actions
  refreshMetrics: () => void;
  runSimulation: (contractId: string, method: string) => Promise<void>;
  applyBatching: (opportunityId: string) => void;

  // Vault Actions
  recordVaultBalance: (balance: number, timestamp?: number) => void;
  topUpVault: (amount: number, timestamp?: number) => void;
  pruneVaultSamples: (windowMs: number, now?: number) => void;
  setAlertThresholdHours: (hours: number) => void;
  markAlerted: (hours: number) => void;
  resetAlert: () => void;
  setNotificationsEnabled: (enabled: boolean) => void;
  setNotificationPermission: (permission: GasVaultNotificationPermission) => void;
}

const mockTiers: GasFeeTier[] = [
  { tier: "fast", baseFeeXlm: 0.12, multiplier: 1.5, etaSeconds: 5 },
  { tier: "standard", baseFeeXlm: 0.08, multiplier: 1.0, etaSeconds: 15 },
  { tier: "safe-low", baseFeeXlm: 0.05, multiplier: 0.8, etaSeconds: 45 },
];

const mockBatchOpportunities: BatchOpportunity[] = [
  { id: "batch-1", contractId: "C1...X90", methodsCount: 3, potentialSavingXlm: 0.15 },
  { id: "batch-2", contractId: "C4...K12", methodsCount: 2, potentialSavingXlm: 0.07 },
];

const MAX_VAULT_SAMPLES = 500;

export const useGasOptimizationStore = create<GasOptimizationStoreState>((set, get) => ({
  congestionLevel: "medium",
  baseFee: 0.08,
  activeTxCount: 242,
  feeTiers: mockTiers,
  bestHourUtc: 3, // 3 AM UTC is off-peak
  potentialOffpeakSavingsPercent: 42,
  batchOpportunities: mockBatchOpportunities,
  isSimulating: false,
  simulationResult: null,

  vaultBalanceXlm: 0,
  vaultSamples: [],
  alertThresholdHours: 48,
  lastAlertedHours: null,
  notificationsEnabled: false,
  notificationPermission: "default",

  refreshMetrics: () => {
    const levels: ("low" | "medium" | "high")[] = ["low", "medium", "high"];
    const level = levels[Math.floor(Math.random() * levels.length)] || "medium";

    let baseMultiplier = 1.0;
    if (level === "low") baseMultiplier = 0.6;
    if (level === "high") baseMultiplier = 1.8;

    const updatedTiers = mockTiers.map((t) => ({
      ...t,
      baseFeeXlm: parseFloat((t.baseFeeXlm * baseMultiplier).toFixed(3)),
    }));

    set({
      congestionLevel: level,
      baseFee: parseFloat((0.08 * baseMultiplier).toFixed(3)),
      activeTxCount: Math.floor(Math.random() * 400) + 50,
      feeTiers: updatedTiers,
    });
  },

  runSimulation: async (contractId, method) => {
    set({ isSimulating: true, simulationResult: null });

    await new Promise((resolve) => setTimeout(resolve, 800));

    if (contractId.toLowerCase().includes("fail")) {
      set({
        isSimulating: false,
        simulationResult: {
          status: "failure",
          gasConsumed: 1200,
          feePaidXlm: 0.01,
          eventsCount: 0,
          errorMessage: "ContractExecutionError: assertion failed in lib.rs:142",
        },
      });
      return;
    }

    set({
      isSimulating: false,
      simulationResult: {
        txHash: "tx_" + Math.random().toString(36).substring(2, 10),
        status: "success",
        gasConsumed: Math.floor(Math.random() * 45000) + 5000,
        feePaidXlm: parseFloat((get().baseFee * 1.2).toFixed(3)),
        eventsCount: 2,
      },
    });
  },

  applyBatching: (id) => {
    set((state) => ({
      batchOpportunities: state.batchOpportunities.filter((o) => o.id !== id),
    }));
  },

  recordVaultBalance: (balance: number, timestamp?: number) => {
    if (!Number.isFinite(balance) || balance <= 0) return;
    const ts = timestamp ?? Date.now();
    set((state) => {
      const nextSamples = [...state.vaultSamples, { timestamp: ts, balanceXlm: balance }];
      return {
        vaultBalanceXlm: balance,
        vaultSamples: nextSamples.length > MAX_VAULT_SAMPLES ? nextSamples.slice(-MAX_VAULT_SAMPLES) : nextSamples,
      };
    });
  },

  topUpVault: (amount: number, timestamp?: number) => {
    if (!Number.isFinite(amount) || amount <= 0) return;
    const ts = timestamp ?? Date.now();
    set((state) => {
      const newBalance = state.vaultBalanceXlm + amount;
      const nextSamples = [...state.vaultSamples, { timestamp: ts, balanceXlm: newBalance }];
      return {
        vaultBalanceXlm: newBalance,
        lastAlertedHours: null,
        vaultSamples: nextSamples.length > MAX_VAULT_SAMPLES ? nextSamples.slice(-MAX_VAULT_SAMPLES) : nextSamples,
      };
    });
  },

  pruneVaultSamples: (windowMs: number, now?: number) => {
    const currentNow = now ?? Date.now();
    const threshold = currentNow - windowMs;
    set((state) => {
      const filtered = state.vaultSamples.filter((s) => s.timestamp >= threshold);
      if (filtered.length === 0 && state.vaultSamples.length > 0) {
        return { vaultSamples: [state.vaultSamples[state.vaultSamples.length - 1]] };
      }
      return { vaultSamples: filtered };
    });
  },

  setAlertThresholdHours: (hours: number) => {
    if (!Number.isFinite(hours) || hours <= 0) return;
    set({ alertThresholdHours: hours, lastAlertedHours: null });
  },

  markAlerted: (hours: number) => {
    if (!Number.isFinite(hours) || hours < 0) return;
    set({ lastAlertedHours: hours });
  },

  resetAlert: () => {
    set({ lastAlertedHours: null });
  },

  setNotificationsEnabled: (enabled: boolean) => {
    set({ notificationsEnabled: enabled });
  },

  setNotificationPermission: (permission: GasVaultNotificationPermission) => {
    set({ notificationPermission: permission });
  },
}));
