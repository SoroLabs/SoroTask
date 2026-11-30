import type { ZkProofPayload } from "./types";

export interface PoolWorker {
  id: number;
  status: "idle" | "busy";
  taskId: string | null;
}

export interface WorkerPoolConfig {
  workerCount: number;
  baseDelayMs: number;
  maxRetries: number;
  congestionMultiplier: number;
  now?: () => number;
  schedule?: (fn: () => void, ms: number) => void;
}

export interface WorkerTaskPayload {
  taskCondition: string;
  secretData: string;
}

export interface WorkerResult {
  proof: ZkProofPayload;
  verified?: boolean;
}

export type ProofProgressHandler = (stage: string, message: string) => void;

export interface ProverWorkerLike {
  postMessage: (message: unknown) => void;
  terminate: () => void;
  onmessage: ((event: MessageEvent) => void) | null;
  onerror: ((event: ErrorEvent) => void) | null;
  addEventListener?: (type: string, listener: (event: any) => void) => void;
  removeEventListener?: (type: string, listener: (event: any) => void) => void;
}

export type WorkerFactory = () => ProverWorkerLike;

interface WorkerTask {
  resolve: (proof: ZkProofPayload) => void;
  reject: (error: Error) => void;
  payload: WorkerTaskPayload;
  simulateFailure?: boolean;
  simulateCongestion?: boolean;
  retries: number;
  onStage?: ProofProgressHandler;
}

interface WorkerSlot {
  id: number;
  instance: ProverWorkerLike | null;
  current: {
    task: WorkerTask;
    taskId: string;
    settled: boolean;
  } | null;
  cleanup?: () => void;
}

const DEFAULT_TIMEOUT_MS = 30_000;

export class WorkerPool {
  private workers: PoolWorker[] = [];
  private slots: WorkerSlot[] = [];
  private queue: WorkerTask[] = [];
  private config: WorkerPoolConfig;
  private readonly now: () => number;
  private readonly schedule: (fn: () => void, ms: number) => void;
  private readonly workerFactory: WorkerFactory | null;
  private readonly timeoutMs: number;
  private taskCounter = 0;
  private shutdownFlag = false;

  constructor(config: WorkerPoolConfig, factory?: WorkerFactory, timeoutMs: number = DEFAULT_TIMEOUT_MS) {
    this.config = config;
    this.now = config.now ?? (() => Date.now());
    this.schedule =
      config.schedule ??
      ((fn, ms) => {
        if (typeof window !== "undefined") window.setTimeout(fn, ms);
        else setTimeout(fn, ms);
      });
    this.workerFactory = factory ?? null;
    this.timeoutMs = timeoutMs;
    this.initialize();
  }

  initialize(): void {
    this.workers = [];
    this.slots = [];
    for (let i = 0; i < this.config.workerCount; i++) {
      this.workers.push({ id: i, status: "idle", taskId: null });
      this.slots.push({ id: i, instance: null, current: null });
    }
  }

  getAvailableWorker(): PoolWorker | null {
    return this.workers.find((w) => w.status === "idle") ?? null;
  }

  getIdleWorkerCount(): number {
    return this.workers.filter((w) => w.status === "idle").length;
  }

  getBusyWorkerCount(): number {
    return this.workers.filter((w) => w.status === "busy").length;
  }

  getTotalWorkerCount(): number {
    return this.workers.length;
  }

  getQueueLength(): number {
    return this.queue.length;
  }

  async execute(
    taskCondition: string,
    secretData: string,
    simulateFailure: boolean,
    simulateCongestion: boolean,
    onStage?: ProofProgressHandler,
  ): Promise<ZkProofPayload> {
    if (this.shutdownFlag) {
      throw new Error("WorkerPool has been shut down");
    }

    const worker = this.getAvailableWorker();
    if (!worker) {
      return new Promise<ZkProofPayload>((resolve, reject) => {
        this.queue.push({
          resolve,
          reject,
          payload: { taskCondition, secretData },
          simulateFailure,
          simulateCongestion,
          retries: 0,
          onStage,
        });
      });
    }

    return this.dispatch(worker, {
      resolve: () => undefined,
      reject: () => undefined,
      payload: { taskCondition, secretData },
      simulateFailure,
      simulateCongestion,
      retries: 0,
      onStage,
    });
  }

