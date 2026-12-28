"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import {
  createUserWithEmailAndPassword,
  updateProfile,
  signInWithPopup
} from "firebase/auth";
import { auth, googleProvider } from "@/lib/firebase";
import { useLanguage, LanguageSelector } from "@/components/LanguageProvider";
import styles from "../auth.module.css";

const registerTranslations = {
  en: {
    title: "Create Farmer Account",
    welcome: "Join Smart Farming Assistant",
    name: "Full Name",
    namePlaceholder: "Enter your full name",
    email: "Email Address",
    emailPlaceholder: "Enter your email",
    password: "Password",
    passwordPlaceholder: "At least 6 characters",
    confirm: "Confirm Password",
    confirmPlaceholder: "Re-enter your password",
    creating: "Creating Account...",
    create: "Create Account",
    or: "OR",
    google: "Continue with Google",
    existing: "Already have an account?",
    login: "Login",
    mismatch: "Passwords do not match.",
    shortPassword: "Password must contain at least 6 characters."
  },
  ta: {
    title: "விவசாயி கணக்கை உருவாக்கவும்",
    welcome: "ஸ்மார்ட் விவசாய உதவியாளருடன் இணையுங்கள்",
    name: "முழுப் பெயர்",
    namePlaceholder: "உங்கள் முழுப் பெயரை உள்ளிடவும்",
    email: "மின்னஞ்சல் முகவரி",
    emailPlaceholder: "உங்கள் மின்னஞ்சலை உள்ளிடவும்",
    password: "கடவுச்சொல்",
    passwordPlaceholder: "குறைந்தது 6 எழுத்துகள்",
    confirm: "கடவுச்சொல்லை உறுதிப்படுத்தவும்",
    confirmPlaceholder: "கடவுச்சொல்லை மீண்டும் உள்ளிடவும்",
    creating: "கணக்கு உருவாக்கப்படுகிறது...",
    create: "கணக்கை உருவாக்கவும்",
    or: "அல்லது",
    google: "Google மூலம் தொடரவும்",
    existing: "ஏற்கனவே கணக்கு உள்ளதா?",
    login: "உள்நுழை",
    mismatch: "கடவுச்சொற்கள் பொருந்தவில்லை.",
    shortPassword: "கடவுச்சொல்லில் குறைந்தது 6 எழுத்துகள் இருக்க வேண்டும்."
  },
  hi: {
    title: "किसान खाता बनाएँ",
    welcome: "स्मार्ट फार्मिंग असिस्टेंट से जुड़ें",
    name: "पूरा नाम",
    namePlaceholder: "अपना पूरा नाम दर्ज करें",
    email: "ईमेल पता",
    emailPlaceholder: "अपना ईमेल दर्ज करें",
    password: "पासवर्ड",
    passwordPlaceholder: "कम से कम 6 अक्षर",
    confirm: "पासवर्ड की पुष्टि करें",
    confirmPlaceholder: "अपना पासवर्ड फिर से दर्ज करें",
    creating: "खाता बनाया जा रहा है...",
    create: "खाता बनाएँ",
    or: "या",
    google: "Google के साथ जारी रखें",
    existing: "क्या आपका पहले से खाता है?",
    login: "लॉगिन",
    mismatch: "पासवर्ड मेल नहीं खाते।",
    shortPassword: "पासवर्ड में कम से कम 6 अक्षर होने चाहिए।"
  },
  kn: {
    title: "ರೈತರ ಖಾತೆಯನ್ನು ರಚಿಸಿ",
    welcome: "ಸ್ಮಾರ್ಟ್ ಫಾರ್ಮಿಂಗ್ ಸಹಾಯಕಕ್ಕೆ ಸೇರಿ",
    name: "ಪೂರ್ಣ ಹೆಸರು",
    namePlaceholder: "ನಿಮ್ಮ ಪೂರ್ಣ ಹೆಸರನ್ನು ನಮೂದಿಸಿ",
    email: "ಇಮೇಲ್ ವಿಳಾಸ",
    emailPlaceholder: "ನಿಮ್ಮ ಇಮೇಲ್ ನಮೂದಿಸಿ",
    password: "ಪಾಸ್‌ವರ್ಡ್",
    passwordPlaceholder: "ಕನಿಷ್ಠ 6 ಅಕ್ಷರಗಳು",
    confirm: "ಪಾಸ್‌ವರ್ಡ್ ದೃಢೀಕರಿಸಿ",
    confirmPlaceholder: "ನಿಮ್ಮ ಪಾಸ್‌ವರ್ಡ್ ಅನ್ನು ಮತ್ತೆ ನಮೂದಿಸಿ",
    creating: "ಖಾತೆ ರಚಿಸಲಾಗುತ್ತಿದೆ...",
    create: "ಖಾತೆ ರಚಿಸಿ",
    or: "ಅಥವಾ",
    google: "Google ಮೂಲಕ ಮುಂದುವರಿಸಿ",
    existing: "ಈಗಾಗಲೇ ಖಾತೆ ಇದೆಯೇ?",
    login: "ಲಾಗಿನ್",
    mismatch: "ಪಾಸ್‌ವರ್ಡ್‌ಗಳು ಹೊಂದಿಕೆಯಾಗುತ್ತಿಲ್ಲ.",
    shortPassword: "ಪಾಸ್‌ವರ್ಡ್ ಕನಿಷ್ಠ 6 ಅಕ್ಷರಗಳನ್ನು ಹೊಂದಿರಬೇಕು."
  }
};

