import type { Metadata } from "next";
import { Outfit } from "next/font/google";
import "./globals.css";
import { cn } from "@/lib/utils";

const outfit = Outfit({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "The Teacup Tribunal",
  description: "Outsource your overthinking to the Council.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className={cn(outfit.className, "bg-background text-foreground antialiased min-h-screen flex flex-col")}>
        {children}
      </body>
    </html>
  );
}
