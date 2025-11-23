import { ChatInterface } from "@/components/chat/chat-interface";

export default function Home() {
  return (
    <main className="flex-1 flex flex-col items-center justify-center p-4 md:p-8 bg-background">
      <ChatInterface />
    </main>
  );
}
