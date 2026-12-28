
"use client";

import { useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { onAuthStateChanged, signOut } from "firebase/auth";
import { auth } from "@/lib/firebase";
import ReactMarkdown from "react-markdown";
import { useLanguage, LanguageSelector } from "@/components/LanguageProvider";

const languages = [
  { code: "en", name: "English" },
  { code: "ta", name: "தமிழ்" },
  { code: "hi", name: "हिन्दी" },
  { code: "kn", name: "ಕನ್ನಡ" },
];

const schemeMessages = {
  en: {
    title: "Government Schemes",
    loading: "Checking government scheme information...",
    pending: "Government scheme information is currently under verification. Please check again later.",
    error: "Unable to load government scheme information. Please try again.",
    available: "Verified government schemes are available.",
    button: "Check Scheme Status",
  },
  ta: {
    title: "அரசுத் திட்டங்கள்",
    loading: "அரசுத் திட்டத் தகவல்களைச் சரிபார்க்கிறது...",
    pending: "அரசுத் திட்டத் தகவல்கள் தற்போது சரிபார்க்கப்பட்டு வருகின்றன. பின்னர் மீண்டும் பார்க்கவும்.",
    error: "அரசுத் திட்டத் தகவல்களைப் பெற முடியவில்லை. மீண்டும் முயற்சிக்கவும்.",
    available: "சரிபார்க்கப்பட்ட அரசுத் திட்டங்கள் உள்ளன.",
    button: "திட்ட நிலையைப் பார்க்கவும்",
  },
  hi: {
    title: "सरकारी योजनाएँ",
    loading: "सरकारी योजनाओं की जानकारी जाँची जा रही है...",
    pending: "सरकारी योजनाओं की जानकारी अभी सत्यापन के अधीन है। कृपया बाद में फिर देखें।",
    error: "सरकारी योजनाओं की जानकारी लोड नहीं हो सकी। कृपया फिर प्रयास करें।",
    available: "सत्यापित सरकारी योजनाएँ उपलब्ध हैं।",
    button: "योजना की स्थिति देखें",
  },
  kn: {
    title: "ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು",
    loading: "ಸರ್ಕಾರಿ ಯೋಜನೆಗಳ ಮಾಹಿತಿಯನ್ನು ಪರಿಶೀಲಿಸಲಾಗುತ್ತಿದೆ...",
    pending: "ಸರ್ಕಾರಿ ಯೋಜನೆಗಳ ಮಾಹಿತಿಯನ್ನು ಪ್ರಸ್ತುತ ಪರಿಶೀಲಿಸಲಾಗುತ್ತಿದೆ. ದಯವಿಟ್ಟು ನಂತರ ಮತ್ತೆ ಪರಿಶೀಲಿಸಿ.",
    error: "ಸರ್ಕಾರಿ ಯೋಜನೆಗಳ ಮಾಹಿತಿಯನ್ನು ಲೋಡ್ ಮಾಡಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ. ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.",
    available: "ಪರಿಶೀಲಿಸಲಾದ ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು ಲಭ್ಯವಿವೆ.",
    button: "ಯೋಜನೆಯ ಸ್ಥಿತಿ ಪರಿಶೀಲಿಸಿ",
  },
};

const guidanceTranslations = {
  en: {
    eyebrow: "AGRICULTURAL KNOWLEDGE",
    heading: "Explore Farming Guidance",
    description: "Find support for your everyday farming needs.",
    workspace: "YOUR WORKSPACE",
    historyDescription: "Revisit your previous farming questions and answers.",
    question: "Question",
    features: [
      { title: "Crop Guidance", description: "Get advice about crop cultivation and management." },
      { title: "Soil Health", description: "Learn about soil fertility and nutrient management." },
      { title: "Pest & Disease", description: "Understand crop pests and disease management." },
      { title: "Government Schemes", description: "Explore agricultural schemes and farmer support." }
    ]
  },
  ta: {
    eyebrow: "வேளாண் அறிவு",
    heading: "வேளாண் வழிகாட்டுதலை ஆராயுங்கள்",
    description: "உங்கள் அன்றாட விவசாயத் தேவைகளுக்கான உதவியைப் பெறுங்கள்.",
    workspace: "உங்கள் பணியிடம்",
    historyDescription: "முந்தைய விவசாயக் கேள்விகள் மற்றும் பதில்களை மீண்டும் பார்க்கவும்.",
    question: "கேள்வி",
    features: [
      { title: "பயிர் வழிகாட்டுதல்", description: "பயிர் சாகுபடி மற்றும் மேலாண்மை குறித்த ஆலோசனைகளைப் பெறுங்கள்." },
      { title: "மண் ஆரோக்கியம்", description: "மண் வளம் மற்றும் ஊட்டச்சத்து மேலாண்மை பற்றி அறியுங்கள்." },
      { title: "பூச்சி மற்றும் நோய்", description: "பயிர் பூச்சிகள் மற்றும் நோய் மேலாண்மை பற்றி அறியுங்கள்." },
      { title: "அரசுத் திட்டங்கள்", description: "வேளாண் திட்டங்கள் மற்றும் விவசாயிகளுக்கான உதவிகளை அறியுங்கள்." }
    ]
  },
  hi: {
    eyebrow: "कृषि ज्ञान",
    heading: "कृषि मार्गदर्शन देखें",
    description: "खेती की रोज़मर्रा की ज़रूरतों के लिए सहायता प्राप्त करें।",
    workspace: "आपका कार्यक्षेत्र",
    historyDescription: "अपने पिछले कृषि प्रश्नों और उत्तरों को फिर से देखें।",
    question: "प्रश्न",
    features: [
      { title: "फसल मार्गदर्शन", description: "फसल की खेती और प्रबंधन के बारे में सलाह प्राप्त करें।" },
      { title: "मिट्टी का स्वास्थ्य", description: "मिट्टी की उर्वरता और पोषक तत्वों के प्रबंधन के बारे में जानें।" },
      { title: "कीट और रोग", description: "फसल के कीटों और रोग प्रबंधन को समझें।" },
      { title: "सरकारी योजनाएँ", description: "कृषि योजनाओं और किसानों के लिए उपलब्ध सहायता के बारे में जानें।" }
    ]
  },
  kn: {
    eyebrow: "ಕೃಷಿ ಜ್ಞಾನ",
    heading: "ಕೃಷಿ ಮಾರ್ಗದರ್ಶನವನ್ನು ಅನ್ವೇಷಿಸಿ",
    description: "ನಿಮ್ಮ ದೈನಂದಿನ ಕೃಷಿ ಅಗತ್ಯಗಳಿಗೆ ಸಹಾಯ ಪಡೆಯಿರಿ.",
    workspace: "ನಿಮ್ಮ ಕಾರ್ಯಸ್ಥಳ",
    historyDescription: "ನಿಮ್ಮ ಹಿಂದಿನ ಕೃಷಿ ಪ್ರಶ್ನೆಗಳು ಮತ್ತು ಉತ್ತರಗಳನ್ನು ಮತ್ತೆ ನೋಡಿ.",
    question: "ಪ್ರಶ್ನೆ",
    features: [
      { title: "ಬೆಳೆ ಮಾರ್ಗದರ್ಶನ", description: "ಬೆಳೆ ಕೃಷಿ ಮತ್ತು ನಿರ್ವಹಣೆಯ ಕುರಿತು ಸಲಹೆ ಪಡೆಯಿರಿ." },
      { title: "ಮಣ್ಣಿನ ಆರೋಗ್ಯ", description: "ಮಣ್ಣಿನ ಫಲವತ್ತತೆ ಮತ್ತು ಪೋಷಕಾಂಶ ನಿರ್ವಹಣೆಯ ಬಗ್ಗೆ ತಿಳಿಯಿರಿ." },
      { title: "ಕೀಟ ಮತ್ತು ರೋಗ", description: "ಬೆಳೆ ಕೀಟಗಳು ಮತ್ತು ರೋಗ ನಿರ್ವಹಣೆಯನ್ನು ಅರ್ಥಮಾಡಿಕೊಳ್ಳಿ." },
      { title: "ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು", description: "ಕೃಷಿ ಯೋಜನೆಗಳು ಮತ್ತು ರೈತರ ನೆರವಿನ ಬಗ್ಗೆ ತಿಳಿಯಿರಿ." }
    ]
  }
};

const statusTranslations = {
  en: {
    deleteConfirm: "Are you sure you want to delete all chat history?",
    logoutError: "Unable to log out. Please try again.",
    recordingComplete: "Recording completed!",
    recording: "Recording... Speak your question.",
    microphoneError: "Unable to access the microphone. Please allow microphone permission.",
    noAudio: "No audio recorded. Please record again.",
    transcribing: "Transcribing your voice...",
    voiceSuccess: "Voice transcribed successfully!",
    transcriptionError: "Unable to transcribe your recording.",
    noAnswer: "No answer available to read.",
    generatingAudio: "Generating audio...",
    speechSuccess: "Audio generated successfully!",
    speechError: "Unable to generate speech.",
    emptyQuestion: "Please enter your agricultural question.",
    shortQuestion: "Please enter a question with at least 5 characters.",
    loginRequired: "Please log in to continue.",
    connectionError: "Unable to connect to the farming assistant. Please check your internet connection and make sure the backend server is running.",
    answerSuccess: "Answer generated successfully!",
    answerError: "Something went wrong while preparing your answer. Please try again.",
    reviewNeedsReview: "⚠️ This answer needs review because supporting evidence may be insufficient.",
    reviewEvidenceAvailable: "✓ Retrieved evidence and source citations are available.",
    reviewDisclaimer: "This is an evidence check, not a guarantee of answer accuracy.",
    feedbackQuestion: "Was this answer helpful?",
feedbackHelpful: "Helpful",
feedbackNotHelpful: "Not helpful",
feedbackSuccess: "Thank you! Your feedback has been saved.",
feedbackSubmitting: "Submitting your feedback...",
feedbackError: "Unable to save feedback. Please try again.",
feedbackAlreadySubmitted: "You have already submitted feedback for this answer.",
    checkingLogin: "Checking your login..."
  },
  ta: {
    deleteConfirm: "அனைத்து உரையாடல் வரலாற்றையும் நீக்க விரும்புகிறீர்களா?",
    logoutError: "வெளியேற முடியவில்லை. மீண்டும் முயற்சிக்கவும்.",
    recordingComplete: "ஒலிப்பதிவு முடிந்தது!",
    recording: "ஒலிப்பதிவு நடைபெறுகிறது... உங்கள் கேள்வியைப் பேசுங்கள்.",
    microphoneError: "ஒலிவாங்கியை அணுக முடியவில்லை. ஒலிவாங்கி அனுமதியை வழங்கவும்.",
    noAudio: "ஒலி பதிவு செய்யப்படவில்லை. மீண்டும் பதிவு செய்யவும்.",
    transcribing: "உங்கள் குரல் உரையாக மாற்றப்படுகிறது...",
    voiceSuccess: "குரல் வெற்றிகரமாக உரையாக மாற்றப்பட்டது!",
    transcriptionError: "உங்கள் பதிவை உரையாக மாற்ற முடியவில்லை.",
    noAnswer: "வாசிப்பதற்கு பதில் எதுவும் இல்லை.",
    generatingAudio: "ஒலி உருவாக்கப்படுகிறது...",
    speechSuccess: "ஒலி வெற்றிகரமாக உருவாக்கப்பட்டது!",
    speechError: "ஒலியை உருவாக்க முடியவில்லை.",
    emptyQuestion: "உங்கள் விவசாயக் கேள்வியை உள்ளிடவும்.",
    shortQuestion: "குறைந்தது 5 எழுத்துகள் கொண்ட கேள்வியை உள்ளிடவும்.",
    loginRequired: "தொடர உள்நுழையவும்.",
    connectionError: "விவசாய உதவியாளரை இணைக்க முடியவில்லை. இணைய இணைப்பையும் பின்தள சேவையகத்தையும் சரிபார்க்கவும்.",
    answerSuccess: "பதில் வெற்றிகரமாக உருவாக்கப்பட்டது!",
    answerError: "பதிலைத் தயாரிக்கும்போது பிழை ஏற்பட்டது. மீண்டும் முயற்சிக்கவும்.",
    reviewNeedsReview: "⚠️ போதுமான ஆதாரங்கள் இல்லாமையால் இந்தப் பதிலைச் சரிபார்க்க வேண்டும்.",
    reviewEvidenceAvailable: "✓ பெறப்பட்ட ஆதாரங்களும் மூல மேற்கோள்களும் உள்ளன.",
    reviewDisclaimer: "இது ஆதாரச் சரிபார்ப்பு மட்டுமே; பதிலின் துல்லியத்திற்கான உத்தரவாதம் அல்ல.",
    feedbackQuestion: "இந்தப் பதில் பயனுள்ளதாக இருந்ததா?",
feedbackHelpful: "பயனுள்ளது",
feedbackNotHelpful: "பயனில்லை",
feedbackSuccess: "நன்றி! உங்கள் கருத்து சேமிக்கப்பட்டது.",
feedbackSubmitting: "உங்கள் கருத்து சமர்ப்பிக்கப்படுகிறது...",
feedbackError: "கருத்தைச் சேமிக்க முடியவில்லை. மீண்டும் முயற்சிக்கவும்.",
feedbackAlreadySubmitted: "இந்தப் பதிலுக்கு நீங்கள் ஏற்கனவே கருத்து அளித்துள்ளீர்கள்.",
    checkingLogin: "உங்கள் உள்நுழைவு சரிபார்க்கப்படுகிறது..."
  },
  hi: {
    deleteConfirm: "क्या आप चैट इतिहास हटाना चाहते हैं?",
    logoutError: "लॉग आउट नहीं हो सका। कृपया फिर प्रयास करें।",
    recordingComplete: "रिकॉर्डिंग पूरी हुई!",
    recording: "रिकॉर्डिंग हो रही है... अपना प्रश्न बोलें।",
    microphoneError: "माइक्रोफ़ोन उपलब्ध नहीं है। कृपया माइक्रोफ़ोन की अनुमति दें।",
    noAudio: "कोई ऑडियो रिकॉर्ड नहीं हुआ। कृपया फिर से रिकॉर्ड करें।",
    transcribing: "आपकी आवाज़ को टेक्स्ट में बदला जा रहा है...",
    voiceSuccess: "आवाज़ सफलतापूर्वक टेक्स्ट में बदल गई!",
    transcriptionError: "आपकी रिकॉर्डिंग को टेक्स्ट में नहीं बदला जा सका।",
    noAnswer: "पढ़ने के लिए कोई उत्तर उपलब्ध नहीं है।",
    generatingAudio: "ऑडियो तैयार हो रहा है...",
    speechSuccess: "ऑडियो सफलतापूर्वक तैयार हुआ!",
    speechError: "ऑडियो तैयार नहीं हो सका।",
    emptyQuestion: "कृपया अपना कृषि प्रश्न लिखें।",
    shortQuestion: "कृपया कम से कम 5 अक्षरों वाला प्रश्न लिखें।",
    loginRequired: "आगे बढ़ने के लिए लॉग इन करें।",
    connectionError: "कृषि सहायक से कनेक्ट नहीं हो सका। इंटरनेट कनेक्शन और बैकएंड सर्वर की जाँच करें।",
    answerSuccess: "उत्तर सफलतापूर्वक तैयार हुआ!",
    answerError: "उत्तर तैयार करते समय त्रुटि हुई। कृपया फिर प्रयास करें।",
    reviewNeedsReview: "⚠️ पर्याप्त सहायक प्रमाण न होने के कारण इस उत्तर की समीक्षा आवश्यक है।",
    reviewEvidenceAvailable: "✓ प्राप्त प्रमाण और स्रोत संदर्भ उपलब्ध हैं।",
    reviewDisclaimer: "यह केवल प्रमाण की जाँच है, उत्तर की सटीकता की गारंटी नहीं।",
    feedbackQuestion: "क्या यह उत्तर उपयोगी था?",
feedbackHelpful: "उपयोगी",
feedbackNotHelpful: "उपयोगी नहीं",
feedbackSuccess: "धन्यवाद! आपकी प्रतिक्रिया सहेज ली गई है।",
feedbackSubmitting: "आपकी प्रतिक्रिया भेजी जा रही है...",
feedbackError: "प्रतिक्रिया सहेजी नहीं जा सकी। कृपया फिर प्रयास करें।",
feedbackAlreadySubmitted: "आप इस उत्तर के लिए पहले ही प्रतिक्रिया दे चुके हैं।",
    checkingLogin: "आपका लॉगिन जाँचा जा रहा है..."
  },
  kn: {
    deleteConfirm: "ಎಲ್ಲಾ ಚಾಟ್ ಇತಿಹಾಸವನ್ನು ಅಳಿಸಲು ನೀವು ಖಚಿತವಾಗಿದ್ದೀರಾ?",
    logoutError: "ಲಾಗ್ ಔಟ್ ಮಾಡಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ. ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.",
    recordingComplete: "ರೆಕಾರ್ಡಿಂಗ್ ಪೂರ್ಣಗೊಂಡಿದೆ!",
    recording: "ರೆಕಾರ್ಡಿಂಗ್ ನಡೆಯುತ್ತಿದೆ... ನಿಮ್ಮ ಪ್ರಶ್ನೆಯನ್ನು ಮಾತನಾಡಿ.",
    microphoneError: "ಮೈಕ್ರೊಫೋನ್ ಅನ್ನು ಪ್ರವೇಶಿಸಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಅನುಮತಿ ನೀಡಿ.",
    noAudio: "ಯಾವುದೇ ಆಡಿಯೊ ರೆಕಾರ್ಡ್ ಆಗಿಲ್ಲ. ಮತ್ತೆ ರೆಕಾರ್ಡ್ ಮಾಡಿ.",
    transcribing: "ನಿಮ್ಮ ಧ್ವನಿಯನ್ನು ಪಠ್ಯಕ್ಕೆ ಪರಿವರ್ತಿಸಲಾಗುತ್ತಿದೆ...",
    voiceSuccess: "ಧ್ವನಿಯನ್ನು ಯಶಸ್ವಿಯಾಗಿ ಪಠ್ಯಕ್ಕೆ ಪರಿವರ್ತಿಸಲಾಗಿದೆ!",
    transcriptionError: "ನಿಮ್ಮ ರೆಕಾರ್ಡಿಂಗ್ ಅನ್ನು ಪಠ್ಯಕ್ಕೆ ಪರಿವರ್ತಿಸಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ.",
    noAnswer: "ಓದಲು ಯಾವುದೇ ಉತ್ತರ ಲಭ್ಯವಿಲ್ಲ.",
    generatingAudio: "ಆಡಿಯೊ ಸಿದ್ಧಪಡಿಸಲಾಗುತ್ತಿದೆ...",
    speechSuccess: "ಆಡಿಯೊ ಯಶಸ್ವಿಯಾಗಿ ಸಿದ್ಧವಾಗಿದೆ!",
    speechError: "ಆಡಿಯೊ ಸಿದ್ಧಪಡಿಸಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ.",
    emptyQuestion: "ದಯವಿಟ್ಟು ನಿಮ್ಮ ಕೃಷಿ ಪ್ರಶ್ನೆಯನ್ನು ನಮೂದಿಸಿ.",
    shortQuestion: "ಕನಿಷ್ಠ 5 ಅಕ್ಷರಗಳಿರುವ ಪ್ರಶ್ನೆಯನ್ನು ನಮೂದಿಸಿ.",
    loginRequired: "ಮುಂದುವರಿಯಲು ಲಾಗಿನ್ ಮಾಡಿ.",
    connectionError: "ಕೃಷಿ ಸಹಾಯಕನೊಂದಿಗೆ ಸಂಪರ್ಕಿಸಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ. ಇಂಟರ್ನೆಟ್ ಸಂಪರ್ಕ ಮತ್ತು ಬ್ಯಾಕೆಂಡ್ ಸರ್ವರ್ ಪರಿಶೀಲಿಸಿ.",
    answerSuccess: "ಉತ್ತರವನ್ನು ಯಶಸ್ವಿಯಾಗಿ ಸಿದ್ಧಪಡಿಸಲಾಗಿದೆ!",
    answerError: "ಉತ್ತರವನ್ನು ಸಿದ್ಧಪಡಿಸುವಾಗ ದೋಷ ಸಂಭವಿಸಿದೆ. ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.",
    reviewNeedsReview: "⚠️ ಸಾಕಷ್ಟು ಆಧಾರಗಳಿಲ್ಲದ ಕಾರಣ ಈ ಉತ್ತರವನ್ನು ಪರಿಶೀಲಿಸಬೇಕು.",
    reviewEvidenceAvailable: "✓ ಪಡೆದ ಆಧಾರಗಳು ಮತ್ತು ಮೂಲ ಉಲ್ಲೇಖಗಳು ಲಭ್ಯವಿವೆ.",
    reviewDisclaimer: "ಇದು ಆಧಾರಗಳ ಪರಿಶೀಲನೆ ಮಾತ್ರ; ಉತ್ತರದ ನಿಖರತೆಗೆ ಖಾತರಿಯಲ್ಲ.",
    feedbackQuestion: "ಈ ಉತ್ತರವು ಉಪಯುಕ್ತವಾಗಿದೆಯೇ?",
feedbackHelpful: "ಉಪಯುಕ್ತ",
feedbackNotHelpful: "ಉಪಯುಕ್ತವಲ್ಲ",
feedbackSuccess: "ಧನ್ಯವಾದಗಳು! ನಿಮ್ಮ ಪ್ರತಿಕ್ರಿಯೆಯನ್ನು ಉಳಿಸಲಾಗಿದೆ.",
feedbackSubmitting: "आपकी प्रतिक्रिया भेजी जा रही है...",
feedbackError: "ಪ್ರತಿಕ್ರಿಯೆಯನ್ನು ಉಳಿಸಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ. ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.",
feedbackAlreadySubmitted: "ಈ ಉತ್ತರಕ್ಕೆ ನೀವು ಈಗಾಗಲೇ ಪ್ರತಿಕ್ರಿಯೆ ಸಲ್ಲಿಸಿದ್ದೀರಿ.",
    checkingLogin: "ನಿಮ್ಮ ಲಾಗಿನ್ ಪರಿಶೀಲಿಸಲಾಗುತ್ತಿದೆ..."
  }
};

const features = [
  {
    icon: "🌾",
    title: "Crop Guidance",
    description: "Get advice about crop cultivation and management.",
  },
  {
    icon: "🌱",
    title: "Soil Health",
    description: "Learn about soil fertility and nutrient management.",
  },
  {
    icon: "🐛",
    title: "Pest & Disease",
    description: "Understand crop pests and disease management.",
  },
  {
    icon: "🏛️",
    title: "Government Schemes",
    description: "Explore agricultural schemes and farmer support.",
  },
];


export default function Home() {
  const router = useRouter();
  const { language, t } = useLanguage();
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

  const [question, setQuestion] = useState("");
  const [voiceLanguageHint, setVoiceLanguageHint] = useState(null);
  const [notice, setNotice] = useState("");
  const [isRecording, setIsRecording] = useState(false);
  const [recordingMessage, setRecordingMessage] = useState("");
  const [audioBlob, setAudioBlob] = useState(null);
  const [speechAudioUrl, setSpeechAudioUrl] = useState("");
  const [speechMessage, setSpeechMessage] = useState("");
  const [isSpeaking, setIsSpeaking] = useState(false);
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);

  const [answer, setAnswer] = useState("");
const [answerLanguage, setAnswerLanguage] = useState(language);
const [reviewStatus, setReviewStatus] = useState(null);
const [reviewReasons, setReviewReasons] = useState([]);

const [responseId, setResponseId] = useState(null);
const [feedbackStatus, setFeedbackStatus] = useState("");
const [feedbackSubmitted, setFeedbackSubmitted] = useState(false);
const [feedbackLoading, setFeedbackLoading] = useState(false);

const [citations, setCitations] = useState([]);
  const [chatHistory, setChatHistory] = useState([]);
  const [expandedChatId, setExpandedChatId] = useState(null);
  const [searchTerm, setSearchTerm] = useState("");
  const filteredChats = chatHistory.filter((chat) =>
  chat.question.toLowerCase().includes(searchTerm.toLowerCase())
);


  const deleteChat = (chatId) => {
  setChatHistory((previousHistory) =>
    previousHistory.filter((chat) => chat.id !== chatId)
  );
};

  const deleteAllChats = () => {
  if (window.confirm(statusTranslations[language].deleteConfirm)) {
    setChatHistory([]);
  }
};

  const loadGovernmentSchemes = async () => {
  if (!user) {
    setSchemeError(schemeMessages[language].error);
    return;
  }

  setSchemeLoading(true);
  setSchemeError("");

  try {
    const token = await user.getIdToken();

    const response = await fetch(
      `${process.env.NEXT_PUBLIC_API_URL}/schemes`,
      {
        method: "GET",
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );

    if (!response.ok) {
      throw new Error("Unable to load schemes.");
    }

    const data = await response.json();
    setSchemeData(data);

  } catch (error) {
    setSchemeError(schemeMessages[language].error);
  } finally {
    setSchemeLoading(false);
  }
};

  const isHistoryLoaded = useRef(false);

  const [isLoading, setIsLoading] = useState(false);
  const [schemeData, setSchemeData] = useState(null);
  const [schemeLoading, setSchemeLoading] = useState(false);
  const [schemeError, setSchemeError] = useState("");
  const [showSchemes, setShowSchemes] = useState(false);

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
        const parsedHistory = savedHistory ? JSON.parse(savedHistory) : [];

        setChatHistory(Array.isArray(parsedHistory) ? parsedHistory : []);
        isHistoryLoaded.current = true;
      } catch (error) {
        console.error("Unable to load this user's chat history:", error);
        setChatHistory([]);
        isHistoryLoaded.current = true;
      }
    });

    return () => unsubscribe();
  }, [router]);

  useEffect(() => {
    if (!user || !isHistoryLoaded.current) {
      return;
    }

    const historyKey = `chatHistory_${user.uid}`;
    localStorage.setItem(historyKey, JSON.stringify(chatHistory));
  }, [chatHistory, user]);

  async function handleLogout() {
    try {
      await signOut(auth);
      router.replace("/");
    } catch (error) {
      setNotice(statusTranslations[language].logoutError);
    }
  }


    const startRecording = async () => {
    try {
      setRecordingMessage("");
      setAudioBlob(null);

      const stream = await navigator.mediaDevices.getUserMedia({
        audio: true,
      });

      const mimeType = MediaRecorder.isTypeSupported(
        "audio/webm;codecs=opus"
      )
        ? "audio/webm;codecs=opus"
        : "audio/webm";

      const recorder = new MediaRecorder(stream, { mimeType });

      mediaRecorderRef.current = recorder;
      audioChunksRef.current = [];

      recorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };

      recorder.onstop = () => {
        const blob = new Blob(audioChunksRef.current, {
          type: recorder.mimeType || "audio/webm",
        });

        setAudioBlob(blob);
        setRecordingMessage(statusTranslations[language].recordingComplete);

        stream.getTracks().forEach((track) => track.stop());
        setIsRecording(false);
      };

      recorder.start();
      setIsRecording(true);
      setRecordingMessage(statusTranslations[language].recording);
    } catch (error) {
      console.error("Microphone Error:", error);
      setRecordingMessage(
        statusTranslations[language].microphoneError
      );
      setIsRecording(false);
    }
  };

    const stopRecording = () => {
    if (
      mediaRecorderRef.current &&
      mediaRecorderRef.current.state === "recording"
    ) {
      mediaRecorderRef.current.stop();
    }
  };

    const transcribeRecording = async () => {
    if (!audioBlob || audioBlob.size === 0) {
      setRecordingMessage(statusTranslations[language].noAudio);
      return;
    }

    try {
      setRecordingMessage(statusTranslations[language].transcribing);

      const formData = new FormData();
      formData.append("file", audioBlob, "recording.webm");

      const user = auth.currentUser;

if (!user) {
  throw new Error(statusTranslations[language].loginRequired);
}

const token = await user.getIdToken();

const response = await fetch(
  `${process.env.NEXT_PUBLIC_API_URL}/voice/transcribe`,
  {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
    },
    body: formData,
  }
);

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || statusTranslations[language].transcriptionError);
      }

      setQuestion(data.transcript);

      const detectedLanguages = {
        "en-IN": "en",
        "ta-IN": "ta",
        "hi-IN": "hi",
        "kn-IN": "kn",
      };

      setVoiceLanguageHint(
         detectedLanguages[data.language_code] || null
      );

      setRecordingMessage(statusTranslations[language].voiceSuccess);
    } catch (error) {
      console.error("Transcription Error:", error);
      setRecordingMessage(
        error.message || statusTranslations[language].transcriptionError
      );
    }
  };

    const generateSpeech = async () => {
    if (!answer) {
      setSpeechMessage(statusTranslations[language].noAnswer);
      return;
    }

    try {
      setIsSpeaking(true);
      setSpeechAudioUrl("");
      setSpeechMessage(statusTranslations[language].generatingAudio);

      const formData = new FormData();
      formData.append("text", answer);
      formData.append("language", answerLanguage);

      const user = auth.currentUser;

if (!user) {
  throw new Error(statusTranslations[language].loginRequired);
}

const token = await user.getIdToken();

const response = await fetch(
  `${process.env.NEXT_PUBLIC_API_URL}/voice/speak`,
  {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
    },
    body: formData,
  }
);

      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.detail || statusTranslations[language].speechError);
      }

      const audioData = await response.blob();
      const audioUrl = URL.createObjectURL(audioData);

      setSpeechAudioUrl(audioUrl);
      setSpeechMessage(statusTranslations[language].speechSuccess);
    } catch (error) {
      console.error("Speech Error:", error);
      setSpeechMessage(
        error.message || statusTranslations[language].speechError
      );
    } finally {
      setIsSpeaking(false);
    }
  };


