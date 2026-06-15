import type { Metadata } from "next";
import { Inter } from "next/font/google";
import { Analytics } from "@vercel/analytics/react";
import "./globals.css";

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
  display: "swap",
});

export const metadata: Metadata = {
  title: "Ferdig innhold til sosiale medier på sekunder",
  description:
    "Beskriv bedriften din én gang og få ferdige innlegg — bilder og tekst — tilpasset merkevaren din. På norsk eller engelsk. Bygget for små bedrifter.",
  openGraph: {
    title: "Ferdig innhold til sosiale medier på sekunder",
    description:
      "AI-markedsføring for små bedrifter. Beskriv bedriften din én gang og generer ferdige innlegg på sekunder.",
    type: "website",
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="no" className={inter.variable}>
      <body className="bg-white text-slate-900 antialiased">
        {children}
        <Analytics />
      </body>
    </html>
  );
}
