import React, { useState } from "react";
import { BrowserRouter, Route, Routes } from "react-router-dom";
import Header from "./components/Header";
import OnboardingModal from "./components/OnboardingModal";
import PrivacyModal from "./components/PrivacyModal";
import HomePage from "./pages/HomePage";
import HistoryPage from "./pages/HistoryPage";
import { useVoiceAssistant } from "./hooks/useVoiceAssistant";

export default function App() {
  const assistant = useVoiceAssistant();
  const [showOnboarding, setShowOnboarding] = useState(() => {
    try {
      return localStorage.getItem("awaaz_saathi_onboarded") !== "1";
    } catch {
      return true;
    }
  });
  const [showPrivacy, setShowPrivacy] = useState(false);

  const handleCloseOnboarding = () => {
    setShowOnboarding(false);
    try {
      localStorage.setItem("awaaz_saathi_onboarded", "1");
    } catch {
      // ignore
    }
  };

  return (
    <BrowserRouter>
      <div className="min-h-screen bg-ivory text-charcoal">
        <Header
          language={assistant.language}
          onChangeLanguage={assistant.changeLanguage}
          onOpenHelp={() => setShowOnboarding(true)}
          onOpenPrivacy={() => setShowPrivacy(true)}
        />

        <Routes>
          <Route path="/" element={<HomePage assistant={assistant} />} />
          <Route path="/history" element={<HistoryPage history={assistant.history} />} />
        </Routes>

        <OnboardingModal isOpen={showOnboarding} onClose={handleCloseOnboarding} />
        <PrivacyModal isOpen={showPrivacy} onClose={() => setShowPrivacy(false)} />
      </div>
    </BrowserRouter>
  );
}
