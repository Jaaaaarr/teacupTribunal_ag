"use client";

import { useChatStore } from "@/store/chat-store";
import { MessageBubble } from "./message-bubble";
import { InputArea } from "./input-area";
import { AnimatePresence, motion } from "framer-motion";
import { useEffect, useRef } from "react";

export function ChatInterface() {
    const { messages, stage } = useChatStore();
    const scrollRef = useRef<HTMLDivElement>(null);

    useEffect(() => {
        if (scrollRef.current) {
            scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
        }
    }, [messages]);

    return (
        <div className="w-full max-w-3xl h-[85vh] flex flex-col bg-card border border-border rounded-xl shadow-sm overflow-hidden relative">
            {/* Header */}
            <div className="p-4 border-b border-border flex items-center justify-between bg-card">
                <h1 className="text-lg font-semibold text-foreground">
                    The Tea Party
                </h1>
                <div className="text-xs text-muted-foreground uppercase tracking-widest font-medium">
                    {stage.replace('_', ' ')}
                </div>
            </div>

            {/* Messages Area */}
            <div
                ref={scrollRef}
                className="flex-1 overflow-y-auto p-6 space-y-8 scroll-smooth"
            >
                <AnimatePresence initial={false}>
                    {messages.length === 0 && (
                        <motion.div
                            initial={{ opacity: 0, y: 10 }}
                            animate={{ opacity: 1, y: 0 }}
                            className="flex flex-col items-center justify-center h-full text-center text-muted-foreground p-8"
                        >
                            <div className="text-4xl mb-4 grayscale opacity-50">🫖</div>
                            <p className="text-lg font-medium text-foreground">Welcome to the Tribunal.</p>
                            <p className="text-sm max-w-md mt-2 text-muted-foreground">
                                Cast your dilemma into the rabbit hole. The Council is waiting.
                            </p>
                        </motion.div>
                    )}

                    {messages
                        .filter(m => m.content !== '[CONTINUE_DEBATE]')
                        .map((message) => (
                            <MessageBubble key={message.id} message={message} />
                        ))}
                </AnimatePresence>
            </div>

            {/* Input Area */}
            <div className="p-4 bg-card border-t border-border">
                <InputArea />
            </div>
        </div>
    );
}
