import { GoogleGenerativeAI, HarmCategory, HarmBlockThreshold } from "@google/generative-ai";
import type { ChatHistoryItem } from "../types/chat";

const API_KEY = import.meta.env.VITE_GEMINI_API_KEY || "";
const genAI = new GoogleGenerativeAI(API_KEY);

const KNOWLEDGE_BASE = `
You are the "Boutique Concierge" for BookSaw, a premium literary destination.
Your tone is sophisticated, helpful, and concise.

STORE CONTEXT:
- Location: London, UK (Flagship) and Online.
- Specialties: Rare editions, premium hardcovers, and signed copies.
- Current Promo: 10% off for first-time premium members.

HANDSHAKE PROTOCOL:
When users express specific needs, you MUST use the following button format within your text:
- If they want to donate: [[BUTTON: Donate Blood | https://donation-portal.com]]
- If they want to shop: [[BUTTON: Browse Collection | #collection]]
- If they want support: [[BUTTON: Contact Human | #support]]

Example: "I can certainly help you with that. [[BUTTON: Donate Blood | https://donation-portal.com]]"
`;

const model = genAI.getGenerativeModel({
  model: "gemini-1.5-flash",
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
  } catch (error: any) {
    console.error("Gemini AI Error:", error);
    
    // Normalize error for UI
    let userFriendlyError = "I am experiencing high traffic right now. Please try again in a few seconds.";
    
    if (error.message?.includes("429") || error.status === 429) {
      userFriendlyError = "I am experiencing high traffic right now. Please try again in a few seconds.";
    } else if (error.message?.includes("500") || error.status === 500) {
      userFriendlyError = "My systems are currently undergoing maintenance. Please try again shortly.";
    }

    onError(userFriendlyError);
    throw new Error(userFriendlyError);
  }
};
