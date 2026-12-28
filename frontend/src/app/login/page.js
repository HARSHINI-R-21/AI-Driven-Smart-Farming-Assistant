"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import {
  signInWithEmailAndPassword,
  signInWithPopup
} from "firebase/auth";
import { auth, googleProvider } from "@/lib/firebase";
import { useLanguage, LanguageSelector } from "@/components/LanguageProvider";
import styles from "../auth.module.css";

const loginTranslations = {
  en: {
    title: "Farmer Login",
    welcome: "Welcome back to Smart Farming Assistant",
    email: "Email Address",
    emailPlaceholder: "Enter your email",
    password: "Password",
    passwordPlaceholder: "Enter your password",
    loggingIn: "Logging in...",
    login: "Login",
    or: "OR",
    google: "Continue with Google",
    newFarmer: "New farmer?",
    create: "Create an account",
    error: "Login failed. Please check your email and password."
  },
  ta: {
    title: "விவசாயி உள்நுழைவு",
    welcome: "ஸ்மார்ட் விவசாய உதவியாளருக்கு மீண்டும் வரவேற்கிறோம்",
    email: "மின்னஞ்சல் முகவரி",
    emailPlaceholder: "உங்கள் மின்னஞ்சலை உள்ளிடவும்",
    password: "கடவுச்சொல்",
    passwordPlaceholder: "உங்கள் கடவுச்சொல்லை உள்ளிடவும்",
    loggingIn: "உள்நுழைகிறது...",
    login: "உள்நுழை",
    or: "அல்லது",
    google: "Google மூலம் தொடரவும்",
    newFarmer: "புதிய விவசாயியா?",
    create: "கணக்கை உருவாக்கவும்",
    error: "உள்நுழைவு தோல்வியடைந்தது. உங்கள் மின்னஞ்சல் மற்றும் கடவுச்சொல்லைச் சரிபார்க்கவும்."
  },
  hi: {
    title: "किसान लॉगिन",
    welcome: "स्मार्ट फार्मिंग असिस्टेंट में आपका फिर से स्वागत है",
    email: "ईमेल पता",
    emailPlaceholder: "अपना ईमेल दर्ज करें",
    password: "पासवर्ड",
    passwordPlaceholder: "अपना पासवर्ड दर्ज करें",
    loggingIn: "लॉगिन हो रहा है...",
    login: "लॉगिन",
    or: "या",
    google: "Google के साथ जारी रखें",
    newFarmer: "नए किसान हैं?",
    create: "खाता बनाएँ",
    error: "लॉगिन विफल हुआ। कृपया अपना ईमेल और पासवर्ड जाँचें।"
  },
  kn: {
    title: "ರೈತರ ಲಾಗಿನ್",
    welcome: "ಸ್ಮಾರ್ಟ್ ಫಾರ್ಮಿಂಗ್ ಸಹಾಯಕಕ್ಕೆ ಮತ್ತೆ ಸ್ವಾಗತ",
    email: "ಇಮೇಲ್ ವಿಳಾಸ",
    emailPlaceholder: "ನಿಮ್ಮ ಇಮೇಲ್ ನಮೂದಿಸಿ",
    password: "ಪಾಸ್‌ವರ್ಡ್",
    passwordPlaceholder: "ನಿಮ್ಮ ಪಾಸ್‌ವರ್ಡ್ ನಮೂದಿಸಿ",
    loggingIn: "ಲಾಗಿನ್ ಆಗುತ್ತಿದೆ...",
    login: "ಲಾಗಿನ್",
    or: "ಅಥವಾ",
    google: "Google ಮೂಲಕ ಮುಂದುವರಿಸಿ",
    newFarmer: "ಹೊಸ ರೈತರೇ?",
    create: "ಖಾತೆ ರಚಿಸಿ",
    error: "ಲಾಗಿನ್ ವಿಫಲವಾಗಿದೆ. ದಯವಿಟ್ಟು ನಿಮ್ಮ ಇಮೇಲ್ ಮತ್ತು ಪಾಸ್‌ವರ್ಡ್ ಪರಿಶೀಲಿಸಿ."
  }
};

export default function LoginPage() {
  const router = useRouter();
  const { language } = useLanguage();
  const copy = loginTranslations[language] || loginTranslations.en;

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleLogin(e) {
    e.preventDefault();
    setError("");

    try {
      setLoading(true);
      await signInWithEmailAndPassword(auth, email, password);
      router.push("/dashboard");
    } catch (err) {
      setError(copy.error);
    } finally {
      setLoading(false);
    }
  }

  async function handleGoogleLogin() {
    setError("");

    try {
      setLoading(true);
      await signInWithPopup(auth, googleProvider);
      router.push("/dashboard");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className={styles.authPage}>
      <section className={styles.brandPanel}>
        <Link href="/" className={styles.brand}>
          <span className={styles.brandIcon}>🌾</span>
          <span>Smart Farming Assistant</span>
        </Link>

        <div className={styles.brandContent}>
          <span className={styles.brandEyebrow}>🌿 SMART FARMING</span>
          <h2 className={styles.brandHeading}>{copy.welcome}</h2>
          <div className={styles.farmArt} aria-hidden="true">🌱</div>
        </div>

        <p className={styles.brandFooter}>
          AI-powered multilingual agricultural guidance
        </p>
      </section>

      <section className={styles.formPanel}>
        <div className={styles.formContent}>
          <div className={styles.languageRow}>
            <LanguageSelector />
          </div>

          <h1 className={styles.formTitle}>{copy.title}</h1>

          <form className={styles.authForm} onSubmit={handleLogin}>

            <label className={styles.fieldLabel} htmlFor="login-email">{copy.email}</label>
            <input
              id="login-email"
              className={styles.fieldInput}
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder={copy.emailPlaceholder}
              autoComplete="email"
              required
            />

            <label className={styles.fieldLabel} htmlFor="login-password">{copy.password}</label>
            <input
              id="login-password"
              className={styles.fieldInput}
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder={copy.passwordPlaceholder}
              autoComplete="current-password"
              required
            />

            {error && (
              <p className={styles.errorMessage} role="alert">
                {error}
              </p>
            )}

            <button
              type="submit"
              disabled={loading}
              className={styles.primaryButton}
            >
              {loading ? copy.loggingIn : copy.login}
            </button>
          </form>

          <div className={styles.dividerText}>{copy.or}</div>

          <button
            type="button"
            onClick={handleGoogleLogin}
            disabled={loading}
            className={styles.googleButton}
          >
            {copy.google}
          </button>

        <p className={styles.switchText}>
          {copy.newFarmer}{" "}
          <Link href="/register" className={styles.switchLink}>
            {copy.create}
          </Link>
        </p>
        </div>
      </section>
    </main>
  );

}