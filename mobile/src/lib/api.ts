import { Platform } from "react-native";

const API_URL = Platform.select({
  android: "http://10.0.2.2:8000",
  default: "http://localhost:8000",
});

export type ChatResponse = {
  thread_id: string;
  assistant_message: string;
  stage: string;
  suggestions: string[];
};

export async function sendChatMessage(
  message: string,
  threadId: string | null,
): Promise<ChatResponse> {
  const response = await fetch(`${API_URL}/api/chat`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      thread_id: threadId,
      message,
    }),
  });

  if (!response.ok) {
    throw new Error(`Server returned ${response.status}`);
  }

  return response.json();
}
