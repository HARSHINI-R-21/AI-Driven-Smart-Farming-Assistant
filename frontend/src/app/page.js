"use client";

import styles from "./landing.module.css";
import Link from "next/link";
import { useLanguage, LanguageSelector } from "@/components/LanguageProvider";

const landingTranslations = {
  en: {
    eyebrow: "🌿 SMARTER FARMING, BETTER FUTURE",
    heading: "Empowering Farmers with",
    headingHighlight: "AI-Powered Guidance",
    description: "Your smart agricultural assistant for accessible farming knowledge. Ask questions, explore crop guidance and receive multilingual support in your preferred language.",
    started: "Get Started →",
    loginAssistant: "Login to Assistant",
    trust: ["✓ Multilingual Support", "✓ AI-Assisted Guidance", "✓ Voice Interaction"],
    artCaption: "Growing knowledge, growing possibilities.",
    offer: "WHAT WE OFFER",
    featuresHeading: "Everything You Need for Smarter Farming",
    featuresDescription: "Explore agricultural assistance designed to make farming information easier to access.",
    languageEyebrow: "YOUR LANGUAGE, YOUR CHOICE",
    languageHeading: "Agricultural Guidance in Your Language",
    languageDescription: "Access the assistant with support for four languages, making agricultural information more accessible.",
    voiceEyebrow: "VOICE-ENABLED ASSISTANCE",
    voiceHeading: "Ask Questions. Get Guidance. Farm Smarter.",
    voiceDescription: "Use voice interaction or text to ask agricultural questions and receive AI-assisted responses.",
    explore: "Start exploring →",
    footerDescription: "Making agricultural knowledge more accessible through AI and multilingual technology.",
    features: [
      ["Crop Guidance", "Get AI-assisted guidance for growing crops such as Tomato, Potato and Wheat."],
      ["Soil Health", "Explore agricultural guidance related to soil health and better farming practices."],
      ["Pest & Disease", "Understand common crop pests and diseases with evidence-based agricultural information."],
      ["Government Schemes", "Explore government agricultural scheme information. Verification is ongoing."]
    ]
  },
  ta: {
    eyebrow: "🌿 சிறந்த விவசாயம், சிறந்த எதிர்காலம்",
    heading: "விவசாயிகளுக்கு அதிகாரமளிக்கும்",
    headingHighlight: "AI வழிகாட்டுதல்",
    description: "விவசாய அறிவைப் பெறுவதற்கான உங்கள் ஸ்மார்ட் உதவியாளர். கேள்விகளைக் கேட்டு, பயிர் வழிகாட்டுதலை அறிந்து, விருப்பமான மொழியில் உதவியைப் பெறுங்கள்.",
    started: "தொடங்குங்கள் →",
    loginAssistant: "உதவியாளரிடம் உள்நுழையவும்",
    trust: ["✓ பன்மொழி ஆதரவு", "✓ AI வழிகாட்டுதல்", "✓ குரல் தொடர்பு"],
    artCaption: "வளரும் அறிவு, வளரும் வாய்ப்புகள்.",
    offer: "எங்கள் சேவைகள்",
    featuresHeading: "சிறந்த விவசாயத்திற்குத் தேவையான அனைத்தும்",
    featuresDescription: "விவசாயத் தகவல்களை எளிதாகப் பெற உதவும் சேவைகளை ஆராயுங்கள்.",
    languageEyebrow: "உங்கள் மொழி, உங்கள் விருப்பம்",
    languageHeading: "உங்கள் மொழியில் விவசாய வழிகாட்டுதல்",
    languageDescription: "நான்கு மொழிகளில் உதவியாளரைப் பயன்படுத்தி விவசாயத் தகவல்களை எளிதாகப் பெறுங்கள்.",
    voiceEyebrow: "குரல் வழி உதவி",
    voiceHeading: "கேளுங்கள். வழிகாட்டுதலைப் பெறுங்கள். சிறப்பாக விவசாயம் செய்யுங்கள்.",
    voiceDescription: "குரல் அல்லது உரை மூலம் விவசாயக் கேள்விகளைக் கேட்டு AI உதவியுடன் பதில்களைப் பெறுங்கள்.",
    explore: "ஆராயத் தொடங்குங்கள் →",
    footerDescription: "AI மற்றும் பன்மொழித் தொழில்நுட்பம் மூலம் விவசாய அறிவை எளிதாகப் பெற உதவுகிறோம்.",
    features: [
      ["பயிர் வழிகாட்டுதல்", "தக்காளி, உருளைக்கிழங்கு மற்றும் கோதுமை போன்ற பயிர்களை வளர்ப்பதற்கான AI வழிகாட்டுதலைப் பெறுங்கள்."],
      ["மண் ஆரோக்கியம்", "மண் ஆரோக்கியம் மற்றும் சிறந்த விவசாய முறைகள் பற்றிய வழிகாட்டுதலை அறியுங்கள்."],
      ["பூச்சி மற்றும் நோய்", "ஆதாரப்பூர்வமான தகவல்களின் மூலம் பயிர் பூச்சிகள் மற்றும் நோய்களைப் புரிந்துகொள்ளுங்கள்."],
      ["அரசுத் திட்டங்கள்", "அரசின் விவசாயத் திட்டங்கள் பற்றிய தகவல்களை அறியுங்கள். சரிபார்ப்பு நடைபெற்று வருகிறது."]
    ]
  },
  hi: {
    eyebrow: "🌿 बेहतर खेती, बेहतर भविष्य",
    heading: "किसानों को सशक्त बनाएँ",
    headingHighlight: "AI आधारित मार्गदर्शन",
    description: "कृषि संबंधी जानकारी के लिए आपका स्मार्ट सहायक। प्रश्न पूछें, फसल मार्गदर्शन जानें और अपनी पसंदीदा भाषा में सहायता प्राप्त करें।",
    started: "शुरू करें →",
    loginAssistant: "सहायक में लॉगिन करें",
    trust: ["✓ बहुभाषी सहायता", "✓ AI मार्गदर्शन", "✓ आवाज़ से बातचीत"],
    artCaption: "बढ़ता ज्ञान, बढ़ती संभावनाएँ।",
    offer: "हमारी सेवाएँ",
    featuresHeading: "बेहतर खेती के लिए आपकी ज़रूरत की हर सुविधा",
    featuresDescription: "कृषि जानकारी आसानी से प्राप्त करने के लिए बनाई गई सेवाओं को जानें।",
    languageEyebrow: "आपकी भाषा, आपकी पसंद",
    languageHeading: "आपकी भाषा में कृषि मार्गदर्शन",
    languageDescription: "चार भाषाओं में सहायक का उपयोग करके कृषि जानकारी आसानी से प्राप्त करें।",
    voiceEyebrow: "आवाज़ आधारित सहायता",
    voiceHeading: "प्रश्न पूछें। मार्गदर्शन पाएँ। बेहतर खेती करें।",
    voiceDescription: "आवाज़ या टेक्स्ट के माध्यम से कृषि प्रश्न पूछें और AI की सहायता से उत्तर प्राप्त करें।",
    explore: "जानना शुरू करें →",
    footerDescription: "AI और बहुभाषी तकनीक के माध्यम से कृषि ज्ञान को अधिक सुलभ बनाना।",
    features: [
      ["फसल मार्गदर्शन", "टमाटर, आलू और गेहूँ जैसी फसलों को उगाने के लिए AI आधारित मार्गदर्शन प्राप्त करें।"],
      ["मिट्टी का स्वास्थ्य", "मिट्टी के स्वास्थ्य और बेहतर कृषि पद्धतियों के बारे में जानकारी प्राप्त करें।"],
      ["कीट और रोग", "प्रमाण-आधारित कृषि जानकारी से फसल के सामान्य कीटों और रोगों को समझें।"],
      ["सरकारी योजनाएँ", "सरकारी कृषि योजनाओं की जानकारी प्राप्त करें। सत्यापन जारी है।"]
    ]
  },
  kn: {
    eyebrow: "🌿 ಉತ್ತಮ ಕೃಷಿ, ಉತ್ತಮ ಭವಿಷ್ಯ",
    heading: "ರೈತರನ್ನು ಸಬಲಗೊಳಿಸುವ",
    headingHighlight: "AI ಮಾರ್ಗದರ್ಶನ",
    description: "ಕೃಷಿ ಜ್ಞಾನಕ್ಕಾಗಿ ನಿಮ್ಮ ಸ್ಮಾರ್ಟ್ ಸಹಾಯಕ. ಪ್ರಶ್ನೆಗಳನ್ನು ಕೇಳಿ, ಬೆಳೆ ಮಾರ್ಗದರ್ಶನವನ್ನು ತಿಳಿದು ನಿಮ್ಮ ಆಯ್ಕೆಯ ಭಾಷೆಯಲ್ಲಿ ಸಹಾಯ ಪಡೆಯಿರಿ.",
    started: "ಪ್ರಾರಂಭಿಸಿ →",
    loginAssistant: "ಸಹಾಯಕನಿಗೆ ಲಾಗಿನ್ ಮಾಡಿ",
    trust: ["✓ ಬಹುಭಾಷಾ ಬೆಂಬಲ", "✓ AI ಮಾರ್ಗದರ್ಶನ", "✓ ಧ್ವನಿ ಸಂವಹನ"],
    artCaption: "ಬೆಳೆಯುವ ಜ್ಞಾನ, ಬೆಳೆಯುವ ಅವಕಾಶಗಳು.",
    offer: "ನಮ್ಮ ಸೇವೆಗಳು",
    featuresHeading: "ಉತ್ತಮ ಕೃಷಿಗೆ ಬೇಕಾದ ಎಲ್ಲವೂ",
    featuresDescription: "ಕೃಷಿ ಮಾಹಿತಿಯನ್ನು ಸುಲಭವಾಗಿ ಪಡೆಯಲು ರೂಪಿಸಲಾದ ಸಹಾಯವನ್ನು ಅನ್ವೇಷಿಸಿ.",
    languageEyebrow: "ನಿಮ್ಮ ಭಾಷೆ, ನಿಮ್ಮ ಆಯ್ಕೆ",
    languageHeading: "ನಿಮ್ಮ ಭಾಷೆಯಲ್ಲಿ ಕೃಷಿ ಮಾರ್ಗದರ್ಶನ",
    languageDescription: "ನಾಲ್ಕು ಭಾಷೆಗಳ ಬೆಂಬಲದೊಂದಿಗೆ ಕೃಷಿ ಮಾಹಿತಿಯನ್ನು ಸುಲಭವಾಗಿ ಪಡೆಯಿರಿ.",
    voiceEyebrow: "ಧ್ವನಿ ಆಧಾರಿತ ಸಹಾಯ",
    voiceHeading: "ಪ್ರಶ್ನೆ ಕೇಳಿ. ಮಾರ್ಗದರ್ಶನ ಪಡೆಯಿರಿ. ಉತ್ತಮ ಕೃಷಿ ಮಾಡಿ.",
    voiceDescription: "ಧ್ವನಿ ಅಥವಾ ಪಠ್ಯದ ಮೂಲಕ ಕೃಷಿ ಪ್ರಶ್ನೆಗಳನ್ನು ಕೇಳಿ AI ಸಹಾಯದಿಂದ ಉತ್ತರಗಳನ್ನು ಪಡೆಯಿರಿ.",
    explore: "ಅನ್ವೇಷಿಸಲು ಪ್ರಾರಂಭಿಸಿ →",
    footerDescription: "AI ಮತ್ತು ಬಹುಭಾಷಾ ತಂತ್ರಜ್ಞಾನದ ಮೂಲಕ ಕೃಷಿ ಜ್ಞಾನವನ್ನು ಸುಲಭವಾಗಿ ಲಭ್ಯವಾಗಿಸುವುದು.",
    features: [
      ["ಬೆಳೆ ಮಾರ್ಗದರ್ಶನ", "ಟೊಮೆಟೊ, ಆಲೂಗಡ್ಡೆ ಮತ್ತು ಗೋಧಿಯಂತಹ ಬೆಳೆಗಳನ್ನು ಬೆಳೆಯಲು AI ಮಾರ್ಗದರ್ಶನ ಪಡೆಯಿರಿ."],
      ["ಮಣ್ಣಿನ ಆರೋಗ್ಯ", "ಮಣ್ಣಿನ ಆರೋಗ್ಯ ಮತ್ತು ಉತ್ತಮ ಕೃಷಿ ಪದ್ಧತಿಗಳ ಬಗ್ಗೆ ಮಾರ್ಗದರ್ಶನ ಪಡೆಯಿರಿ."],
      ["ಕೀಟ ಮತ್ತು ರೋಗ", "ಆಧಾರಿತ ಕೃಷಿ ಮಾಹಿತಿಯ ಮೂಲಕ ಸಾಮಾನ್ಯ ಬೆಳೆ ಕೀಟಗಳು ಮತ್ತು ರೋಗಗಳನ್ನು ಅರ್ಥಮಾಡಿಕೊಳ್ಳಿ."],
      ["ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು", "ಸರ್ಕಾರದ ಕೃಷಿ ಯೋಜನೆಗಳ ಮಾಹಿತಿಯನ್ನು ತಿಳಿಯಿರಿ. ಪರಿಶೀಲನೆ ನಡೆಯುತ್ತಿದೆ."]
    ]
  }
};

