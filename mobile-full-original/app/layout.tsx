import type { Metadata } from "next";
import "./globals.css";
import {BRAND} from '../lib/edition.mjs';

export const viewport = {width:'device-width',initialScale:1,viewportFit:'cover',themeColor:'#243c54'};

export const metadata: Metadata = {
  title: BRAND+" · 手机版流水记录",
  description: "独立账本、逐口保存、日期分期流水与私有备份、下风50%与100%统计。",
  manifest: "/manifest.webmanifest",
  other: {"81858-app":"mobile"},
  appleWebApp: {capable:true,title:BRAND,statusBarStyle:"default"},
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
