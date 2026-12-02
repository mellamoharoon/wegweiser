# Wegweiser

Wegweiser is a project I'm building to help people work through difficult decisions.

Sometimes we have several options but aren't sure which direction to take. We might know what we want, but struggle to understand our priorities or the consequences of each choice.

Wegweiser aims to make that process a little easier. It uses a conversational AI assistant to help users think through their situation, explore different options, and understand the trade-offs involved.

The idea is not to let AI make decisions for people. Instead, it should help them make their own decisions with more clarity.

## What it does

The conversation follows a series of steps:

1. **Understanding the situation:** The assistant asks questions to get a better understanding of the user's dilemma.
2. **Identifying priorities:** It helps the user figure out what matters most to them.
3. **Exploring options:** Together, they look at possible ways forward.
4. **Comparing trade-offs:** The user can consider the advantages and disadvantages of different options.
5. **Making a decision:** The assistant supports the user's reflection without making the choice for them.
6. **Planning next steps:** Once the user has a direction in mind, the conversation can move towards practical actions.

Users can write their own responses or choose from suggested answers.

## Tech Stack

| Area             | Technology    |
| ---------------- | ------------- |
| Mobile app       | React Native  |
| Mobile framework | Expo          |
| Language         | TypeScript    |
| Backend          | Python        |
| API              | FastAPI       |
| AI workflow      | LangGraph     |
| LLM integration  | LangChain     |
| AI model         | Google Gemini |

## Project Structure

```text
wegweiser/
│
├── backend/
│   ├── main.py
│   └── test_gemini.py
│
├── mobile/
│   └── src/
│       ├── app/
│       └── lib/
│
├── .env
├── .gitignore
└── README.md
```

## Running the Project Locally

### Requirements

Before getting started, make sure you have:

- Python installed
- Node.js and npm installed
- Expo Go, if you want to test on a physical device
- A Google Gemini API key

### 1. Clone the repository

```bash
git clone https://github.com/mellamoharoon/wegweiser.git
cd wegweiser
```

### 2. Set up the backend

Create a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the required packages:

```bash
python -m pip install fastapi uvicorn python-dotenv langgraph langchain langchain-google-genai
```

### 3. Add your API key

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_gemini_api_key
```

Replace the example value with your own API key.

Keep this file private. It should never be pushed to GitHub.

### 4. Start the backend

From the project root, run:

```bash
uvicorn backend.main:app --reload
```

The backend will run at:

```text
http://127.0.0.1:8000
```

You can also open the API documentation at:

```text
http://127.0.0.1:8000/docs
```

### 5. Start the mobile app

Open another terminal and navigate to the mobile folder:

```bash
cd mobile
npm install
```

Then start Expo:

```bash
npx expo start
```

Follow the instructions in the terminal to open the app on your device or emulator.

If you're testing on a physical phone, make sure the API base URL in the mobile app points to your computer's local network IP address instead of `localhost`. Both devices should be connected to the same network.

## A bit about the idea

One of the main ideas behind Wegweiser is that technology should help people become more confident in their own decisions, rather than making them dependent on AI.

I want to explore how conversational AI can be useful without taking control away from the person using it.

## Development

The project is still under development. I'm currently focusing on the conversational AI functionality and the connection between the mobile application and the backend.

There is more to build, but the first goal is to get the core experience right.
