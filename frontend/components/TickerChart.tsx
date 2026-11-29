"use client";

import { useEffect, useRef } from "react";
import { createChart, type IChartApi, type ISeriesApi, ColorType, type LineData, type Time, LineSeries } from "lightweight-charts";

interface TickerChartProps {
  ticker: string | null;
  sparklineData: number[];
}

export function TickerChart({ ticker, sparklineData }: TickerChartProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<IChartApi | null>(null);
  const seriesRef = useRef<ISeriesApi<"Line"> | null>(null);

  useEffect(() => {
    if (!containerRef.current) return;

    const chart = createChart(containerRef.current, {
      layout: {
        background: { type: ColorType.Solid, color: "#0d1117" },
        textColor: "#8b949e",
        fontFamily: "monospace",
      },
      grid: {
        vertLines: { color: "#1a1a2e" },
        horzLines: { color: "#1a1a2e" },
      },
      width: containerRef.current.clientWidth,
      height: containerRef.current.clientHeight,
      crosshair: {
        horzLine: { color: "#30363d" },
        vertLine: { color: "#30363d" },
      },
      timeScale: {
        borderColor: "#30363d",
        timeVisible: true,
      },
      rightPriceScale: {
        borderColor: "#30363d",
      },
    });

    const series = chart.addSeries(LineSeries, {
      color: "#209dd7",
      lineWidth: 2,
      priceLineVisible: true,
      priceLineColor: "#209dd7",
    });

    chartRef.current = chart;
    seriesRef.current = series;

    const handleResize = () => {
      if (containerRef.current) {
        chart.applyOptions({
          width: containerRef.current.clientWidth,
          height: containerRef.current.clientHeight,
        });
      }
    };

    const observer = new ResizeObserver(handleResize);
    observer.observe(containerRef.current);

    return () => {
      observer.disconnect();
      chart.remove();
      chartRef.current = null;
      seriesRef.current = null;
    };
  }, []);

  useEffect(() => {
    if (!seriesRef.current) return;

    if (!ticker || sparklineData.length === 0) {
      seriesRef.current.setData([]);
      return;
    }

    const now = Math.floor(Date.now() / 1000);
    const data: LineData<Time>[] = sparklineData.map((price, i) => ({
      time: (now - (sparklineData.length - 1 - i)) as Time,
      value: price,
    }));

    seriesRef.current.setData(data);
    chartRef.current?.timeScale().fitContent();
  }, [ticker, sparklineData]);

  return (
    <div className="flex flex-col h-full">
      <div className="px-3 py-2 border-b border-border">
        <h2 className="text-xs font-semibold text-text-secondary uppercase tracking-wider">
          {ticker ? `Chart - ${ticker}` : "Select a ticker"}
        </h2>
      </div>
      <div ref={containerRef} className="flex-1 min-h-0" />
    </div>
  );
}
