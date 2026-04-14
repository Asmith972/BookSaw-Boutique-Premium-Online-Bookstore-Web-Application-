import { GoogleGenerativeAI } from "@google/generative-ai";

const API_KEY = "AIzaSyB2ShVfXiOij09dv2tOvDc4kGQ7tzreFKg"; // Hardcoded for test
const genAI = new GoogleGenerativeAI(API_KEY, { apiVersion: "v1" });

async function test() {
  try {
    const names = ["gemini-1.5-flash", "gemini-1.5-flash-8b", "gemini-pro"];
    for (const name of names) {
        try {
            console.log(`Testing ${name}...`);
            const model = genAI.getGenerativeModel({ model: name });
            const result = await model.generateContent("Hi");
            console.log(`Model ${name} works!`);
            return;
        } catch (e) {
            console.log(`Model ${name} failed: ${e.message}`);
        }
    }
  } catch (e) {
    console.error("General failure:", e.message);
  }
}

test();
