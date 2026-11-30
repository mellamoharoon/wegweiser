import React, { useEffect, useRef, useState } from "react";
import { sendChatMessage } from "@/lib/api";
import {
  KeyboardAvoidingView,
  Platform,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  View,
} from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";

type Message = {
  id: number;
  role: "assistant" | "user";
  text: string;
};

const COLORS = {
  background: "#F8F7F2",
  surface: "#FFFFFF",
  primary: "#244B3B",
  primaryLight: "#E7EEE9",
  text: "#202923",
  secondary: "#7A827B",
  border: "#E8E9E3",
  userBubble: "#244B3B",
};

const STAGES = [
  "Understand",
  "Priorities",
  "Options",
  "Trade-offs",
  "Decide",
  "Next steps",
];

const STAGE_MAP: Record<string, number> = {
  understand: 0,
  priorities: 1,
  options: 2,
  tradeoffs: 3,
  decide: 4,
  next_steps: 5,
  complete: 5,
};

const FIRST_SUGGESTIONS = [
  "I have a career decision",
  "I am considering a major life change",
  "I have a personal dilemma",
];

function getNextResponse(stage: number) {
  const responses = [
    {
      text: "Thank you for sharing that. Let's understand what matters most to you. Which factors are especially important in this decision?",
      suggestions: ["Financial security", "Personal growth", "Independence"],
    },
    {
      text: "That's helpful. Now let's explore the possibilities. What options are you currently considering? You don't need to have everything figured out.",
      suggestions: [
        "I have two options",
        "I have several possibilities",
        "I'm not sure what my options are",
      ],
    },
    {
      text: "Let's look at the trade-offs. Every option has advantages and disadvantages. What concerns you most about the possibilities?",
      suggestions: [
        "Long-term consequences",
        "Possible risks",
        "What I might regret",
      ],
    },
    {
      text: "We've explored the important factors. Which direction currently feels closest to what you want? You are free to disagree with our analysis.",
      suggestions: [
        "I have a preferred option",
        "I'm still uncertain",
        "I want to reconsider",
      ],
    },
    {
      text: "The decision belongs to you. If you've identified a direction, let's think about one small, practical step you could take next.",
      suggestions: [
        "Create an action plan",
        "I need more time",
        "Explore the decision further",
      ],
    },
    {
      text: "Let's make that manageable. What's one concrete action you could take? Remember, you can always revisit your decision as you learn more.",
      suggestions: [
        "Identify my first step",
        "Set a deadline",
        "Reflect on my decision",
      ],
    },
  ];

  return responses[Math.min(stage, responses.length - 1)];
}

