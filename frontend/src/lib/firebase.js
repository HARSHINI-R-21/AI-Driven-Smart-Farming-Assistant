
import { initializeApp, getApps } from "firebase/app";
import {
  getAuth,
  GoogleAuthProvider
} from "firebase/auth";

const firebaseConfig = {
  apiKey: "AIzaSyDqvMBcrFmJYJzZwFY7RoTJ6DP7XdbwFnw",
  authDomain: "smart-farming-assistant-60219.firebaseapp.com",
  projectId: "smart-farming-assistant-60219",
  storageBucket: "smart-farming-assistant-60219.firebasestorage.app",
  messagingSenderId: "694552538502",
  appId: "1:694552538502:web:3b062f4d6a6ffece8a1007",
  measurementId: "G-115FD2G5QE"
};

const app = getApps().length === 0
  ? initializeApp(firebaseConfig)
  : getApps()[0];

export const auth = getAuth(app);

export const googleProvider = new GoogleAuthProvider();
