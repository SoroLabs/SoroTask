export interface SankeyNode {
  id: string;
  name: string;
  color?: string;
  // Calculated properties
  value?: number;
  depth?: number;
  x?: number;
  y?: number;
}

export interface SankeyLink {
  source: string;
  target: string;
  value: number;
  color?: string;
  isFeedback?: boolean;
}

export interface SankeyData {
  nodes: SankeyNode[];
  links: SankeyLink[];
}

export interface ParsedSankeyData {
  nodes: SankeyNode[];
  links: SankeyLink[];
  feedbackLinks: SankeyLink[];
  warnings: string[];
}

export interface TokenAllocation {
  id: string;
  category: string;
  percentage: number;
  amountMillion: number;
  color: string;
  cliffMonths: number;
  vestingMonths: number;
}

export interface VestingMilestone {
  month: number;
  label: string;
  communityUnlockedPct: number;
  teamUnlockedPct: number;
  stakersPoolPct: number;
  keepersPoolPct: number;
  circulatingSupplyMillion: number;
}

export interface VestingResult {
  unlockedTokens: number;
  lockedTokens: number;
  circulatingPercentage: number;
}

export const INITIAL_ALLOCATIONS: TokenAllocation[] = [
  { id: "public", category: "Public Sale", percentage: 10, amountMillion: 100, color: "#3B82F6", cliffMonths: 0, vestingMonths: 0 },
  { id: "treasury", category: "Community Treasury", percentage: 35, amountMillion: 350, color: "#10B981", cliffMonths: 0, vestingMonths: 36 },
  { id: "staking", category: "Staking Emissions", percentage: 25, amountMillion: 250, color: "#8B5CF6", cliffMonths: 0, vestingMonths: 48 },
  { id: "team", category: "Team & Founders", percentage: 20, amountMillion: 200, color: "#F59E0B", cliffMonths: 12, vestingMonths: 36 },
  { id: "keepers", category: "Keeper Rewards Pool", percentage: 10, amountMillion: 100, color: "#EC4899", cliffMonths: 0, vestingMonths: 48 },
];

export function calculateVestingAtMonth(
  allocations: TokenAllocation[],
  month: number
): VestingResult {
  const TOTAL_SUPPLY = 1_000_000_000;
  if (month >= 48) {
    return {
      unlockedTokens: TOTAL_SUPPLY,
      lockedTokens: 0,
      circulatingPercentage: 100,
    };
  }

  let unlocked = 0;
  for (const alloc of allocations) {
    const totalAllocTokens = alloc.amountMillion * 1_000_000;
    if (alloc.vestingMonths === 0) {
      unlocked += totalAllocTokens;
    } else if (month < alloc.cliffMonths) {
      // 0 unlocked during cliff
    } else {
      const elapsedAfterCliff = month - alloc.cliffMonths;
      const ratio = Math.min(1, elapsedAfterCliff / alloc.vestingMonths);
      unlocked += Math.floor(totalAllocTokens * ratio);
    }
  }

  const circulatingPercentage = Math.round((unlocked / TOTAL_SUPPLY) * 100);
  return {
    unlockedTokens: unlocked,
    lockedTokens: TOTAL_SUPPLY - unlocked,
    circulatingPercentage,
  };
}
