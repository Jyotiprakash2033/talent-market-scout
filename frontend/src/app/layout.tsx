
import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Talent Market Scout",
  description:
    "Evidence-based talent market research and hiring intelligence.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="min-h-screen antialiased">
        {children}
      </body>
    </html>
  );
}