export default function HomeScreen() {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: 1,
      role: "assistant",
      text: "Hello. I'm Wegweiser.\n\nI'm here to help you think through decisions, understand what matters to you, and explore your possibilities.\n\nYou don't need to have all the answers. Let's start with one question:\n\nWhat decision is currently on your mind?",
    },
  ]);

  const [input, setInput] = useState("");
  const [stageIndex, setStageIndex] = useState(0);
  const [suggestions, setSuggestions] = useState(FIRST_SUGGESTIONS);
  const [messageId, setMessageId] = useState(1);
  const [threadId, setThreadId] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");

  const scrollRef = useRef<ScrollView>(null);

  useEffect(() => {
    scrollRef.current?.scrollToEnd({ animated: true });
  }, [messages]);

  const sendMessage = async (value: string) => {
    const trimmed = value.trim();

    if (!trimmed || isLoading) return;

    const userMessage: Message = {
      id: messageId + 1,
      role: "user",
      text: trimmed,
    };

    setMessages((previous) => [...previous, userMessage]);
    setMessageId((previous) => previous + 1);
    setInput("");
    setError("");
    setIsLoading(true);

    try {
      const response = await sendChatMessage(trimmed, threadId);

      setThreadId(response.thread_id);

      const assistantMessage: Message = {
        id: messageId + 2,
        role: "assistant",
        text: response.assistant_message,
      };

      setMessages((previous) => [...previous, assistantMessage]);
      setMessageId((previous) => previous + 1);

      setStageIndex(STAGE_MAP[response.stage] ?? 0);
      setSuggestions(response.suggestions);
    } catch (err) {
      setError(
        "I couldn't connect to Wegweiser. Please check that the backend is running and try again.",
      );
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <SafeAreaView style={styles.safeArea} edges={["top"]}>
      <KeyboardAvoidingView
        style={styles.container}
        behavior={Platform.OS === "ios" ? "padding" : undefined}
        keyboardVerticalOffset={0}
      >
        {/* Header */}
        <View style={styles.header}>
          <View>
            <Text style={styles.logo}>wegweiser.</Text>
            <Text style={styles.headerSubtitle}>
              YOUR SPACE TO THINK CLEARLY
            </Text>
          </View>

          <View style={styles.headerIcon}>
            <Text style={styles.headerIconText}>✦</Text>
          </View>
        </View>

        {/* Progress */}
        <View style={styles.progressContainer}>
          <View style={styles.progressHeading}>
            <Text style={styles.progressLabel}>YOUR DECISION JOURNEY</Text>
            <Text style={styles.progressCount}>{stageIndex + 1} OF 6</Text>
          </View>

          <View style={styles.progressTrack}>
            {STAGES.map((stage, index) => (
              <View
                key={stage}
                style={[
                  styles.progressSegment,
                  index <= stageIndex && styles.progressActive,
                ]}
              />
            ))}
          </View>

          <Text style={styles.currentStage}>{STAGES[stageIndex]}</Text>
        </View>

        {/* Conversation */}
        <ScrollView
          ref={scrollRef}
          style={styles.conversation}
          contentContainerStyle={styles.messageList}
          showsVerticalScrollIndicator={false}
          keyboardShouldPersistTaps="handled"
        >
          <Text style={styles.dateLabel}>YOUR CONVERSATION</Text>

          {messages.map((message) => (
            <View
              key={message.id}
              style={[
                styles.messageRow,
                message.role === "user" && styles.userMessageRow,
              ]}
            >
              {message.role === "assistant" && (
                <View style={styles.avatar}>
                  <Text style={styles.avatarText}>✦</Text>
                </View>
              )}

              <View
                style={[
                  styles.messageBubble,
                  message.role === "user"
                    ? styles.userBubble
                    : styles.assistantBubble,
                ]}
              >
                {message.role === "assistant" && (
                  <Text style={styles.senderLabel}>WEGWEISER</Text>
                )}

                <Text
                  style={[
                    styles.messageText,
                    message.role === "user" && styles.userMessageText,
                  ]}
                >
                  {message.text}
                </Text>
              </View>
            </View>
          ))}
          {isLoading && (
            <Text style={{ color: COLORS.secondary, paddingLeft: 42 }}>
              Wegweiser is thinking...
            </Text>
          )}
        </ScrollView>

        {/* Suggested answers */}
        <View style={styles.suggestionsContainer}>
          <Text style={styles.suggestionsLabel}>YOU CAN START WITH</Text>

          <ScrollView
            horizontal
            showsHorizontalScrollIndicator={false}
            contentContainerStyle={styles.suggestionList}
            keyboardShouldPersistTaps="handled"
          >
            {suggestions.map((suggestion) => (
              <Pressable
                key={suggestion}
                style={styles.suggestionChip}
                onPress={() => sendMessage(suggestion)}
              >
                <Text style={styles.suggestionText}>{suggestion}</Text>
              </Pressable>
            ))}
          </ScrollView>
        </View>

        {error !== "" && (
          <Text
            style={{
              color: "#B45309",
              fontSize: 12,
              paddingHorizontal: 20,
              paddingVertical: 6,
            }}
          >
            {error}
          </Text>
        )}

        {/* Message input */}
        <View style={styles.inputContainer}>
          <TextInput
            style={styles.input}
            placeholder="Share what's on your mind..."
            placeholderTextColor="#929990"
            value={input}
            onChangeText={setInput}
            onSubmitEditing={() => sendMessage(input)}
            returnKeyType="send"
          />

          <Pressable
            style={[
              styles.sendButton,
              !input.trim() && styles.sendButtonDisabled,
            ]}
            onPress={() => sendMessage(input)}
            disabled={!input.trim() || isLoading}
          >
            <Text style={styles.sendButtonText}>↑</Text>
          </Pressable>
        </View>

        <Text style={styles.footerText}>
          Your decisions. Your direction. Your journey.
        </Text>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safeArea: {
    flex: 1,
    backgroundColor: COLORS.background,
  },
  container: {
    flex: 1,
    backgroundColor: COLORS.background,
  },
  header: {
    paddingHorizontal: 22,
    paddingVertical: 16,
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    borderBottomWidth: 1,
    borderBottomColor: COLORS.border,
  },
  logo: {
    fontSize: 27,
    fontWeight: "700",
    letterSpacing: -1.3,
    color: COLORS.primary,
  },
  headerSubtitle: {
    fontSize: 9,
    letterSpacing: 2,
    color: COLORS.secondary,
    marginTop: 3,
  },
  headerIcon: {
    width: 42,
    height: 42,
    borderRadius: 21,
    backgroundColor: COLORS.primaryLight,
    alignItems: "center",
    justifyContent: "center",
  },
  headerIconText: {
    fontSize: 21,
    color: COLORS.primary,
  },
  progressContainer: {
    paddingHorizontal: 22,
    paddingVertical: 17,
    borderBottomWidth: 1,
    borderBottomColor: COLORS.border,
  },
  progressHeading: {
    flexDirection: "row",
    justifyContent: "space-between",
    marginBottom: 11,
  },
  progressLabel: {
    fontSize: 9,
    letterSpacing: 1.5,
    fontWeight: "700",
    color: COLORS.secondary,
  },
  progressCount: {
    fontSize: 10,
    color: COLORS.primary,
    fontWeight: "700",
  },
  progressTrack: {
    flexDirection: "row",
    gap: 5,
  },
  progressSegment: {
    height: 4,
    flex: 1,
    borderRadius: 5,
    backgroundColor: COLORS.border,
  },
  progressActive: {
    backgroundColor: COLORS.primary,
  },
  currentStage: {
    marginTop: 9,
    fontSize: 12,
    color: COLORS.primary,
    fontWeight: "600",
  },
  conversation: {
    flex: 1,
  },
  messageList: {
    paddingHorizontal: 19,
    paddingTop: 23,
    paddingBottom: 20,
    gap: 20,
  },
  dateLabel: {
    fontSize: 9,
    color: COLORS.secondary,
    letterSpacing: 1.5,
    fontWeight: "700",
    marginBottom: 3,
  },
  messageRow: {
    flexDirection: "row",
    alignItems: "flex-start",
    gap: 10,
  },
  userMessageRow: {
    justifyContent: "flex-end",
  },
  avatar: {
    width: 31,
    height: 31,
    borderRadius: 16,
    backgroundColor: COLORS.primaryLight,
    alignItems: "center",
    justifyContent: "center",
    marginTop: 2,
  },
  avatarText: {
    fontSize: 16,
    color: COLORS.primary,
  },
  messageBubble: {
    maxWidth: "84%",
    paddingHorizontal: 16,
    paddingVertical: 14,
    borderRadius: 18,
  },
  assistantBubble: {
    backgroundColor: COLORS.surface,
    borderWidth: 1,
    borderColor: COLORS.border,
    borderTopLeftRadius: 5,
  },
  userBubble: {
    backgroundColor: COLORS.userBubble,
    borderTopRightRadius: 5,
  },
  senderLabel: {
    fontSize: 9,
    letterSpacing: 1.4,
    color: COLORS.primary,
    fontWeight: "700",
    marginBottom: 9,
  },
  messageText: {
    color: COLORS.text,
    fontSize: 14,
    lineHeight: 23,
  },
  userMessageText: {
    color: "#FFFFFF",
  },
  suggestionsContainer: {
    paddingTop: 13,
    paddingBottom: 11,
    borderTopWidth: 1,
    borderTopColor: COLORS.border,
  },
  suggestionsLabel: {
    paddingHorizontal: 20,
    marginBottom: 10,
    fontSize: 9,
    fontWeight: "700",
    letterSpacing: 1.4,
    color: COLORS.secondary,
  },
  suggestionList: {
    paddingHorizontal: 19,
    gap: 8,
  },
  suggestionChip: {
    borderWidth: 1,
    borderColor: "#CCD8CF",
    backgroundColor: COLORS.surface,
    borderRadius: 22,
    paddingHorizontal: 14,
    paddingVertical: 10,
  },
  suggestionText: {
    fontSize: 12,
    color: COLORS.primary,
    fontWeight: "500",
  },
  inputContainer: {
    flexDirection: "row",
    alignItems: "center",
    marginHorizontal: 16,
    marginBottom: 9,
    padding: 6,
    backgroundColor: COLORS.surface,
    borderRadius: 28,
    borderWidth: 1,
    borderColor: COLORS.border,
  },
  input: {
    flex: 1,
    paddingHorizontal: 14,
    paddingVertical: 11,
    fontSize: 13,
    color: COLORS.text,
  },
  sendButton: {
    width: 40,
    height: 40,
    borderRadius: 22,
    backgroundColor: COLORS.primary,
    alignItems: "center",
    justifyContent: "center",
  },
  sendButtonDisabled: {
    opacity: 0.4,
  },
  sendButtonText: {
    color: "#FFFFFF",
    fontSize: 23,
    fontWeight: "600",
    marginTop: -2,
  },
  footerText: {
    textAlign: "center",
    fontSize: 9,
    color: COLORS.secondary,
    paddingBottom: 7,
    letterSpacing: 0.5,
  },
});
