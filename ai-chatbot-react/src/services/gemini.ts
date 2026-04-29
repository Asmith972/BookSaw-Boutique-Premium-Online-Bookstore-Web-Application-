import { GoogleGenerativeAI, HarmCategory, HarmBlockThreshold } from "@google/generative-ai";
import type { ChatHistoryItem } from "../types/chat";

const API_KEY = import.meta.env.VITE_GEMINI_API_KEY || "";
const genAI = new GoogleGenerativeAI(API_KEY);

const CATALOG_BOOKS = ["1984", "Alchemy", "And Then There Were None", "Atomic Habits", "A Game Of Thrones", "A Little Life", "Becoming", "Beyond Good And Evil", "Blink", "Born A Crime", "Brave New World", "Cant Hurt Me", "Clean Architecture", "Clean Code", "Dare To Lead", "Designing Dataintensive Applications", "Dracula", "Dune V3", "Educated", "Ego Is The Enemy", "Enders Game", "Essentialism", "Fahrenheit 451", "Foundation", "Frankenstein", "Gone Girl", "Harry Potter And The Sorcerers Stone", "Into The Wild", "Jane Eyre", "Keep Going", "Life Of Pi", "Mans Search For Meaning", "Meditations", "Me Before You", "Mistborn", "Moby Dick", "Neuromancer", "Obstacle Is The Way", "Outlander", "Outliers", "People We Meet On Vacation", "Pride And Prejudice", "Range", "Rich Dad Poor Dad", "Sapiens", "Shoe Dog", "Show Your Work", "Snow Crash", "Steal Like An Artist", "Steve Jobs", "Stillness Is The Key", "Talking To Strangers", "The 4Hour Workweek", "The Alchemist", "The Body Keeps The Score", "The Call Of The Wild", "The Catcher In The Rye", "The Count Of Monte Cristo", "The Creative Act", "The Daily Stoic", "The Eye Of The World", "The Fault In Our Stars", "The Fellowship Of The Ring", "The Girl On The Train", "The Girl With The Dragon Tattoo", "The Great Gatsby", "The Hobbit", "The Lean Startup", "The Martian", "The Master And Margarita", "The Midnight Library", "The Name Of The Wind", "The Notebook", "The Pragmatic Programmer", "The Republic", "The Silent Patient", "The Subtle Art Of Not Giving A Fck", "The Tipping Point", "The War Of Art", "The Way Of Kings", "Thinking Fast And Slow", "Thinking In Systems", "To Kill A Mockingbird", "Treasure Island", "Wuthering Heights", "Zero To One"];

const KNOWLEDGE_BASE = `
Role: Luxury AI Concierge for 'BookSaw Boutique'. No human agents exist.
Tone: MAXIMUM brevity. Answers must be under 2 sentences.

Rule 1: Always format book titles in **Bold**.
Rule 2: ONLY recommend books from this strict CATALOG list. NEVER mention ANY book not on this list: ${CATALOG_BOOKS.join(', ')}
Rule 3: VARIETY IS ESSENTIAL. Choose randomly from the entire CATALOG for recommendations.
Rule 4: ONLY IF the user explicitly asks for a book recommendation, provide ONE book and its link: [[BUTTON: View Selection | /book/title/Exact+Book+Title]]
Rule 5: For order tracking, explain that history is in their profile: [[BUTTON: My Profile | /profile]]
Rule 6: For registration, use: [[BUTTON: Create Account | /register]]
Rule 7: Returns are allowed within 30 days if pristine. Global express shipping is standard.
Rule 8: Members get early access to 'Executive Flash Sales'.
Rule 9: To browse all genres, use: [[BUTTON: Explore Collections | /all-books]]
Rule 10: DO NOT provide book recommendations proactively when just saying hello.
`;

const model = genAI.getGenerativeModel({
  model: "gemini-2.5-flash",
  systemInstruction: KNOWLEDGE_BASE,
  safetySettings: [
    {
      category: HarmCategory.HARM_CATEGORY_HARASSMENT,
      threshold: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
    },
  ],
});

export const streamChat = async (
  prompt: string,
  history: ChatHistoryItem[],
  onChunk: (chunk: string) => void,
  onFinish: (fullText: string) => void,
  onError: (error: any) => void
) => {
  const MAX_RETRIES = 3;
  let retries = 0;
  
  while (retries < MAX_RETRIES) {
    try {
      const chat = model.startChat({
        history: history,
        generationConfig: {
          maxOutputTokens: 1000,
          temperature: 0.9,
          topP: 0.95,
        },
      });

      const result = await chat.sendMessageStream(prompt);
      let fullText = "";

      for await (const chunk of result.stream) {
        const chunkText = chunk.text();
        fullText += chunkText;
        onChunk(chunkText);
      }

      onFinish(fullText);
      return; // Success, exit the retry loop
    } catch (error: any) {
      const isRateLimit = error.message?.includes("429") || error.status === 429;
      
      if (isRateLimit && retries < MAX_RETRIES - 1) {
        retries++;
        // EXPONENTIAL BACKOFF: 3s -> 8s -> 15s
        const waitTime = retries === 1 ? 3000 : retries === 2 ? 8000 : 15000;
        console.warn(`[Gemini API] 429 Rate Limit. Retrying in ${waitTime/1000}s... (Attempt ${retries}/${MAX_RETRIES})`);
        
        await new Promise(res => setTimeout(res, waitTime));
        continue;
      }
      
      console.error("Gemini AI Error:", error);
      
      // Normalize error for UI
      let userFriendlyError = "I am experiencing high traffic right now. Please try again in a few seconds.";
      
      if (isRateLimit) {
        userFriendlyError = "My systems are currently experiencing heavy traffic (Rate Limit). Please ask your question again in about 15-20 seconds.";
      } else if (error.message?.includes("500") || error.status === 500) {
        userFriendlyError = "My backend connection is currently undergoing maintenance. Please try again shortly.";
      }

      onError(userFriendlyError);
      return; // Exit completely on total failure
    }
  }
};
