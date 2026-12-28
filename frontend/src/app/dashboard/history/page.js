
"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { onAuthStateChanged, signOut } from "firebase/auth";
import ReactMarkdown from "react-markdown";
import { auth } from "@/lib/firebase";
import {
  useLanguage,
  LanguageSelector,
} from "@/components/LanguageProvider";


const historyMessages = {
  en: {
    deleteConfirm: "Are you sure you want to delete all chat history?",
    deleteOne: "Are you sure you want to delete this conversation?",
    loading: "Loading your chat history...",
    subtitle: "Review your previous agricultural questions and guidance.",
    noResults: "No conversations found.",
    sources: "Referenced Sources & Evidence",
    page: "Page",
    dashboard: "Dashboard",
    assistant: "AI Assistant",
    guidance: "Crop Guidance",
    helpTitle: "Need assistance?",
    helpText: "Ask the AI assistant for agricultural guidance.",
    offlineWarning: "You are offline. Your saved chat history is available.",
  },
  ta: {
    deleteConfirm: "அனைத்து உரையாடல் வரலாற்றையும் நீக்க விரும்புகிறீர்களா?",
    deleteOne: "இந்த உரையாடலை நீக்க விரும்புகிறீர்களா?",
    loading: "உங்கள் உரையாடல் வரலாறு ஏற்றப்படுகிறது...",
    subtitle: "உங்கள் முந்தைய விவசாயக் கேள்விகள் மற்றும் வழிகாட்டுதல்களைப் பார்க்கவும்.",
    noResults: "உரையாடல்கள் எதுவும் இல்லை.",
    sources: "ஆதாரங்கள் மற்றும் சான்றுகள்",
    page: "பக்கம்",
    dashboard: "முகப்பு பலகை",
    assistant: "AI உதவியாளர்",
    guidance: "பயிர் வழிகாட்டுதல்",
    helpTitle: "உதவி தேவையா?",
    helpText: "விவசாய வழிகாட்டுதலுக்கு AI உதவியாளரிடம் கேளுங்கள்.",
    offlineWarning: "நீங்கள் இணைய இணைப்பில் இல்லை. உங்கள் சேமிக்கப்பட்ட உரையாடல் வரலாறு கிடைக்கும்.",
  },
  hi: {
    deleteConfirm: "क्या आप पूरा चैट इतिहास हटाना चाहते हैं?",
    deleteOne: "क्या आप इस बातचीत को हटाना चाहते हैं?",
    loading: "आपका चैट इतिहास लोड हो रहा है...",
    subtitle: "अपने पिछले कृषि प्रश्नों और मार्गदर्शन को देखें।",
    noResults: "कोई बातचीत नहीं मिली।",
    sources: "संदर्भित स्रोत और प्रमाण",
    page: "पृष्ठ",
    dashboard: "डैशबोर्ड",
    assistant: "AI सहायक",
    guidance: "फसल मार्गदर्शन",
    helpTitle: "सहायता चाहिए?",
    helpText: "कृषि मार्गदर्शन के लिए AI सहायक से पूछें।",
    offlineWarning: "आप ऑफ़लाइन हैं। आपका सहेजा गया चैट इतिहास उपलब्ध है।",
  },
  kn: {
    deleteConfirm: "ಎಲ್ಲಾ ಚಾಟ್ ಇತಿಹಾಸವನ್ನು ಅಳಿಸಲು ನೀವು ಖಚಿತವಾಗಿ ಬಯಸುವಿರಾ?",
    deleteOne: "ಈ ಸಂಭಾಷಣೆಯನ್ನು ಅಳಿಸಲು ನೀವು ಖಚಿತವಾಗಿ ಬಯಸುವಿರಾ?",
    loading: "ನಿಮ್ಮ ಚಾಟ್ ಇತಿಹಾಸವನ್ನು ಲೋಡ್ ಮಾಡಲಾಗುತ್ತಿದೆ...",
    subtitle: "ನಿಮ್ಮ ಹಿಂದಿನ ಕೃಷಿ ಪ್ರಶ್ನೆಗಳು ಮತ್ತು ಮಾರ್ಗದರ್ಶನವನ್ನು ಪರಿಶೀಲಿಸಿ.",
    noResults: "ಯಾವುದೇ ಸಂಭಾಷಣೆಗಳು ಕಂಡುಬಂದಿಲ್ಲ.",
    sources: "ಉಲ್ಲೇಖಿತ ಮೂಲಗಳು ಮತ್ತು ಸಾಕ್ಷ್ಯಗಳು",
    page: "ಪುಟ",
    dashboard: "ಡ್ಯಾಶ್‌ಬೋರ್ಡ್",
    assistant: "AI ಸಹಾಯಕ",
    guidance: "ಬೆಳೆ ಮಾರ್ಗದರ್ಶನ",
    helpTitle: "ಸಹಾಯ ಬೇಕೇ?",
    helpText: "ಕೃಷಿ ಮಾರ್ಗದರ್ಶನಕ್ಕಾಗಿ AI ಸಹಾಯಕರನ್ನು ಕೇಳಿ.",
    offlineWarning: "ನೀವು ಆಫ್‌ಲೈನ್‌ನಲ್ಲಿದ್ದೀರಿ. ನಿಮ್ಮ ಉಳಿಸಿದ ಚಾಟ್ ಇತಿಹಾಸ ಲಭ್ಯವಿದೆ.",
  },
};


