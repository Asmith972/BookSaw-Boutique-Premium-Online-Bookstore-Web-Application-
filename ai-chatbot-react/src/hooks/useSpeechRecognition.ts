import { useState, useCallback, useRef, useEffect } from 'react';

interface UseSpeechRecognitionProps {
  onResult: (text: string, isFinal: boolean) => void;
  onError?: (error: string) => void;
}

export const useSpeechRecognition = ({ onResult, onError }: UseSpeechRecognitionProps) => {
  const [isListening, setIsListening] = useState(false);
  const recognitionRef = useRef<any>(null);

  const startListening = useCallback(() => {
    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;

    if (!SpeechRecognition) {
      const errorMessage = "Your browser does not support the Web Speech API. Please use Chrome or Safari.";
      if (onError) onError(errorMessage);
      else alert(errorMessage);
      return;
    }

    // Always clean up previous instance
    if (recognitionRef.current) {
      try { recognitionRef.current.stop(); } catch (e) {}
    }

    const recognition = new SpeechRecognition();
    recognition.continuous = true; // Use continuous so it waits until explicit stop
    recognition.interimResults = true; // Capture realtime speech
    recognition.lang = 'en-US';

    recognition.onstart = () => {
      setIsListening(true);
    };

    recognition.onresult = (event: any) => {
      let finalTranscript = '';
      let interimTranscript = '';

      for (let i = event.resultIndex; i < event.results.length; ++i) {
        if (event.results[i].isFinal) {
          finalTranscript += event.results[i][0].transcript;
        } else {
          interimTranscript += event.results[i][0].transcript;
        }
      }
      
      // Feed both interim and final parts to the callback
      onResult((finalTranscript || interimTranscript).trim(), !!finalTranscript);
    };

    recognition.onerror = (event: any) => {
      console.error("Speech Recognition Error:", event.error);
      
      let friendlyError = "Speech recognition error occurred.";
      
      switch (event.error) {
        case 'not-allowed':
        case 'service-not-allowed':
          friendlyError = "Microphone access denied. Please check your browser's security settings (click the lock icon).";
          break;
        case 'no-speech':
          friendlyError = "No speech detected. Please try again.";
          break;
        case 'network':
          friendlyError = "Network error during speech recognition.";
          break;
        case 'audio-capture':
          friendlyError = "No microphone found or audio capture failed. Please check your hardware.";
          break;
      }
      
      if (onError) onError(friendlyError);
      setIsListening(false);
    };

    recognition.onend = () => {
      setIsListening(false);
    };

    recognitionRef.current = recognition;
    recognition.start();
  }, [onResult, onError]);

  const stopListening = useCallback(() => {
    if (recognitionRef.current) {
      recognitionRef.current.stop();
      setIsListening(false);
    }
  }, []);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      if (recognitionRef.current) {
        try { recognitionRef.current.stop(); } catch (e) {}
      }
    };
  }, []);

  return { isListening, startListening, stopListening };
};
