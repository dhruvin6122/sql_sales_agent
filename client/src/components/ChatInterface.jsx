import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import { Send, User, Sparkles, Loader2, BarChart2, ArrowRight } from 'lucide-react';
import clsx from 'clsx';
import { motion, AnimatePresence } from 'framer-motion';

const API_URL = 'http://localhost:8000/chat';

// Typewriter Component for the Streaming Effect
// Typewriter Component for the Streaming Effect
const Typewriter = ({ text, onComplete }) => {
    const [displayPars, setDisplayPars] = useState("");
    const indexRef = useRef(0);

    useEffect(() => {
        if (!text) return; // Safety check

        indexRef.current = 0;
        setDisplayPars("");

        const intervalId = setInterval(() => {
            if (indexRef.current < text.length) {
                setDisplayPars((prev) => prev + text.charAt(indexRef.current));
                indexRef.current += 1;
            } else {
                clearInterval(intervalId);
                if (onComplete) onComplete();
            }
        }, 15);

        return () => clearInterval(intervalId);
    }, [text]);

    return <div className="whitespace-pre-wrap">{displayPars}</div>;
};

export default function ChatInterface() {
    const [messages, setMessages] = useState([]);
    const [input, setInput] = useState('');
    const [loading, setLoading] = useState(false);
    const [lastSQL, setLastSQL] = useState("");
    const scrollRef = useRef(null);

    // Auto-scroll effect
    useEffect(() => {
        if (scrollRef.current) {
            scrollRef.current.scrollIntoView({ behavior: 'smooth' });
        }
    }, [messages, loading]); // Scroll when messages change or loading state changes

    const sendMessage = async () => {
        if (!input.trim()) return;

        const userMsg = { role: 'user', content: input };
        setMessages(prev => [...prev, userMsg]);
        setInput('');
        setLoading(true);

        try {
            const historyStrings = messages.map(m =>
                `${m.role === 'user' ? 'User' : 'Agent'}: ${typeof m.content === 'string' ? m.content : 'View Data'}`
            );

            const response = await axios.post(API_URL, {
                message: userMsg.content,
                history: historyStrings,
                previous_sql: lastSQL
            });

            const data = response.data;

            if (data.sql_query) {
                setLastSQL(data.sql_query);
            }

            const agentMsg = {
                role: 'agent',
                content: data.response,
                table: data.data,
                // Add a flag to indicate this message needs to be 'streamed'
                isNew: true
            };

            setMessages(prev => [...prev, agentMsg]);

        } catch (error) {
            console.error(error);
            setMessages(prev => [...prev, { role: 'agent', content: 'Connection failed.' }]);
        } finally {
            setLoading(false);
        }
    };

    const handleKeyDown = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    };

    return (
        <div className="flex-1 flex flex-col h-full relative">

            {/* Messages */}
            <div className="flex-1 overflow-y-auto px-4 md:px-20 py-24 space-y-8 scrollbar-thin relative z-10" style={{ zIndex: 10 }}>
                {messages.length === 0 && (
                    <div className="h-full flex flex-col items-center justify-center relative z-20">
                        <div className="w-24 h-24 rounded-full glass-card flex items-center justify-center mb-8 prism-border shadow-[0_0_80px_rgba(99,102,241,0.15)] bg-black/40">
                            <Sparkles size={40} className="text-indigo-400 relative z-10" color="#818cf8" />
                        </div>
                        <h2 className="text-3xl font-light text-center text-white tracking-tight" style={{ color: '#ffffff', textShadow: '0 2px 10px rgba(0,0,0,0.5)' }}>
                            Nexora Sales <span className="font-semibold" style={{ color: '#818cf8' }}>AI</span>
                        </h2>
                        <p className="mt-4 text-slate-400 font-light tracking-wide" style={{ color: '#94a3b8' }}>Ask about sales, customers, or market trends.</p>
                    </div>
                )}

                {messages.map((msg, idx) => {
                    // Check if this is the LATEST agent message that needs streaming
                    const isLatestAgent = msg.role === 'agent' && idx === messages.length - 1 && msg.isNew;

                    return (
                        <motion.div
                            initial={{ opacity: 0, y: 10, scale: 0.98 }}
                            animate={{ opacity: 1, y: 0, scale: 1 }}
                            key={idx}
                            className={clsx(
                                "flex gap-4 max-w-4xl mx-auto w-full",
                                msg.role === 'user' ? "flex-row-reverse" : ""
                            )}
                        >
                            <div className={clsx(
                                "w-10 h-10 rounded-xl flex items-center justify-center shrink-0 glass-card prism-border shadow-lg",
                                msg.role === 'user' ? "shadow-indigo-500/5" : "shadow-purple-500/5"
                            )}>
                                {msg.role === 'user' ? <User size={18} className="text-indigo-200" /> : <Sparkles size={18} className="text-purple-200" />}
                            </div>

                            {/* Bubble */}
                            <div className={clsx(
                                "flex-1 max-w-2xl",
                                msg.role === 'user' ? "text-right" : ""
                            )}>
                                {msg.content && (
                                    <div className={clsx(
                                        "inline-block text-base leading-relaxed px-6 py-4 rounded-2xl transition-all duration-300 relative overflow-hidden",
                                        "glass-card border border-white/5",
                                        msg.role === 'user'
                                            ? "rounded-tr-sm bg-gradient-to-br from-white/5 to-white/0 hover:bg-white/10 text-white"
                                            : "rounded-tl-sm bg-black/20 hover:bg-black/30 text-slate-200"
                                    )}>
                                        {/* Subtle Top Shine */}
                                        <div className="absolute top-0 left-0 right-0 h-[1px] bg-gradient-to-r from-transparent via-white/10 to-transparent"></div>
                                        {isLatestAgent ? (
                                            <Typewriter
                                                text={msg.content || ""}
                                                onComplete={() => {
                                                    msg.isNew = false;
                                                }}
                                            />
                                        ) : (
                                            <div className="whitespace-pre-wrap">{msg.content || ""}</div>
                                        )}
                                    </div>
                                )}

                                {/* Data Table (Only if exists) */}
                                {msg.table && msg.table.length > 0 && msg.table[0] && (
                                    <motion.div
                                        initial={{ opacity: 0, height: 0 }}
                                        animate={{ opacity: 1, height: 'auto' }}
                                        transition={{ delay: 0.5 }}
                                        className="mt-6 overflow-hidden rounded-xl glass-card prism-border shadow-2xl text-left relative z-10"
                                    >
                                        <div className="bg-white/5 px-4 py-3 border-b border-white/10 flex items-center justify-between">
                                            <div className="flex items-center gap-2">
                                                <BarChart2 size={16} className="text-pink-400" />
                                                <span className="text-xs font-medium text-white/80 tracking-wide">INSIGHTS</span>
                                            </div>
                                            <div className="text-[10px] bg-white/10 px-2 py-0.5 rounded text-white/50">{msg.table.length} rows</div>
                                        </div>
                                        <div className="overflow-x-auto max-h-[400px]">
                                            <table className="w-full text-left text-sm border-collapse">
                                                <thead className="bg-white/5 text-slate-300 sticky top-0 backdrop-blur-md z-10">
                                                    <tr>
                                                        <th className="p-3 font-semibold whitespace-nowrap text-[11px] uppercase tracking-wider text-pink-200/50 border-b border-white/5 w-8">#</th>
                                                        {Object.keys(msg.table[0]).map(key => (
                                                            <th key={key} className="p-3 font-semibold whitespace-nowrap text-[11px] uppercase tracking-wider text-pink-200/50 border-b border-white/5">{key}</th>
                                                        ))}
                                                    </tr>
                                                </thead>
                                                <tbody className="divide-y divide-white/5">
                                                    {msg.table.map((row, i) => (
                                                        <tr key={i} className="hover:bg-white/5 transition-colors duration-150 group">
                                                            <td className="p-3 whitespace-nowrap text-slate-500 font-mono text-xs border-r border-white/5">{i + 1}</td>
                                                            {Object.values(row).map((val, j) => (
                                                                <td key={j} className="p-3 whitespace-nowrap text-slate-400 group-hover:text-white transition-colors text-xs">{val}</td>
                                                            ))}
                                                        </tr>
                                                    ))}
                                                </tbody>
                                            </table>
                                        </div>
                                    </motion.div>
                                )}
                            </div>
                        </motion.div>
                    );
                })}

                {loading && (
                    <div className="flex gap-4 max-w-4xl mx-auto w-full">
                        <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-indigo-500/20 to-purple-600/20 border border-white/10 flex items-center justify-center shrink-0 backdrop-blur-md">
                            <Sparkles size={18} className="text-white/80" />
                        </div>
                        <div className="flex items-center">
                            <Loader2 size={20} className="animate-spin text-white/40" />
                        </div>
                    </div>
                )}
                <div ref={scrollRef} />
            </div>

            {/* Input Area */}
            <div className="p-8 fixed bottom-0 left-0 right-0 z-50 pointer-events-none flex justify-center">
                <div className="max-w-3xl w-full pointer-events-auto">
                    <form
                        className="relative group"
                        onSubmit={(e) => { e.preventDefault(); sendMessage(); }}
                    >
                        <div className="relative flex items-center glass-card rounded-full p-2 pl-6 shadow-xl bg-black/60 backdrop-blur-xl border border-white/20">
                            <input
                                type="text"
                                value={input}
                                onChange={(e) => setInput(e.target.value)}
                                onKeyDown={handleKeyDown}
                                placeholder="What would you like to know?"
                                className="flex-1 bg-transparent border-none outline-none focus:outline-none focus:ring-0 focus:border-none text-lg text-white placeholder-slate-400/50 px-2 py-2 font-light tracking-wide"
                                style={{ color: '#fff' }}
                                autoFocus
                            />
                            <button
                                type="button"
                                onClick={(e) => { e.preventDefault(); sendMessage(); }}
                                disabled={!input.trim() || loading}
                                className="w-12 h-12 rounded-full bg-indigo-600 text-white flex items-center justify-center hover:bg-indigo-500 disabled:opacity-50 transition-colors shadow-lg active:scale-95"
                            >
                                <ArrowRight size={20} strokeWidth={2.5} color="#fff" />
                            </button>
                        </div>
                    </form>
                </div>
            </div>

        </div>
    );
}
