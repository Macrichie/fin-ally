"use client";

import { useEffect, useRef, useCallback, useState } from "react";
import type { PriceUpdate, ChartPoint } from "../types";

export type ConnectionStatus = "connected" | "reconnecting" | "disconnected";

interface PriceState {
  [ticker: string]: PriceUpdate;
}

interface SparklineState {
  [ticker: string]: number[];
}

const MAX_SPARKLINE_POINTS = 60;

export function usePriceStream() {
  const [prices, setPrices] = useState<PriceState>({});
  const [sparklines, setSparklines] = useState<SparklineState>({});
  const [status, setStatus] = useState<ConnectionStatus>("disconnected");
  const [history, setHistory] = useState<Record<string, ChartPoint[]>>({});
  const latestRef = useRef<PriceState>({});
  const eventSourceRef = useRef<EventSource | null>(null);

  const connect = useCallback(() => {
    if (eventSourceRef.current) {
      eventSourceRef.current.close();
    }

    const base =
      typeof window !== "undefined" && window.location.port === "3000"
        ? "http://localhost:8000"
        : "";
    const es = new EventSource(`${base}/api/stream/prices`);
    eventSourceRef.current = es;

    es.onopen = () => setStatus("connected");

    es.onmessage = (event) => {
      try {
        const parsed = JSON.parse(event.data);
        const incoming: PriceUpdate[] = Array.isArray(parsed)
          ? parsed
          : Object.values(parsed);
        const updates = incoming.filter((update) => {
          const previous = latestRef.current[update.ticker];
          return Number.isFinite(update.price) && Number.isFinite(update.timestamp) &&
            (!previous || update.timestamp > previous.timestamp ||
              (update.timestamp === previous.timestamp && (update.price !== previous.price || update.change_percent !== previous.change_percent)));
        });
        for (const update of updates) latestRef.current[update.ticker] = update;
        if (!updates.length) return;
        setPrices((prev) => {
          const next = { ...prev };
          for (const update of updates) {
            next[update.ticker] = update;
          }
          return next;
        });
        setSparklines((prev) => {
          const next = { ...prev };
          for (const update of updates) {
            const arr = next[update.ticker] ? [...next[update.ticker]] : [];
            arr.push(update.price);
            if (arr.length > MAX_SPARKLINE_POINTS) arr.shift();
            next[update.ticker] = arr;
          }
          return next;
        });
        setHistory((previous) => {
          const next = { ...previous };
          for (const update of updates) {
            const points = [...(next[update.ticker] ?? [])];
            const point = { time: Math.floor(update.timestamp), value: update.price };
            if (points.at(-1)?.time === point.time) points[points.length - 1] = point;
            else points.push(point);
            next[update.ticker] = points.slice(-240);
          }
          return next;
        });
      } catch {
        // ignore parse errors
      }
    };

    es.onerror = () => {
      setStatus("reconnecting");
      // EventSource auto-reconnects
    };
  }, []);

  useEffect(() => {
    connect();
    return () => {
      eventSourceRef.current?.close();
      eventSourceRef.current = null;
    };
  }, [connect]);

  return { prices, sparklines, history, status };
}