async function handleSubmit(event) {
  event.preventDefault();

  if (!isOnline) {
    setNotice(
      "You are offline. Please reconnect to the internet before asking a new question."
    );
    return;
  }

  if (!question.trim()) {
    setNotice(statusTranslations[language].emptyQuestion);
    return;
  }

  if (question.trim().length < 5) {
    setNotice(statusTranslations[language].shortQuestion);
    return;
  }

    setIsLoading(true);
setNotice("");
setAnswer("");
setCitations([]);
setReviewStatus(null);
setReviewReasons([]);
    setAnswerLanguage(language);
    setSpeechAudioUrl("");
    setSpeechMessage("");

    try {
  const user = auth.currentUser;

  if (!user) {
    throw new Error(statusTranslations[language].loginRequired);
  }

  const token = await user.getIdToken();

  const response = await fetch(
    `${process.env.NEXT_PUBLIC_API_URL}/ask`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({
        question: question.trim(),
        language: language,
        language_hint: voiceLanguageHint,
      }),
    }
  );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || statusTranslations[language].answerError);
      }

      if (!data.success) {
        throw new Error(data.message || statusTranslations[language].answerError);
      }

       const cleanAnswer = data.answer
  .split(/Referenced Sources\s*&\s*Evidence:/i)[0]
  .replace(/\n\s*#{1,6}\s*$/, "")
  .trim();

const newResponseId = data.response_id;

if (!newResponseId) {
  throw new Error("Response ID is missing from the server response.");
}

setResponseId(newResponseId);
setFeedbackSubmitted(false);
setFeedbackStatus("");

setAnswer(cleanAnswer);
setCitations(data.citations || []);
setReviewStatus(data.review_status || "needs_review");
setReviewReasons(data.review_reasons || []);
setAnswerLanguage(data.language || language);setNotice(statusTranslations[language].answerSuccess);

setChatHistory((previousHistory) => [
  {
    id: Date.now(),
    responseId: newResponseId,
    question: question.trim(),
    answer: cleanAnswer,
    language: data.language || language,
    date: new Date().toLocaleString(),
    citations: data.citations || [],
  },
  ...previousHistory,
]);

      } catch (error) {
      console.error("API Error:", error);

      if (error instanceof TypeError) {
        setNotice(
          statusTranslations[language].connectionError
        );
      } else {
        setNotice(
          error.message ||
          statusTranslations[language].answerError
        );
      }
    } finally {
      setIsLoading(false);
    }
  }

      async function submitFeedback(rating) {
    if (!responseId || feedbackSubmitted || feedbackLoading) {
      return;
    }

    setFeedbackLoading(true);
    setFeedbackStatus("");

    try {
      const currentUser = auth.currentUser;

      if (!currentUser) {
        throw new Error(statusTranslations[language].loginRequired);
      }

      const token = await currentUser.getIdToken();

      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL}/feedback`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({
            response_id: responseId,
            rating: rating,
          }),
        }
      );

      const data = await response.json();

      if (response.status === 409) {
        setFeedbackSubmitted(true);
        setFeedbackStatus(
          statusTranslations[language].feedbackAlreadySubmitted
        );
        return;
      }

      if (!response.ok) {
        throw new Error(
          data.detail || statusTranslations[language].feedbackError
        );
      }

      setFeedbackSubmitted(true);
      setFeedbackStatus(statusTranslations[language].feedbackSuccess);

    } catch (error) {
      console.error("Feedback submission error:", error);
      setFeedbackStatus(
        error.message || statusTranslations[language].feedbackError
      );
    } finally {
      setFeedbackLoading(false);
    }
  }

    if (authLoading) {
    return (
      <div style={{
        minHeight: "100vh",
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        fontSize: "18px"
      }}>
        {statusTranslations[language].checkingLogin}
      </div>
    );
  }

  if (!user) {
    return null;
  }

  return (
    <main className="dashboard">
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
    ⚠️ You are offline. Your saved chat history is available, but new AI questions require an internet connection.
  </div>
)}
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-icon">🌿</span>
          <div>
            <h2>Smart Farming</h2>
            <p>AI FARM ASSISTANT</p>
          </div>
        </div>

        <nav className="navigation">
          <a href="#home" className="nav-link active">🏠 {t("dashboard")}</a>
          <a href="#assistant" className="nav-link">💬 {t("navAssistant")}</a>
          <a href="#guidance" className="nav-link">🌾 {t("navGuidance")}</a>

<a
  href="/dashboard/history"
  className="nav-link"
>
  📚 {t("chatHistory")}
</a>

        </nav>

        <div className="sidebar-bottom">
          <div className="help-card">
            <span>🌱</span>
            <h3>{t("growSmarter")}</h3>
            <p>{t("companionHelp")}</p>
          </div>
          <p className="sidebar-footer">Smart Farming Assistant © 2026</p>
        </div>
      </aside>

      <section className="main-content" id="home">
        <header className="topbar">
          <div>
            <p className="breadcrumb">{t("breadcrumb")}</p>
            <h2>{t("dashboardTitle")}</h2>
          </div>

          <div className="language-control">
            <LanguageSelector />
          </div>
            <div style={{
            display: "flex",
            alignItems: "center",
            gap: "12px"
          }}>
            <span style={{ color: "#333", fontSize: "14px" }}>
              {user.displayName || user.email}
            </span>

            <button
              type="button"
              onClick={handleLogout}
              style={{
                padding: "10px 14px",
                background: "#237a36",
                color: "white",
                border: "none",
                borderRadius: "7px",
                cursor: "pointer"
              }}
            >
              {t("logout")}
            </button>
          </div>
        </header>

        <section className="welcome-banner">
          <div className="welcome-text">
            <span className="eyebrow">{t("digitalCompanion")}</span>
            <h1>{t("welcomeTitle")}</h1>
            <p>{t("bannerDescription")}</p>
            <a href="#assistant" className="primary-link">
              {t("askQuestionLink")}
            </a>
          </div>
          <div className="welcome-art">🌳</div>
        </section>

        <section className="assistant-section" id="assistant">
          <div className="section-heading">
            <div>
              <span className="eyebrow">{t("aiPoweredSupport")}</span>
              <h2>{t("askAssistant")}</h2>
              <p>{t("preferredLanguageInstruction")}</p>
            </div>
            <span className="status-pill">● {t("assistantReady")}</span>
          </div>

          <form className="question-box" onSubmit={handleSubmit}>
            <textarea
              value={question}
        maxLength={500}
              onChange={(event) => {
                setQuestion(event.target.value);
                setVoiceLanguageHint(null);
                setNotice("");
              }}
              placeholder={t("askPlaceholder")}
              rows={3}
              aria-label={t("questionAria")}
            />
      <p style={{
  textAlign: "right",
  fontSize: "12px",
  color: "#666",
  marginTop: "5px"
}}>
  {question.length}/500 {t("characterCount")}
</p>
            <div className="question-actions">
              <span className="input-language">
                {t("responseLanguage")}:{" "}
                {languages.find((item) => item.code === language)?.name}
              </span>
              <div className="action-buttons">
                <button
  type="button"
  className="mic-button"
  onClick={isRecording ? stopRecording : startRecording}
>
  {isRecording ? `⏹ ${t("stopRecording")}` : `🎙 ${t("startRecording")}`}
</button>

{audioBlob && !isRecording && (
  <button
    type="button"
    className="mic-button"
    onClick={transcribeRecording}
  >
    {t("transcribeVoice")}
  </button>
)}
                <button
    type="submit"
        className="send-button"
    disabled={isLoading}
       >
      {isLoading ? `🌾 ${t("preparingGuidance")}` : t("askButton")}
    </button>
              </div>
            </div>
          </form>

          {notice && <p className="notice-message">{notice}</p>}
    {recordingMessage && (
  <p style={{
    marginTop: "10px",
    color: "#237a36",
    fontSize: "14px",
    fontWeight: "500"
  }}>
    🎙 {recordingMessage}
  </p>
)}
    {isLoading && (
  <p style={{
    marginTop: "12px",
    color: "#47734d",
    fontSize: "14px",
    fontWeight: "500"
  }}>
    {t("waitRetrieval")}
  </p>
)}

          {answer && (
            <div style={{
              marginTop: "20px",
              padding: "20px",
              background: "#f4f9f2",
              borderRadius: "10px",
              color: "#263b2b"
            }}>
              <h3>🌾 {t("assistantAnswer")}</h3>

              <div style={{
    lineHeight: "1.8",
    marginTop: "12px"
    }}>
      <ReactMarkdown>
  {answer}
</ReactMarkdown>

{reviewStatus && (
  <div
    role="status"
    style={{
      marginTop: "16px",
      padding: "12px 14px",
      borderRadius: "8px",
      backgroundColor:
        reviewStatus === "needs_review" ? "#fff3cd" : "#e8f5e9",
      color:
        reviewStatus === "needs_review" ? "#856404" : "#1b5e20",
      fontWeight: "600",
    }}
  >
    <p>
      {reviewStatus === "needs_review"
        ? statusTranslations[language].reviewNeedsReview
        : statusTranslations[language].reviewEvidenceAvailable}
    </p>

    <p style={{ fontSize: "13px", fontWeight: "400", marginTop: "8px" }}>
      {statusTranslations[language].reviewDisclaimer}
    </p>
  </div>
)}

<div style={{ marginTop: "15px" }}>
  <button
    type="button"
    className="mic-button"
    onClick={generateSpeech}
    disabled={isSpeaking}
  >
    {isSpeaking ? t("generatingAudio") : `🔊 ${t("listenAnswer")}`}
  </button>

  {speechMessage && (
    <p style={{ marginTop: "10px", fontSize: "14px" }}>
      {speechMessage}
    </p>
  )}

  {speechAudioUrl && (
    <audio
      controls
      src={speechAudioUrl}
      style={{ marginTop: "10px", width: "100%" }}
    />
  )}
</div>
<div style={{ marginTop: "20px" }}>
  <p style={{ fontWeight: "600", marginBottom: "10px" }}>
    {statusTranslations[language].feedbackQuestion}
  </p>

  <div style={{ display: "flex", gap: "10px", flexWrap: "wrap" }}>
    <button
      type="button"
      className="mic-button"
      onClick={() => submitFeedback("helpful")}
      disabled={feedbackLoading || feedbackSubmitted}
    >
      👍 {statusTranslations[language].feedbackHelpful}
    </button>

    <button
      type="button"
      className="mic-button"
      onClick={() => submitFeedback("not_helpful")}
      disabled={feedbackLoading || feedbackSubmitted}
    >
      👎 {statusTranslations[language].feedbackNotHelpful}
    </button>
  </div>

  {feedbackLoading && (
  <p style={{ marginTop: "10px" }}>
    {statusTranslations[language].feedbackSubmitting}
  </p>
)}

  {feedbackStatus && (
    <p role="status" style={{ marginTop: "10px", fontSize: "14px" }}>
      {feedbackStatus}
    </p>
  )}
</div>
    </div>

              {citations.length > 0 && (
                <div style={{ marginTop: "20px" }}>
                  <h4>📚 {t("sources")}</h4>

                  <ul style={{ paddingLeft: "22px" }}>
                    {citations.map((citation) => (
                      <li key={citation.chunk_id} style={{
                        marginTop: "8px"
                      }}>
                        <strong>{citation.chunk_id}</strong>
                        {" — "}
                        {citation.source}
                        {" (Page "}
                        {citation.source_pdf_page}
                        {")"}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}

        </section>

        <section className="guidance-section" id="guidance">
          <div className="section-heading">
            <div>
              <span className="eyebrow">{guidanceTranslations[language].eyebrow}</span>
              <h2>{guidanceTranslations[language].heading}</h2>
              <p>{guidanceTranslations[language].description}</p>
            </div>
          </div>

          <div className="feature-grid">
  {features.map((feature, index) => (
    <article
      className="feature-card"
      key={feature.title}
      onClick={() => {
        if (feature.title === "Government Schemes") {
          setShowSchemes((previous) => !previous);

          if (!showSchemes) {
            loadGovernmentSchemes();
          }
        }
      }}
      style={{
        cursor:
          feature.title === "Government Schemes"
            ? "pointer"
            : "default",
      }}
    >
      <span className="feature-icon">{feature.icon}</span>
      <h3>{guidanceTranslations[language].features[index].title}</h3>
      <p>{guidanceTranslations[language].features[index].description}</p>
    </article>
  ))}
          </div>

          {showSchemes && (
            <div
              className="scheme-panel"
              style={{
                marginTop: "24px",
                padding: "24px",
                background: "#ffffff",
                border: "1px solid #d7e5d5",
                borderRadius: "14px",
                boxShadow: "0 4px 14px rgba(0,0,0,0.05)",
              }}
            >
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  gap: "12px",
                  flexWrap: "wrap",
                }}
              >
                <h3>{schemeMessages[language].title}</h3>

                <button onClick={() => setShowSchemes(false)}>
                  {t("close")}
                </button>
              </div>

              {schemeLoading && (
                <p>{schemeMessages[language].loading}</p>
              )}

              {schemeError && (
                <p role="alert">{schemeError}</p>
              )}

              {!schemeLoading && !schemeError && schemeData && (
                <>
                  {schemeData.status === "verification_pending" ? (
                    <p>{schemeMessages[language].pending}</p>
                  ) : (
                    <p>{schemeMessages[language].available}</p>
                  )}

                  {Array.isArray(schemeData.schemes) &&
                    schemeData.schemes.map((scheme) => (
                      <article key={scheme.scheme_id}>
                        <h4>{scheme.scheme_name}</h4>
                        {scheme.objective && <p>{scheme.objective}</p>}
                      </article>
                    ))}
                </>
              )}

              <button
                onClick={loadGovernmentSchemes}
                disabled={schemeLoading}
              >
                {schemeMessages[language].button}
              </button>
            </div>
          )}
        </section>




        <footer className="main-footer">
          AI-Driven Smart Farming Assistant · {t("footer")}
        </footer>
      </section>
    </main>
  );
}