  private dispatch(worker: PoolWorker, task: WorkerTask): Promise<ZkProofPayload> {
    const taskId = `task-${this.taskCounter++}-${this.now()}`;
    worker.status = "busy";
    worker.taskId = taskId;

    const slot = this.slots.find((s) => s.id === worker.id);
    if (!slot) {
      worker.status = "idle";
      worker.taskId = null;
      return Promise.reject(new Error(`Internal error: worker slot ${worker.id} not found`));
    }

    return new Promise<ZkProofPayload>((resolve, reject) => {
      const settledRef = { value: false };
      slot.current = { task, taskId, settled: false };

      const cleanup = () => {
        this.clearTimeoutHandle(timeoutHandle);
        const instance = slot.instance;
        if (instance) {
          instance.onmessage = null;
          instance.onerror = null;
        }
        slot.cleanup = undefined;
      };

      const finalize = () => {
        if (settledRef.value) return;
        settledRef.value = true;
        cleanup();
        slot.current = null;
        worker.status = "idle";
        worker.taskId = null;
        this.processQueue();
      };

      const safeResolve = (proof: ZkProofPayload) => {
        finalize();
        resolve(proof);
      };
      const safeReject = (error: Error) => {
        finalize();
        reject(error);
      };

      const boundMessage = (event: MessageEvent) => {
        const data = event.data as {
          type?: string;
          taskId?: string;
          stage?: string;
          message?: string;
          proof?: ZkProofPayload;
          error?: string;
        };
        if (data.taskId && data.taskId !== taskId) return;
        if (data.type === "progress") {
          task.onStage?.(data.stage ?? "working", data.message ?? "");
          return;
        }
        if (data.type === "result" && data.proof) {
          safeResolve(data.proof);
          return;
        }
        if (data.type === "error") {
          safeReject(new Error(data.error ?? "Unknown prover worker error"));
        }
      };

      const boundError = (event: ErrorEvent) => {
        safeReject(new Error(event.message || "Prover worker crashed"));
      };

      const timeoutHandle = this.scheduleTimeout(() => {
        safeReject(new Error(`Proof generation timed out after ${this.timeoutMs}ms`));
      }, this.timeoutMs);

      slot.cleanup = cleanup;

      try {
        const instance = this.getOrCreateWorker(slot);
        instance.onmessage = boundMessage;
        instance.onerror = boundError;
        instance.postMessage({
          type: "prove",
          taskId,
          taskCondition: task.payload.taskCondition,
          secretData: task.payload.secretData,
          simulateFailure: task.simulateFailure ?? false,
          simulateCongestion: task.simulateCongestion ?? false,
        });
      } catch (err) {
        safeReject(err instanceof Error ? err : new Error(String(err)));
      }
    });
  }

