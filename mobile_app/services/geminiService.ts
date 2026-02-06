import { GoogleGenAI } from "@google/genai";

// Ensure the API key is available from environment variables
if (!process.env.API_KEY) {
  // This is a placeholder for a real-world scenario.
  // In a real app, this key would be securely managed.
  console.warn("API_KEY environment variable not set. Using a placeholder. This will fail.");
}

const ai = new GoogleGenAI({ apiKey: process.env.API_KEY! });

export const generateSafetyTips = async (alertMessage: string): Promise<string> => {
  try {
    const model = 'gemini-2.5-flash';
    const prompt = `Based on the following wildlife sighting alert: "${alertMessage}", generate a list of 3-5 concise safety tips for people nearby. The advice should be practical and aimed at preventing dangerous encounters. Format the output as a simple list with each tip on a new line starting with a dash (-). Do not add any introductory or concluding text.`;

    const response = await ai.models.generateContent({
      model,
      contents: prompt,
    });

    return response.text.trim();
  } catch (error) {
    console.error("Error generating safety tips with Gemini API:", error);
    // Provide a fallback message in case of an API error
    return "- Do not approach the animal(s).\n- Keep a safe distance and stay calm.\n- Avoid making sudden movements or loud noises.\n- Report the sighting to local wildlife authorities.";
  }
};