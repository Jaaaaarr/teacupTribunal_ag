import { create } from 'zustand';
import { Message } from 'ai/react';

export type CouncilMember =
    | 'mad_hatter'
    | 'caterpillar'
    | 'queen_of_hearts'
    | 'white_rabbit'
    | 'cheshire_cat'
    | 'march_hare'
    | 'king_of_hearts'
    | 'dodo'
    | 'doorknob';

export type WorkflowStage = 'rabbit_hole' | 'tea_party' | 'verdict' | 'grin';

export const MEMBER_EMOJIS: Record<CouncilMember, string> = {
    mad_hatter: "🎩",
    caterpillar: "🐛",
    queen_of_hearts: "👑",
    white_rabbit: "🐇",
    cheshire_cat: "😼",
    march_hare: "☕",
    king_of_hearts: "♥️",
    dodo: "🦤",
    doorknob: "🚪",
};

interface ChatState {
    messages: Message[];
    stage: WorkflowStage;
    activeMembers: CouncilMember[];
    isTyping: boolean;
    typingMember: CouncilMember | null;
    turnCount: number;
    speakers: Record<string, string>; // Map message ID to speaker name

    // Actions
    setMessages: (messages: Message[]) => void;
    addMessage: (message: Message) => void;
    setStage: (stage: WorkflowStage) => void;
    setActiveMembers: (members: CouncilMember[]) => void;
    setIsTyping: (isTyping: boolean, member?: CouncilMember) => void;
    setSpeaker: (messageId: string, speaker: string) => void;
    incrementTurn: () => void;
    reset: () => void;
}

export const useChatStore = create<ChatState>((set) => ({
    messages: [],
    stage: 'rabbit_hole',
    activeMembers: ['mad_hatter', 'caterpillar', 'queen_of_hearts', 'white_rabbit', 'cheshire_cat'],
    isTyping: false,
    typingMember: null,
    turnCount: 0,
    speakers: {},

    setMessages: (messages) => set({ messages }),
    addMessage: (message) => set((state) => ({ messages: [...state.messages, message] })),
    setStage: (stage) => set({ stage }),
    setActiveMembers: (activeMembers) => set({ activeMembers }),
    setIsTyping: (isTyping, member) => set({ isTyping, typingMember: member || null }),
    setSpeaker: (messageId, speaker) => set((state) => ({ speakers: { ...state.speakers, [messageId]: speaker } })),
    incrementTurn: () => set((state) => ({ turnCount: state.turnCount + 1 })),
    reset: () => set({
        messages: [],
        stage: 'rabbit_hole',
        isTyping: false,
        typingMember: null,
        turnCount: 0,
        speakers: {}
    }),
}));