  private createSimulatedWorker(slot: WorkerSlot): ProverWorkerLike {
    let onmessage: ((event: MessageEvent) => void) | null = null;
    let onerror: ((event: ErrorEvent) => void) | null = null;
    let cancelled = false;

    return {
      get onmessage() {
        return onmessage;
      },
      set onmessage(fn) {
        onmessage = fn;
      },
      get onerror() {
        return onerror;
      },
      set onerror(fn) {
        onerror = fn;
      },
      terminate() {
        cancelled = true;
      },
      postMessage: (data: any) => {
        const { taskId, simulateFailure, simulateCongestion } = data;
        const delay = simulateCongestion
          ? this.config.baseDelayMs * this.config.congestionMultiplier
          : this.config.baseDelayMs;

        onmessage?.({
          data: {
            type: "progress",
            taskId,
            stage: "allocating_worker",
            message: `Allocating idle computing worker #${slot.id} from pool [ZKProofService]`,
          },
        } as MessageEvent);

        this.schedule(() => {
          if (cancelled) return;
          onmessage?.({
            data: {
              type: "progress",
              taskId,
              stage: "ingesting_data",
              message: "Ingesting private task conditions and secret client credentials...",
            },
          } as MessageEvent);

          this.schedule(() => {
            if (cancelled) return;
            onmessage?.({
              data: {
                type: "progress",
                taskId,
                stage: "building_constraints",
                message: "Building R1CS arithmetic constraint gates...",
              },
            } as MessageEvent);

            if (simulateFailure) {
              onmessage?.({
                data: {
                  type: "error",
                  taskId,
                  error:
                    "Constraint validation mismatch: Coefficient multiplier check failed at wire #12",
                },
              } as MessageEvent);
              return;
            }

            this.schedule(() => {
              if (cancelled) return;
              onmessage?.({
                data: {
                  type: "progress",
                  taskId,
                  stage: "computing_coefficients",
                  message: "Computing cryptographical coefficients (pi_a, pi_b, pi_c)...",
                },
              } as MessageEvent);
              onmessage?.({
                data: {
                  type: "progress",
                  taskId,
                  stage: "synthesizing_signals",
                  message: "Synthesizing public signal mapping...",
                },
              } as MessageEvent);

              const proof: ZkProofPayload = {
                proofId: this.generateProofId(),
                status: "success",
                pi_a: ["0x1A2B3C4D5E6F", "0x7F8E9D0C1B2A"],
                pi_b: [
                  ["0x3E4D5C6B7A89", "0x9A8B7C6D5E4F"],
                  ["0x2A3B4C5D6E7F", "0x8F7E6D5C4B3A"],
                ],
                pi_c: ["0x7E6D5C4B3A29", "0x1A9B2C8D3E7F"],
                publicSignals: ["0x1"],
              };

              onmessage?.({
                data: {
                  type: "result",
                  taskId,
                  proof,
                },
              } as MessageEvent);
            }, delay / 3);
          }, delay / 3);
        }, delay / 3);
      },
    };
  }

  private getOrCreateWorker(slot: WorkerSlot): ProverWorkerLike {
    if (slot.instance) return slot.instance;
    if (this.workerFactory) {
      const instance = this.workerFactory();
      slot.instance = instance;
      return instance;
    }
    const instance = this.createSimulatedWorker(slot);
    slot.instance = instance;
    return instance;
  }

  private generateProofId(): string {
    if (typeof crypto !== "undefined" && "randomUUID" in crypto) {
      return (crypto as any).randomUUID();
    }
    return `zk-${Math.random().toString(36).substring(2, 10)}-${Date.now().toString(36)}`;
  }

  private scheduleTimeout(fn: () => void, ms: number): unknown {
    if (typeof window !== "undefined") return window.setTimeout(fn, ms);
    return setTimeout(fn, ms);
  }

  private clearTimeoutHandle(handle: unknown): void {
    if (typeof window !== "undefined") window.clearTimeout(handle as number);
    else clearTimeout(handle as any);
  }

  private processQueue(): void {
    if (this.shutdownFlag) return;
    const available = this.getAvailableWorker();
    if (!available || this.queue.length === 0) return;

    const task = this.queue.shift()!;
    this.dispatch(available, task)
      .then((proof) => task.resolve(proof))
      .catch((error) => {
        if (task.retries < this.config.maxRetries) {
          task.retries++;
          this.queue.unshift(task);
          this.schedule(
            () => this.processQueue(),
            this.config.baseDelayMs * Math.pow(2, task.retries),
          );
        } else {
          task.reject(error instanceof Error ? error : new Error(String(error)));
        }
      });
  }

  shutdown(): void {
    this.shutdownFlag = true;
    for (const slot of this.slots) {
      slot.cleanup?.();
      if (slot.instance) {
        try {
          slot.instance.terminate();
        } catch {
          /* ignore termination errors */
        }
        slot.instance = null;
      }
      slot.current = null;
    }
    for (const task of this.queue) {
      task.reject(new Error("WorkerPool shut down before task could run"));
    }
    this.workers = [];
    this.slots = [];
    this.queue = [];
  }
}
