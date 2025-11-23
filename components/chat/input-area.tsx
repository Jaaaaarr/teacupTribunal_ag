"use client";

import { useState, useRef, useEffect } from "react";
import { useChatStore } from "@/store/chat-store";
import { motion } from "framer-motion";
import { Send, Sparkles } from "lucide-react";
import { cn } from "@/lib/utils";
import { useCouncil } from "@/hooks/use-council";

export function InputArea() {
    const [input, setInput] = useState("");
    const textareaRef = useRef<HTMLTextAreaElement>(null);
    const { addMessage, stage, setStage } = useChatStore();

    // Auto-resize textarea
    useEffect(() => {
        if (textareaRef.current) {
            textareaRef.current.style.height = "auto";
            textareaRef.current.style.height = textareaRef.current.scrollHeight + "px";
        }
    }, [input]);

    const { sendMessage, isLoading } = useCouncil();

    const handleSubmit = async () => {
        if (!input.trim() || isLoading) return;

        const content = input;
        setInput("");

        await sendMessage(content);
    };

    const handleKeyDown = (e: React.KeyboardEvent) => {
        if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            handleSubmit();
        }
    };

    return (
        <div className="relative flex items-end gap-3">
            <div className="relative flex-1 bg-muted/30 rounded-xl border border-border focus-within:border-primary/20 focus-within:bg-background focus-within:ring-2 focus-within:ring-primary/5 transition-all duration-200">
                <textarea
                    ref={textareaRef}
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    onKeyDown={handleKeyDown}
                    placeholder={
                        stage === 'rabbit_hole'
                            ? "Tell us what troubles you..."
                            : "Answer the Council..."
                    }
                    className="w-full bg-transparent border-none focus:ring-0 p-3.5 min-h-[52px] max-h-[200px] resize-none text-foreground placeholder:text-muted-foreground/60 text-sm"
                    rows={1}
                />
            </div>

            <motion.button
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                onClick={handleSubmit}
                disabled={!input.trim()}
                className={cn(
                    "p-3.5 rounded-xl bg-primary text-primary-foreground shadow-sm hover:shadow-md transition-all disabled:opacity-50 disabled:cursor-not-allowed disabled:shadow-none",
                )}
            >
                {stage === 'rabbit_hole' ? <Sparkles className="w-5 h-5" /> : <Send className="w-5 h-5" />}
            </motion.button>
        </div>
    );
}
