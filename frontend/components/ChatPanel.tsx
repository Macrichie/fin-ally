"use client";

import { useState, useRef, useEffect, useCallback } from "react";
import { api } from "@/lib/api";
import type { ChatMessage, ChatResponse, ExecutedActions } from "@/lib/types";

interface ChatPanelProps {
  onTradeExecuted: () => void;
}

function ActionsBadge({ actions }: { actions: ExecutedActions }) {
  const items: string[] = [];
  for (const t of actions.trades || []) {
    const icon = t.status === "success" ? "[ok]" : "[err]";
    items.push(`${icon} ${t.side} ${t.quantity} ${t.ticker}${t.price ? ` @ $${t.price.toFixed(2)}` : ""}`);
  }
  for (const w of actions.watchlist_changes || []) {
    const icon = w.status === "success" ? "[ok]" : "[err]";
    items.push(`${icon} ${w.action} ${w.ticker}`);
  }
  if (items.length === 0) return null;
  return (
    <div className="mt-1.5 text-xs bg-bg-primary rounded p-2 border border-border/50">
      {items.map((item, i) => (
        <div key={i} className="text-accent-yellow">{item}</div>
      ))}
    </div>
  );
}

export function ChatPanel({ onTradeExecuted }: ChatPanelProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [collapsed, setCollapsed] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const sendMessage = useCallback(async () => {
    const content = input.trim();
    if (!content || loading) return;

    const userMsg: ChatMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content,
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setLoading(true);

    try {
      const response: ChatResponse = await api.sendChatMessage(content);
      const assistantMsg: ChatMessage = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: response.message,
        actions: response.executed_actions,
        created_at: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, assistantMsg]);

      const hasTrades = response.executed_actions?.trades?.some(
        (t) => t.status === "success"
      );
      if (hasTrades) onTradeExecuted();
    } catch (err) {
      const errorMsg: ChatMessage = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: err instanceof Error ? err.message : "Failed to get response",
        created_at: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, errorMsg]);
    } finally {
      setLoading(false);
    }
  }, [input, loading, onTradeExecuted]);

  if (collapsed) {
    return (
      <button
        onClick={() => setCollapsed(false)}
        className="fixed right-0 top-1/2 -translate-y-1/2 bg-accent-purple text-white px-2 py-4 rounded-l text-xs font-semibold writing-mode-vertical z-10"
        style={{ writingMode: "vertical-rl" }}
      >
        AI Chat
      </button>
    );
  }

  return (
    <div className="flex flex-col h-full border-l border-border bg-bg-secondary">
      <div className="flex items-center justify-between px-3 py-2 border-b border-border">
        <h2 className="text-xs font-semibold text-text-secondary uppercase tracking-wider">
          AI Assistant
        </h2>
        <button
          onClick={() => setCollapsed(true)}
          className="text-text-secondary hover:text-text-primary text-xs"
        >
          Hide
        </button>
      </div>
      <div className="flex-1 overflow-y-auto p-3 space-y-3">
        {messages.length === 0 && (
          <div className="text-text-secondary text-xs text-center mt-8">
            Ask me about your portfolio, request trades, or get market analysis.
          </div>
        )}
        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`text-xs ${
              msg.role === "user" ? "text-right" : "text-left"
            }`}
          >
            <div
              className={`inline-block max-w-[90%] rounded px-3 py-2 ${
                msg.role === "user"
                  ? "bg-accent-purple/20 text-text-primary"
                  : "bg-bg-primary text-text-primary"
              }`}
            >
              <div className="whitespace-pre-wrap">{msg.content}</div>
              {msg.actions && <ActionsBadge actions={msg.actions} />}
            </div>
          </div>
        ))}
        {loading && (
          <div className="text-xs text-text-secondary">
            <span className="animate-pulse">Thinking...</span>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>
      <div className="p-3 border-t border-border">
        <div className="flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && !e.shiftKey && sendMessage()}
            placeholder="Ask the AI..."
            className="flex-1 bg-bg-primary border border-border rounded px-3 py-1.5 text-xs text-text-primary placeholder:text-text-secondary focus:outline-none focus:border-accent-blue"
          />
          <button
            onClick={sendMessage}
            disabled={loading || !input.trim()}
            className="px-3 py-1.5 bg-accent-purple text-white rounded text-xs font-semibold hover:bg-accent-purple/80 disabled:opacity-50 transition-colors"
          >
            Send
          </button>
        </div>
      </div>
    </div>
  );
}
