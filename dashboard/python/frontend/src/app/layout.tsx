import type { Metadata } from "next";
import { Inter, JetBrains_Mono } from "next/font/google";
import "./globals.css";

const inter = Inter({ subsets: ["latin"], variable: "--font-inter" });
const mono = JetBrains_Mono({ subsets: ["latin"], variable: "--font-mono" });

export const metadata: Metadata = {
  title: "Global Food Price Inflation and Volatility Analysis",
  description:
    "Dasbor pemantauan inflasi harga pangan global, volatilitas pasar, penggerak makro, dan profil risiko negara periode 2015–2026.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="id" className="dark">
      <body className={`${inter.variable} ${mono.variable} font-sans antialiased bg-[#080c14] text-slate-100`}>
        {children}
      </body>
    </html>
  );
}
