'use client';

/**
 * Keeper Health Indicator Component
 *
 * Supports both:
 * 1. Single keeper status indicator (keeper, size, showLabel)
 * 2. System telemetry health summary (connected, health)
 */

import React from 'react';
import type { HealthStatus } from '@/app/hooks/useSocket';
import type { Keeper, KeeperStatus } from '@/types/keeper';

interface TelemetryHealthProps {
  connected: boolean;
  health: HealthStatus | null;
}

interface SingleKeeperHealthProps {
  keeper: Keeper;
  size?: 'sm' | 'md' | 'lg';
  showLabel?: boolean;
}

export type KeeperHealthIndicatorProps =
  | SingleKeeperHealthProps
  | TelemetryHealthProps;

function getHealthScore(health: HealthStatus): number {
  const signals = [
    health.status === 'ok',
    health.rpcConnected,
    health.rpcCircuitState !== 'OPEN',
    health.paused !== true,
  ];

  return Math.round((signals.filter(Boolean).length / signals.length) * 100);
}

function getStatusColor(status: KeeperStatus): string {
  switch (status) {
    case 'active':
      return 'bg-emerald-500';
    case 'inactive':
      return 'bg-gray-400';
    case 'paused':
      return 'bg-yellow-500';
    case 'error':
      return 'bg-red-500';
    case 'unhealthy':
      return 'bg-orange-500';
    default:
      return 'bg-gray-300';
  }
}

function getStatusLabel(status: KeeperStatus): string {
  return status.charAt(0).toUpperCase() + status.slice(1);
}

function getSizeClasses(size: string): { indicator: string; label: string } {
  switch (size) {
    case 'sm':
      return { indicator: 'w-2 h-2', label: 'text-xs' };
    case 'lg':
      return { indicator: 'w-4 h-4', label: 'text-base' };
    case 'md':
    default:
      return { indicator: 'w-3 h-3', label: 'text-sm' };
  }
}

function SingleKeeperHealth({
  keeper,
  size = 'md',
  showLabel = true,
}: SingleKeeperHealthProps) {
  const statusColor = getStatusColor(keeper.status);
  const sizeClasses = getSizeClasses(size);
  const label = getStatusLabel(keeper.status);
  const isActive = keeper.status === 'active';

  return (
    <div className="flex items-center gap-2">
      <div className="relative">
        <div className={`${sizeClasses.indicator} ${statusColor} rounded-full`} />
        {isActive && (
          <div
            className={`absolute inset-0 ${statusColor} rounded-full animate-pulse opacity-75`}
          />
        )}
      </div>
      {showLabel && (
        <span className={`${sizeClasses.label} font-medium text-slate-700 dark:text-slate-300`}>
          {label}
        </span>
      )}
    </div>
  );
}

function TelemetryHealth({ connected, health }: TelemetryHealthProps) {
  if (!connected || !health) {
    return (
      <div
        className="rounded-2xl border border-slate-300 bg-white p-6 shadow-sm dark:border-slate-700 dark:bg-slate-900"
        role="status"
        aria-live="polite"
      >
        <p className="text-sm font-medium text-slate-500 dark:text-slate-400">System health</p>
        <p className="mt-2 text-2xl font-semibold text-slate-800 dark:text-slate-100">
          {!connected ? 'Telemetry disconnected' : 'Waiting for telemetry'}
        </p>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
          A health score will appear when live keeper data is available.
        </p>
      </div>
    );
  }

  const score = getHealthScore(health);
  const isHealthy = score === 100;
  const statusLabel = isHealthy ? 'Healthy' : 'Degraded';
  const tone = isHealthy
    ? 'border-emerald-300 bg-emerald-50 text-emerald-800 dark:border-emerald-900 dark:bg-emerald-950/40 dark:text-emerald-200'
    : 'border-amber-300 bg-amber-50 text-amber-900 dark:border-amber-900 dark:bg-amber-950/40 dark:text-amber-200';

  return (
    <div
      className={`rounded-2xl border p-6 shadow-sm ${tone}`}
      role="status"
      aria-live="polite"
      aria-label={`System health ${statusLabel}, score ${score} out of 100`}
    >
      <p className="text-sm font-medium opacity-80">System health</p>
      <div className="mt-2 flex items-baseline gap-3">
        <p className="text-4xl font-semibold tabular-nums">{score}</p>
        <span className="text-sm">/ 100</span>
        <span className="ml-auto rounded-full border border-current px-3 py-1 text-sm font-medium">
          {statusLabel}
        </span>
      </div>
      <p className="mt-2 text-sm opacity-80">
        Based on keeper heartbeat, RPC connectivity, circuit state, and pause status.
      </p>
    </div>
  );
}

export function KeeperHealthIndicator(props: KeeperHealthIndicatorProps) {
  if ('keeper' in props) {
    return <SingleKeeperHealth {...props} />;
  }
  return <TelemetryHealth {...props} />;
}

/**
 * Keeper Health Score Badge
 */
export const KeeperHealthScore: React.FC<{
  score: number;
  size?: 'sm' | 'md' | 'lg';
}> = ({ score, size = 'md' }) => {
  const getScoreColor = (score: number): string => {
    if (score >= 80) return 'bg-emerald-100 text-emerald-800 dark:bg-emerald-900 dark:text-emerald-100';
    if (score >= 60) return 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-100';
    if (score >= 40) return 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-100';
    return 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-100';
  };

  const sizeClass = size === 'sm' ? 'text-xs px-2 py-1' : size === 'lg' ? 'text-base px-3 py-2' : 'text-sm px-2.5 py-1.5';

  return (
    <span className={`rounded-full font-semibold ${getScoreColor(score)} ${sizeClass}`}>
      {score}%
    </span>
  );
};

/**
 * Keeper Status Badge
 */
export const KeeperStatusBadge: React.FC<{
  status: KeeperStatus;
}> = ({ status }) => {
  const getStatusBgColor = (status: KeeperStatus): string => {
    switch (status) {
      case 'active':
        return 'bg-emerald-100 text-emerald-800 dark:bg-emerald-900 dark:text-emerald-100';
      case 'inactive':
        return 'bg-gray-100 text-gray-800 dark:bg-gray-700 dark:text-gray-100';
      case 'paused':
        return 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-100';
      case 'error':
        return 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-100';
      case 'unhealthy':
        return 'bg-orange-100 text-orange-800 dark:bg-orange-900 dark:text-orange-100';
      default:
        return 'bg-gray-100 text-gray-800 dark:bg-gray-700 dark:text-gray-100';
    }
  };

  return (
    <span className={`inline-flex items-center rounded-md px-2.5 py-1.5 text-sm font-medium ${getStatusBgColor(status)}`}>
      {getStatusLabel(status)}
    </span>
  );
};

/**
 * Keeper Uptime Percentage Display
 */
export const KeeperUptimeDisplay: React.FC<{
  uptime: number;
  size?: 'sm' | 'md';
}> = ({ uptime, size = 'md' }) => {
  const getUptimeColor = (uptime: number): string => {
    if (uptime >= 99) return 'text-emerald-600 dark:text-emerald-400';
    if (uptime >= 95) return 'text-blue-600 dark:text-blue-400';
    if (uptime >= 90) return 'text-yellow-600 dark:text-yellow-400';
    return 'text-red-600 dark:text-red-400';
  };

  const textSize = size === 'sm' ? 'text-sm' : 'text-base';

  return (
    <div className={`${textSize} font-semibold ${getUptimeColor(uptime)}`}>
      {uptime.toFixed(2)}%
    </div>
  );
};
