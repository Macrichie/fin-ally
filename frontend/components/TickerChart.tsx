"use client";

import { useEffect, useRef } from "react";
import { createChart, type IChartApi, type ISeriesApi, ColorType, type Time, LineSeries } from "lightweight-charts";
import type { ChartPoint, PriceUpdate } from "@/lib/types";

interface TickerChartProps {
  ticker: string | null;
  data: ChartPoint[];
  quote?: PriceUpdate;
}

export function TickerChart({ ticker, data, quote }: TickerChartProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<IChartApi | null>(null);
  const seriesRef = useRef<ISeriesApi<"Line"> | null>(null);

  useEffect(() => {
    if (!containerRef.current) return;
    const chart = createChart(containerRef.current, {
      layout: { background: { type: ColorType.Solid, color: "#11151f" }, textColor: "#a0a9bd", fontFamily: "Consolas, monospace", fontSize: 11 },
      grid: { vertLines: { visible: false }, horzLines: { color: "#252d3c" } },
      width: containerRef.current.clientWidth, height: containerRef.current.clientHeight,
      crosshair: { horzLine: { color: "#52627c" }, vertLine: { color: "#52627c" } },
      timeScale: { borderColor: "#30394b", timeVisible: true, secondsVisible: true },
      rightPriceScale: { borderColor: "#30394b" },
    });
    const series = chart.addSeries(LineSeries, { color: "#79b4dd", lineWidth: 3, priceLineVisible: true, priceLineColor: "#79b4dd" });
    chartRef.current = chart;
    seriesRef.current = series;
    const observer = new ResizeObserver(() => {
      if (containerRef.current) chart.applyOptions({ width: containerRef.current.clientWidth, height: containerRef.current.clientHeight });
    });
    observer.observe(containerRef.current);
    return () => { observer.disconnect(); chart.remove(); chartRef.current = null; seriesRef.current = null; };
  }, []);

  useEffect(() => {
    seriesRef.current?.setData(data.map((point) => ({ time: point.time as Time, value: point.value })));
    chartRef.current?.timeScale().fitContent();
  }, [ticker, data]);

  return (
    <div className="panel-content">
      <div className="panel-heading">
        <h2>{ticker ? `Main chart · ${ticker}` : "Main chart"}</h2>
        {quote && <span className={quote.change >= 0 ? "text-profit" : "text-loss"} style={{ fontSize: 12 }}>
          {quote.change >= 0 ? "+" : "−"}${Math.abs(quote.change).toFixed(2)}
        </span>}
      </div>
      <div className="chart-surface">
        <div ref={containerRef} className="chart-canvas" />
        {data.length < 2 && <div className="chart-empty">
          {quote && <strong>${quote.price.toFixed(2)}</strong>}
          <span>{!ticker ? "Select a stock from your watchlist" : !quote ? "Waiting for a market quote" : "Collecting price history"}</span>
          <span>Chart records quotes received during this session.</span>
        </div>}
      </div>
      <div className="chart-caption">
        <span>{quote ? `As of ${new Date(quote.timestamp * 1000).toLocaleString()}` : "Session prices"}</span>
        <span>{quote ? `$${quote.price.toFixed(2)}` : "—"}</span>
      </div>
    </div>
  );
}
