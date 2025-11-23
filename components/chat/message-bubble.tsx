"use client";
import { Message } from "ai/react";
import { motion } from "framer-motion";
import { cn } from "@/lib/utils";
import { MEMBER_EMOJIS, CouncilMember, useChatStore } from "@/store/chat-store";

interface MessageBubbleProps {
    message: Message;
}

const characterStyles: Record<string, string> = {
    mad_hatter: "bg-orange-50 text-orange-900 border-orange-100",
    caterpillar: "bg-blue-50 text-blue-900 border-blue-100 font-mono text-sm",
    queen_of_hearts: "bg-red-50 text-red-900 border-red-100 font-bold",
    white_rabbit: "bg-gray-50 text-gray-900 border-gray-100 italic",
    cheshire_cat: "bg-purple-50 text-purple-900 border-purple-100",
    user: "bg-primary text-primary-foreground",
};

const characterNames: Record<string, string> = {
    mad_hatter: "Mad Hatter",
    caterpillar: "Caterpillar",
    queen_of_hearts: "Queen of Hearts",
    white_rabbit: "White Rabbit",
    cheshire_cat: "Cheshire Cat",
    user: "You",
};

export function MessageBubble({ message }: MessageBubbleProps) {
    const isUser = message.role === "user";

    // Extract character ID from message annotations or content if available
    // For now, we'll rely on a custom header or metadata if we can, 
    // but since the AI SDK is tricky with metadata, we might need to parse it from the content prefix
    // OR we can pass it via the 'name' field if we set it in the backend.

    const { speakers } = useChatStore();
    let characterId = isUser ? "user" : "cheshire_cat";

    // 1. Try to get from persistent store (Source of Truth)
    if (!isUser && speakers[message.id]) {
        characterId = speakers[message.id];
    }
    // 2. Fallback to message.name (Transient)
    else if (!isUser && message.name) {
        characterId = message.name;
    }

    const style = characterStyles[characterId] || characterStyles.cheshire_cat;
    const name = characterNames[characterId] || "Council Member";
    const emoji = MEMBER_EMOJIS[characterId as CouncilMember] || "";

    return (
        <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className={cn(
                "flex flex-col max-w-[85%] gap-1.5",
                isUser ? "items-end ml-auto" : "items-start mr-auto"
            )}
        >
            <span className="text-xs text-muted-foreground/70 px-1 font-medium flex items-center gap-1">
                {emoji} {name}
            </span>
            <div
                className={cn(
                    "p-4 rounded-2xl border shadow-sm relative overflow-hidden text-sm leading-relaxed",
                    style,
                    isUser ? "rounded-tr-sm border-transparent" : "rounded-tl-sm"
                )}
            >
                <div className="relative z-10 whitespace-pre-wrap">
                    {message.content}
                </div>
            </div>
        </motion.div>
    );
}
