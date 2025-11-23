import { useChat } from "ai/react";
import { useChatStore, CouncilMember } from "@/store/chat-store";
import { useState, useEffect, useRef } from "react";

export function useCouncil() {
    const {
        messages,
        setMessages,
        stage,
        setStage,
        activeMembers,
        speakers,
        setSpeaker
    } = useChatStore();

    const [isCouncilThinking, setIsCouncilThinking] = useState(false);
    const [currentSpeaker, setCurrentSpeaker] = useState<string | null>(null);
    const currentSpeakerRef = useRef<string | null>(null);
    const shouldContinueRef = useRef<boolean>(false);

    const { append, isLoading, messages: aiMessages } = useChat({
        api: "http://localhost:8000/chat",
        initialMessages: messages,
        body: { stage }, // Send current stage to backend
        onError: (error) => {
            console.error("❌ [useChat] Error:", error);
        },
        onFinish: (message) => {
            const speakerId = currentSpeakerRef.current;
            console.log("🏁 [useChat] Finished:", message.id, speakerId);
            setIsCouncilThinking(false);
            // Persist the speaker for this message
            if (speakerId) {
                console.log("💾 [useChat] Saving speaker:", message.id, speakerId);
                setSpeaker(message.id, speakerId);
            } else {
                console.warn("⚠️ [useChat] No currentSpeaker to save for:", message.id);
            }

            // Check if we should auto-continue the debate
            if (shouldContinueRef.current) {
                console.log("🔄 [Chaos Loop] Auto-triggering next turn...");
                shouldContinueRef.current = false; // Reset flag
                setTimeout(() => {
                    append({ role: 'user', content: '[CONTINUE_DEBATE]' });
                }, 500); // Small delay for natural pacing
            }
        },
        onResponse: (response) => {
            console.log("✅ [useChat] Response received:", response.status, response.statusText);
            // Read the header to find out who spoke
            const member = response.headers.get('X-Council-Member');
            if (member) {
                console.log("🗣️ [Client] Speaker identified:", member);
                setCurrentSpeaker(member);
                currentSpeakerRef.current = member;
            }

            // Read the header to find out the next stage
            const nextStage = response.headers.get('X-Council-Stage');
            if (nextStage && nextStage !== stage) {
                console.log("🔄 [Client] Stage transition:", nextStage);
                setStage(nextStage as any);
            }

            // Read the header to find out if we should continue
            const shouldContinue = response.headers.get('X-Council-Continue') === 'true';
            console.log("🎲 [Chaos Loop] Should continue?", shouldContinue);
            shouldContinueRef.current = shouldContinue;
        }
    });

    // Sync AI SDK state with Zustand Store
    // AND inject the speaker name if missing
    useEffect(() => {
        if (aiMessages && aiMessages.length > 0) {
            // Inject the speaker name into the messages from our persistent store
            const updatedMessages = aiMessages.map((m, index) => {
                // 1. Try to get from persistent store
                if (speakers[m.id]) {
                    console.log("🔍 [Sync] Found speaker in store:", m.id, speakers[m.id]);
                    return { ...m, name: speakers[m.id] };
                }

                // 2. If it's the active message (streaming), use currentSpeaker state
                if (index === aiMessages.length - 1 && m.role === 'assistant' && currentSpeaker) {
                    return { ...m, name: currentSpeaker };
                }

                // Debug missing speakers
                if (m.role === 'assistant' && !m.name) {
                    // console.log("❓ [Sync] Missing speaker for:", m.id);
                }

                return m;
            });
            setMessages(updatedMessages);
        }
    }, [aiMessages, setMessages, currentSpeaker, speakers]);

    const sendMessage = async (content: string) => {
        setIsCouncilThinking(true);

        // We construct the user message object for the append call
        const userMsg = { role: 'user' as const, content };

        // We don't pick the member anymore, the Orchestrator does!
        await append(userMsg);
    };

    return {
        messages,
        sendMessage,
        isLoading: isLoading || isCouncilThinking
    };
}
