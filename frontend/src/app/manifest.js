
export default function manifest() {
  return {
    id: "/",
    name: "Smart Farming Assistant",
    short_name: "Smart Farming",
    description:
      "AI-powered multilingual agricultural guidance and farmer support.",
    start_url: "/",
    scope: "/",
    display: "standalone",
    background_color: "#ffffff",
    theme_color: "#237a45",
    orientation: "portrait",
    icons: [
      {
        src: "/icons/icon-192x192.png",
        sizes: "192x192",
        type: "image/png",
      },
      {
        src: "/icons/icon-512x512.png",
        sizes: "512x512",
        type: "image/png",
      },
    ],
  };
}
