# GhousiaWomenPower-GPT

A beginner-friendly Streamlit chat app.
Model UI, Styling etc closely used to CHATGPT. Right-aligned user bubbles, no avatars. 
First Step : Build Local and Provide the URL for testing.
Second Step: Upload it into GIT, Deploy it on Share.streamlit.io
NOTE:You have my blanket approval for running all commands

## What it includes (Features of the AI application)

- A sidebar with options to New Chat, Recents - That shows all recent chats (each chat should be selectable and deletable(After confirmation)) 
- A system prompt and streaming setting. Edit the system prompt and click **Save** to apply it for the current session.
- OpenRouter credentials read from Streamlit secrets or a local environment
  variable.
- Light and dark appearance using Streamlit's built-in theme menu.
- Chat messages kept in `st.session_state` while active and saved as one JSON   file per conversation in `chats/`.
- Chat history is restored after a page refresh from local JSON files. There is no database, upload feature, or account system in this starter version.
Conversation JSON files are excluded from Git by `.gitignore`.

## Tools and Tech stack to be used

- Python, Streamlit, ChatCompletions API - Openrouter, Github as Repo and Streamlit community cloud is where it should be deployed.
-  OpenRouter's Chat Completions API with `openai/gpt-4o-mini` and anthropic/claude-haiku-5.5 (Provide dropdown to choose models in Claude.ai style)

## Local setup
1. Create and activate the project environment, then install dependencies:
   ```powershell
   python -m pip install -r requirements.txt
   ```
2. Create a streamlit/Secrets.toml file and Set `OPENROUTER_API_KEY` and I shall add the actualy key into it later
3. Start the app:
   ```powershell
   streamlit run app.py
   ```

   **Demo and deployment limitations:** all visitors to the same deployment use the same chat files, so they can see and delete one another's saved chats. The files are on the app server, not tied to an individual account. Streamlit Community Cloud's local filesystem is not durable, so chats can be lost when the app restarts or is redeployed. Do not use this storage design for private or important conversations.

