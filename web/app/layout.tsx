import type { Metadata } from "next";
import { Sofia_Sans, Sofia_Sans_Condensed, IBM_Plex_Mono } from "next/font/google";
import "./globals.css";

const body = Sofia_Sans({
  subsets: ["latin", "cyrillic"],
  weight: ["300", "400", "500", "600", "700", "800"],
  display: "swap",
  variable: "--font-body",
});

const display = Sofia_Sans_Condensed({
  subsets: ["latin", "cyrillic"],
  weight: ["600", "700"],
  display: "swap",
  variable: "--font-display",
});

const mono = IBM_Plex_Mono({
  subsets: ["latin", "cyrillic"],
  weight: ["400", "500", "600"],
  display: "swap",
  variable: "--font-mono",
});

export const metadata: Metadata = {
  title: "недвижим.ai — Due-diligence на имот за 40 секунди",
  description:
    "Официални данни от кадастъра на България. История на собствеността, профил на сградата, червени флагове — преди да подпишете каквото и да е.",
  metadataBase: new URL("https://nedvizhim.ai"),
  openGraph: {
    title: "недвижим.ai",
    description: "Due-diligence на имот за 40 секунди.",
    locale: "bg_BG",
    type: "website",
  },
  twitter: {
    card: "summary_large_image",
    title: "недвижим.ai",
    description: "Due-diligence на имот за 40 секунди.",
  },
  robots: {
    index: true,
    follow: true,
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html
      lang="bg"
      className={`${body.variable} ${display.variable} ${mono.variable}`}
    >
      <body className="font-sans bg-cream text-ink">{children}</body>
    </html>
  );
}
