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
  title: "Proft innhold til sosiale medier — på minutter",
  description:
    "Vi forteller deg hva du skal poste, og lager innlegget av dine egne bilder. Laget for små norske bedrifter — enklere enn vanlige AI-verktøy.",
  openGraph: {
    title: "Proft innhold til sosiale medier — på minutter",
    description:
      "Vi forteller deg hva du skal poste, og lager innlegget av dine egne bilder. Laget for små norske bedrifter.",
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
      <body className="bg-paper text-stone-800 antialiased">
        {children}
        <Analytics />
      </body>
    </html>
  );
}