export default function HistoryPage() {
  const router = useRouter();
  const pathname = usePathname();
  const { language, t } = useLanguage();
  const messages = historyMessages[language] || historyMessages.en;

  const [user, setUser] = useState(null);
  const [authLoading, setAuthLoading] = useState(true);
  const [isOnline, setIsOnline] = useState(true);

useEffect(() => {
  const updateOnlineStatus = () => {
    setIsOnline(navigator.onLine);
  };

  updateOnlineStatus();

  window.addEventListener("online", updateOnlineStatus);
  window.addEventListener("offline", updateOnlineStatus);

  return () => {
    window.removeEventListener("online", updateOnlineStatus);
    window.removeEventListener("offline", updateOnlineStatus);
  };
}, []);
  const [chatHistory, setChatHistory] = useState([]);
  const [searchTerm, setSearchTerm] = useState("");
  const [expandedChatId, setExpandedChatId] = useState(null);

  const isHistoryLoaded = useRef(false);

  useEffect(() => {
    const unsubscribe = onAuthStateChanged(auth, (currentUser) => {
      setUser(currentUser);
      setAuthLoading(false);

      if (!currentUser) {
        setChatHistory([]);
        isHistoryLoaded.current = false;
        router.replace("/");
        return;
      }

      const historyKey = `chatHistory_${currentUser.uid}`;

      try {
        const savedHistory = localStorage.getItem(historyKey);
        const parsedHistory = savedHistory
          ? JSON.parse(savedHistory)
          : [];

        setChatHistory(
          Array.isArray(parsedHistory) ? parsedHistory : []
        );
        isHistoryLoaded.current = true;
      } catch (error) {
        console.error("Unable to load chat history:", error);
        setChatHistory([]);
        isHistoryLoaded.current = true;
      }
    });

    return () => unsubscribe();
  }, [router]);

    useEffect(() => {
    if (pathname !== "/dashboard/history" || !user) return;

    const historyKey = `chatHistory_${user.uid}`;

    try {
      const savedHistory = localStorage.getItem(historyKey);
      const parsedHistory = savedHistory
        ? JSON.parse(savedHistory)
        : [];

      setChatHistory(
        Array.isArray(parsedHistory) ? parsedHistory : []
      );
      isHistoryLoaded.current = true;
    } catch (error) {
      console.error("Unable to refresh chat history:", error);
    }
  }, [pathname, user]);

  useEffect(() => {
    if (!user || !isHistoryLoaded.current) return;

    const historyKey = `chatHistory_${user.uid}`;
    localStorage.setItem(historyKey, JSON.stringify(chatHistory));
  }, [chatHistory, user]);

  const filteredChats = chatHistory.filter((chat) =>
    (chat.question || "")
      .toLowerCase()
      .includes(searchTerm.toLowerCase())
  );

  function deleteChat(chatId) {
    if (!window.confirm(messages.deleteOne)) return;

    setChatHistory((previous) =>
      previous.filter((chat) => chat.id !== chatId)
    );

    if (expandedChatId === chatId) {
      setExpandedChatId(null);
    }
  }

  function deleteAllChats() {
    if (!window.confirm(messages.deleteConfirm)) return;

    setChatHistory([]);
    setExpandedChatId(null);
  }

  async function handleLogout() {
    try {
      await signOut(auth);
      router.replace("/");
    } catch (error) {
      console.error("Logout failed:", error);
    }
  }

  if (authLoading) {
    return (
      <div className="history-loading">
        <p>{messages.loading}</p>
      </div>
    );
  }

  if (!user) return null;

  return (
    <main className="dashboard history-dashboard">
  {!isOnline && (
    <div
      role="alert"
      style={{
        backgroundColor: "#fff3cd",
        color: "#856404",
        padding: "12px 16px",
        textAlign: "center",
        borderRadius: "8px",
        margin: "12px",
        fontWeight: "600",
      }}
    >
      ⚠️ {messages.offlineWarning}
    </div>
  )}

  <aside className="sidebar">
        <div className="brand">
          <span className="brand-icon">🌱</span>
          <div>
            <h2>Smart Farming</h2>
            <p>AI Assistant</p>
          </div>
        </div>

        <nav className="navigation">
          <Link href="/dashboard" className="nav-link">
            🏠 {t("dashboard")}
          </Link>

          <Link href="/dashboard#assistant" className="nav-link">
            💬 {messages.assistant}
          </Link>

          <Link href="/dashboard#guidance" className="nav-link">
            🌾 {messages.guidance}
          </Link>

          <Link
            href="/dashboard/history"
            className="nav-link active"
          >
            📚 {t("chatHistory")}
          </Link>
        </nav>

        <div className="sidebar-bottom">
          <div className="help-card">
            <h4>{messages.helpTitle}</h4>
            <p>{messages.helpText}</p>
            <Link href="/dashboard#assistant">
              {messages.assistant} →
            </Link>
          </div>

          <div className="sidebar-footer">
            <p>🌿 Smart Farming Assistant</p>
          </div>
        </div>
      </aside>

      <section className="main-content history-main">
        <header className="history-topbar">
          <div>
            <p className="history-eyebrow">
              Smart Farming Assistant
            </p>
            <h2>{t("chatHistory")}</h2>
          </div>

          <div className="history-account">
            <LanguageSelector />
            <div className="history-user">
              <span className="history-avatar">👨‍🌾</span>
              <span>{user.displayName || user.email}</span>
            </div>
            <button
              className="history-logout"
              onClick={handleLogout}
            >
              {t("logout")}
            </button>
          </div>
        </header>


        <div className="history-heading">
          <div>
            <h1>{t("chatHistory")}</h1>
            <p>{messages.subtitle}</p>
          </div>

          {chatHistory.length > 0 && (
            <button
              className="history-delete-all"
              onClick={deleteAllChats}
            >
              🗑️ {t("deleteAll")}
            </button>
          )}
        </div>

        <div className="history-search">
          <span>🔍</span>
          <input
            type="text"
            value={searchTerm}
            onChange={(event) => setSearchTerm(event.target.value)}
            placeholder={t("searchHistory")}
          />
        </div>

        {filteredChats.length === 0 ? (
          <div className="history-empty">
            <div>📚</div>
            <h3>{t("noHistory")}</h3>
            <p>{messages.noResults}</p>
            <Link href="/dashboard#assistant">
              {messages.assistant} →
            </Link>
          </div>
        ) : (
          <div className="history-list">
            {filteredChats.map((chat) => {
              const isExpanded = expandedChatId === chat.id;
              const citations = Array.isArray(chat.citations)
                ? chat.citations
                : [];

              return (
                <article
                  className="history-card"
                  key={chat.id}
                >
                  <div className="history-card-header">
                    <div className="history-question">
                      <span className="history-question-icon">
                        💬
                      </span>
                      <div>
                        <h3>{chat.question}</h3>
                        <p>
                          📅 {chat.date || ""}
                          {" · "}
                          🌐 {String(chat.language || "en").toUpperCase()}
                        </p>
                      </div>
                    </div>

                    <div className="history-actions">
                      <button
                        className="history-view-button"
                        onClick={() =>
                          setExpandedChatId(
                            isExpanded ? null : chat.id
                          )
                        }
                      >
                        {isExpanded ? t("hideChat") : t("viewChat")}
                      </button>

                      <button
                        className="history-delete-button"
                        onClick={() => deleteChat(chat.id)}
                        aria-label={t("deleteChat")}
                        title={t("deleteChat")}
                      >
                        🗑️
                      </button>
                    </div>
                  </div>

                  {isExpanded && (
                    <div className="history-answer">
                      <h4>🌱 {t("answer")}</h4>

                      <div className="history-markdown">
                        <ReactMarkdown>
                          {chat.answer || ""}
                        </ReactMarkdown>
                      </div>

                      {citations.length > 0 && (
                        <div className="history-citations">
                          <h4>📚 {messages.sources}</h4>
                          <ul>
                            {citations.map((citation, index) => (
                              <li
                                key={`${citation.chunk_id || "source"}-${index}`}
                              >
                                <strong>
                                  {citation.chunk_id || "Source"}
                                </strong>
                                {" — "}
                                {citation.source || "Agricultural reference"}
                                {citation.source_pdf_page != null && (
                                  <>
                                    {" ("}
                                    {messages.page}{" "}
                                    {citation.source_pdf_page}
                                    {")"}
                                  </>
                                )}
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}
                    </div>
                  )}
                </article>
              );
            })}
          </div>
        )}

        <footer className="main-footer">
          <p>{t("footer")}</p>
        </footer>
      </section>
    </main>
  );
}