export default function RegisterPage() {
  const router = useRouter();
  const { language } = useLanguage();
  const copy = registerTranslations[language] || registerTranslations.en;

  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleRegister(e) {
    e.preventDefault();
    setError("");

    if (password !== confirmPassword) {
      setError(copy.mismatch);
      return;
    }

    if (password.length < 6) {
      setError(copy.shortPassword);
      return;
    }

    try {
      setLoading(true);

      const result = await createUserWithEmailAndPassword(
        auth,
        email,
        password
      );

      await updateProfile(result.user, {
        displayName: name
      });

      router.push("/");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleGoogleRegister() {
    setError("");

    try {
      setLoading(true);
      await signInWithPopup(auth, googleProvider);
      router.push("/");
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

          <form className={styles.authForm} onSubmit={handleRegister}>

            <label className={styles.fieldLabel} htmlFor="register-name">{copy.name}</label>
            <input
              id="register-name"
              className={styles.fieldInput}
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder={copy.namePlaceholder}
              autoComplete="name"
              required
            />

            <label className={styles.fieldLabel} htmlFor="register-email">{copy.email}</label>
            <input
              id="register-email"
              className={styles.fieldInput}
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder={copy.emailPlaceholder}
              autoComplete="email"
              required
            />

            <label className={styles.fieldLabel} htmlFor="register-password">{copy.password}</label>
            <input
              id="register-password"
              className={styles.fieldInput}
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder={copy.passwordPlaceholder}
              autoComplete="new-password"
              required
            />

            <label className={styles.fieldLabel} htmlFor="register-confirm">{copy.confirm}</label>
            <input
              id="register-confirm"
              className={styles.fieldInput}
              type="password"
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
              placeholder={copy.confirmPlaceholder}
              autoComplete="new-password"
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
              {loading ? copy.creating : copy.create}
            </button>
          </form>

          <div className={styles.dividerText}>{copy.or}</div>

          <button
            type="button"
            onClick={handleGoogleRegister}
            disabled={loading}
            className={styles.googleButton}
          >
            {copy.google}
          </button>

        <p className={styles.switchText}>
          {copy.existing}{" "}
          <Link href="/login" className={styles.switchLink}>
            {copy.login}
          </Link>
        </p>
        </div>
      </section>
    </main>
  );

}