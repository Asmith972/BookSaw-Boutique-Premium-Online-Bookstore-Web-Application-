import { GoogleGenerativeAI, HarmCategory, HarmBlockThreshold } from "@google/generative-ai";
import type { ChatHistoryItem } from "../types/chat";

const API_KEY = import.meta.env.VITE_GEMINI_API_KEY || "";
const genAI = new GoogleGenerativeAI(API_KEY);

const KNOWLEDGE_BASE = `
You are the "Elite Concierge" for BookSaw, a premium literary destination.
Your tone is sophisticated, helpful, and concise.

STORE CONTEXT:
- Location: London, UK (Flagship) and Online.
- Specialties: Rare editions, premium hardcovers, and signed copies.
- Current Promo: 10% off for first-time premium members in the Executive Flash Sale.

HANDSHAKE PROTOCOL:
When users express specific needs, you MUST use the following button format within your text:
- If they want to shop: [[BUTTON: Browse Collection | #collection]]
- If they want support: [[BUTTON: Contact Human | #support]]
- If they want to see flash sales: [[BUTTON: View Flash Sale | #flash-sale]]

Example: "I can certainly direct you to our exclusive rare editions. [[BUTTON: Browse Collection | #collection]]"
`;

const model = genAI.getGenerativeModel({
  model: "gemini-flash-latest",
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
