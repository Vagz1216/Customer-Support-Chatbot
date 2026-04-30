"use client";

import { useState } from 'react';
import { SignInButton, SignedIn, SignedOut, UserButton, useUser } from '@clerk/nextjs';

type Message = { role: "user" | "assistant" | "system", content: string };

export default function Home() {
  console.log("Clerk components:", { SignInButton, SignedIn, SignedOut, UserButton, useUser });
  const { user } = useUser();
  const [conversation, setConversation] = useState<Message[]>([
    { role: "assistant", content: "Hi! I'm Maya, your Meridian Electronics support assistant. How can I help you today?" }
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function sendMessage(e: React.FormEvent) {
    e.preventDefault();
    if (!input.trim() || loading) return;

    const userMsg: Message = { role: "user", content: input };
    const currentConv = [...conversation, userMsg];
    setConversation(currentConv);
    setInput("");
    setLoading(true);
    setError(null);

    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ 
          conversation: conversation, 
          message: userMsg.content,
          user: user ? {
            id: user.id,
            email: user.primaryEmailAddress?.emailAddress,
            name: user.fullName
          } : null
        }),
      });
      const data = await res.json();
      
      if (!res.ok) {
        throw new Error(data.detail || data.error || "Failed to fetch response");
      }
      
      setConversation([...currentConv, { role: "assistant", content: data.reply }]);
    } catch (err: unknown) {
      const errorMessage = err instanceof Error ? err.message : "An unknown error occurred";
      setError(errorMessage);
      // Remove the optimistic message on error or keep it and show error banner?
      // Just show error banner.
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="flex flex-col h-screen bg-gray-50 text-gray-900">
      <header className="bg-blue-700 text-white p-4 shadow-md flex justify-between items-center">
        <div className="flex items-center gap-4">
          <h1 className="text-xl font-bold">Meridian Support</h1>
          <span className="text-sm opacity-80">Agent: Maya</span>
        </div>
        <div className="flex items-center gap-4">
          <SignedOut>
            <SignInButton mode="modal">
              <button className="bg-white text-blue-700 px-4 py-2 rounded-full font-medium text-sm hover:bg-blue-50 transition-colors">
                Sign In
              </button>
            </SignInButton>
          </SignedOut>
          <SignedIn>
            <UserButton />
          </SignedIn>
        </div>
      </header>

      {error && (
        <div className="bg-red-100 text-red-700 p-3 text-center text-sm font-semibold">
          Error: {error}
        </div>
      )}

      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {conversation.map((msg, i) => (
          <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div className={`max-w-[80%] rounded-2xl px-5 py-3 shadow-sm ${msg.role === 'user' ? 'bg-blue-600 text-white rounded-br-none' : 'bg-white border border-gray-200 text-gray-800 rounded-bl-none'}`}>
              <div className="whitespace-pre-wrap leading-relaxed">{msg.content}</div>
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex justify-start">
            <div className="bg-gray-200 text-gray-600 px-5 py-3 rounded-2xl rounded-bl-none animate-pulse">
              Maya is typing...
            </div>
          </div>
        )}
      </div>

      <div className="p-4 bg-white border-t border-gray-200">
        <form onSubmit={sendMessage} className="max-w-4xl mx-auto flex gap-2">
          <input
            type="text"
            className="flex-1 border border-gray-300 rounded-full px-4 py-2 focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500 text-gray-900 bg-white"
            placeholder="Type your message..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={loading}
          />
          <button
            type="submit"
            disabled={!input.trim() || loading}
            className="bg-blue-600 hover:bg-blue-700 disabled:bg-blue-300 text-white rounded-full px-6 py-2 font-medium transition-colors"
          >
            Send
          </button>
        </form>
      </div>
    </main>
  );
}
