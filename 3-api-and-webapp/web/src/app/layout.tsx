import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "الگوریتم خفاش × مسئلهٔ رژیم غذایی",
  description: "شبیه‌ساز زندهٔ بهینه‌سازی فراابتکاری رژیم غذایی با الگوریتم خفاش و مقایسه با LP",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="fa" dir="rtl">
      <body className="bg-[#F8F6FC] text-slate-900 antialiased">{children}</body>
    </html>
  );
}
