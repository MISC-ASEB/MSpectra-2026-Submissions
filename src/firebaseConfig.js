import { initializeApp } from "firebase/app";
import { getAuth, GoogleAuthProvider, PhoneAuthProvider } from "firebase/auth";

const firebaseConfig = {
  apiKey: "AIzaSyCTh-4Bx8gGxMyM7WQbyTq540ZeD3VeQ34",
  authDomain: "bvrresume-4a9d4.firebaseapp.com",
  databaseURL: "https://bvrresume-4a9d4-default-rtdb.firebaseio.com",
  projectId: "bvrresume-4a9d4",
  storageBucket: "bvrresume-4a9d4.firebasestorage.app",
  messagingSenderId: "194909453411",
  appId: "1:194909453411:web:4689565dd9188b0cd84c56",
  measurementId: "G-RTJP4E68RK"
};

const app = initializeApp(firebaseConfig);
export const auth = getAuth(app);
export const googleProvider = new GoogleAuthProvider();
