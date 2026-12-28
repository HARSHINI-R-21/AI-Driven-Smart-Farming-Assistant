import "./globals.css";
import { LanguageProvider } from "@/components/LanguageProvider";
import ServiceWorkerRegistration from "@/components/ServiceWorkerRegistration";

export const metadata = {
  title: "Smart Farming Assistant",
  description:
    "AI-powered multilingual agricultural guidance and farmer support.",
  applicationName: "Smart Farming Assistant",
  manifest: "/manifest.webmanifest",
  appleWebApp: {
    capable: true,
    title: "Smart Farming",
    statusBarStyle: "default",
  },
  icons: {
    icon: [
      {
        url: "/icons/icon-192x192.png",
        sizes: "192x192",
        type: "image/png",
      },
      {
        url: "/icons/icon-512x512.png",
        sizes: "512x512",
        type: "image/png",
      },
    ],
    apple: "/icons/icon-192x192.png",
  },
};

export const viewport = {
  themeColor: "#237a45",
  width: "device-width",
  initialScale: 1,
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>
        <LanguageProvider>
      <ServiceWorkerRegistration />
      {children}
  </LanguageProvider>
      </body>
    </html>
  );
}