const featureIcons = ["🌱", "🌿", "🐛", "🏛️"];

export default function Home() {
  const { language, t } = useLanguage();
  const copy = landingTranslations[language] || landingTranslations.en;

  return (
    <main className={styles.page}>
      <header className={styles.header}>
        <Link href="/" className={styles.brand}>
          <span className={styles.brandIcon}>🌾</span>
          <span>
            <strong>Smart Farming Assistant</strong>
            <small>AI-POWERED AGRICULTURAL SUPPORT</small>
          </span>
        </Link>

        <nav className={styles.nav}>
          <LanguageSelector />
          <Link href="/login" className={styles.login}>
            {t("login")}
          </Link>
          <Link href="/register" className={styles.navButton}>
            {t("getStarted")}
          </Link>
        </nav>
      </header>

      <section className={styles.hero}>
        <div>
          <span className={styles.eyebrow}>{copy.eyebrow}</span>

          <h1>
            {copy.heading}{" "}
            <span>{copy.headingHighlight}</span>
          </h1>

          <p>{copy.description}</p>

          <div className={styles.actions}>
            <Link href="/register" className={styles.primaryButton}>
              {copy.started}
            </Link>
            <Link href="/login" className={styles.secondaryButton}>
              {copy.loginAssistant}
            </Link>
          </div>

          <div className={styles.trust}>
            {copy.trust.map((item) => (
              <span key={item}>{item}</span>
            ))}
          </div>
        </div>

        <div className={styles.heroArt} aria-hidden="true">
          <div className={styles.artCircle}>
            <span>🌾</span>
            <span>🌱</span>
            <span>🚜</span>
          </div>
          <div className={styles.artCaption}>{copy.artCaption}</div>
        </div>
      </section>

      <section className={styles.features} id="features">
        <div className={styles.sectionHeading}>
          <span className={styles.eyebrow}>{copy.offer}</span>
          <h2>{copy.featuresHeading}</h2>
          <p>{copy.featuresDescription}</p>
        </div>

        <div className={styles.featureGrid}>
          {copy.features.map((feature, index) => (
            <article className={styles.featureCard} key={index}>
              <div className={styles.featureIcon}>{featureIcons[index]}</div>
              <h3>{feature[0]}</h3>
              <p>{feature[1]}</p>
            </article>
          ))}
        </div>
      </section>

      <section className={styles.language}>
        <div>
          <span className={styles.eyebrow}>{copy.languageEyebrow}</span>
          <h2>{copy.languageHeading}</h2>
          <p>{copy.languageDescription}</p>
        </div>

        <div className={styles.languageList}>
          <span>English</span>
          <span>தமிழ்</span>
          <span>हिन्दी</span>
          <span>ಕನ್ನಡ</span>
        </div>
      </section>

      <section className={styles.voice}>
        <div className={styles.voiceIcon}>🎙️</div>
        <div>
          <span className={styles.eyebrow}>{copy.voiceEyebrow}</span>
          <h2>{copy.voiceHeading}</h2>
          <p>{copy.voiceDescription}</p>
          <Link href="/register" className={styles.textLink}>
            {copy.explore}
          </Link>
        </div>
      </section>

      <footer className={styles.footer}>
        <strong>🌾 Smart Farming Assistant</strong>
        <p>{copy.footerDescription}</p>
        <small>© 2026 Smart Farming Assistant. All rights reserved.</small>
      </footer>
    </main>
  );
}