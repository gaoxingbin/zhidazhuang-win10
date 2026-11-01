import type { Metadata } from "next";
import "./globals.css";

export const viewport = {width:'device-width',initialScale:1,viewportFit:'cover',themeColor:'#243c54'};

export const metadata: Metadata = {
  title: "只打庄81858 · 手机版流水记录",
  description: "独立账本、逐口保存、日期分期流水与私有备份。",
  manifest: "/manifest.webmanifest",
  other: {"81858-app":"mobile"},
  appleWebApp: {capable:true,title:"只打庄81858",statusBarStyle:"default"},
  icons: {
    icon: "/favicon.svg",
    shortcut: "/favicon.svg",
    apple: "/icon-180.png",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="zh-CN">
      <body className="antialiased">{children}</body>
    </html>
  );
}
