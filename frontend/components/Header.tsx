"use client";

import type { ConnectionStatus } from "@/lib/hooks/usePriceStream";

interface HeaderProps {
  totalValue: number;
  cashBalance: number;
  connectionStatus: ConnectionStatus;
}

const statusColors: Record<ConnectionStatus, string> = {
  connected: "bg-profit",
  reconnecting: "bg-accent-yellow",
  disconnected: "bg-loss",
};

const statusLabels: Record<ConnectionStatus, string> = {
  connected: "Live",
  reconnecting: "Reconnecting",
  disconnected: "Disconnected",
};

export function Header({ totalValue, cashBalance, connectionStatus }: HeaderProps) {
  return (
    <header className="flex items-center justify-between px-4 py-2 bg-bg-secondary border-b border-border">
      <div className="flex items-center gap-4">
        <h1 className="text-accent-yellow font-bold text-lg tracking-wide">
          FinAlly
        </h1>
        <div className="flex items-center gap-1.5">
          <div className={`w-2 h-2 rounded-full ${statusColors[connectionStatus]}`} />
          <span className="text-text-secondary text-xs">
            {statusLabels[connectionStatus]}
          </span>
        </div>
      </div>
      <div className="flex items-center gap-6 text-sm">
        <div>
          <span className="text-text-secondary mr-2">Portfolio</span>
          <span className="text-accent-blue font-semibold">
            ${totalValue.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
          </span>
        </div>
        <div>
          <span className="text-text-secondary mr-2">Cash</span>
          <span className="text-text-primary font-semibold">
            ${cashBalance.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
          </span>
        </div>
      </div>
    </header>
  );
}
