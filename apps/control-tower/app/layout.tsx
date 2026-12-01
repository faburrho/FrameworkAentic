import "./globals.css";

export const metadata = { title: "Control Tower | FrameworkAgentic" };

import type { ReactNode } from "react";

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="es">
      <body>{children}</body>
    </html>
  );
}
