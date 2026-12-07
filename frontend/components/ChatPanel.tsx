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
      const hasWatchlistChanges = response.executed_actions?.watchlist_changes?.some((action) => action.status === "success");
      if (hasTrades || hasWatchlistChanges) onTradeExecuted();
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
        className="purple-button chat-expand"
      >
        AI Chat
      </button>
    );
  }

  return (
    <div className="panel-content">
      <div className="panel-heading">
        <h2>
          AI Assistant
        </h2>
        <button
          onClick={() => setCollapsed(true)}
          className="text-text-secondary hover:text-text-primary text-xs"
        >
          Hide
        </button>
      </div>
      <div className="chat-history" role="log" aria-label="Assistant messages">
        {messages.length === 0 && (
          <div className="chat-welcome">
            FinAlly online. Ask for analysis, paper trades, or watchlist updates.
          </div>
        )}
        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`chat-message ${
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
      <div>
        <div className="chat-composer">
          <input
            type="text"
            aria-label="Message FinAlly"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && !e.shiftKey && sendMessage()}
            placeholder="Ask FinAlly…"
          />
          <button
            onClick={sendMessage}
            disabled={loading || !input.trim()}
            className="purple-button"
          >
            Send
          </button>
        </div>
      </div>
    </div>
  );
}
