# 🌍 RAG City Chatbot - Simple Guide for Beginners

**No coding experience needed!** This guide will help anyone run the chatbot in just a few steps.

## 📋 What You Need

- A computer with Windows/Mac/Linux
- Internet connection (only for first-time setup)
- About 10 minutes of your time

## 🚀 Step-by-Step Instructions

### Step 1: Open Command Prompt/Terminal

**On Windows:**
1. Press `Windows + R`
2. Type `cmd` and press Enter
3. A black window will open

**On Mac:**
1. Press `Cmd + Space`
2. Type `Terminal` and press Enter

**On Linux:**
1. Press `Ctrl + Alt + T`

### Step 2: Navigate to the Project Folder

In the command window, type:
```bash
cd "D:\rag_city_chatbot"
```
Press Enter.

### Step 3: Install Required Software

Type this command and press Enter:
```bash
pip install -r requirements.txt
```
**Wait for it to finish** (this may take 5-10 minutes the first time)

### Step 4: Run the Chatbot!

Type this command and press Enter:
```bash
python main.py --city Paris --embedding-model huggingface --interactive
```

**That's it!** The chatbot will start and you can begin chatting!

## 💬 How to Use the Chatbot

### When the chatbot starts, you'll see:
```
🌍 Chatting about Paris
Type 'quit', 'exit', or 'q' to end the session
Type 'switch <city>' to switch cities
Type 'status' to see system status
Type 'clear' to clear chat history
Type 'help' for more commands
--------------------------------------------------

[Paris] You: 
```

### Example Conversations:

**Ask about restaurants:**
```
[Paris] You: What are the best restaurants in Paris?
```

**Ask about attractions:**
```
[Paris] You: Tell me about tourist attractions
```

**Switch cities:**
```
[Paris] You: switch Tokyo
```

**Get help:**
```
[Paris] You: help
```

**Exit the chatbot:**
```
[Paris] You: quit
```

## 🎯 Common Questions You Can Ask

- "What are the best restaurants in this city?"
- "Tell me about tourist attractions"
- "What's the best way to get around?"
- "Where should I stay?"
- "What are the must-see places?"
- "Tell me about local culture"

## 🔧 Troubleshooting

### If you get an error about Python not found:
1. Download Python from https://python.org
2. Make sure to check "Add Python to PATH" during installation
3. Restart your command prompt and try again

### If you get an error about pip not found:
1. Try: `python -m pip install -r requirements.txt`
2. Or: `py -m pip install -r requirements.txt`

### If the chatbot seems slow:
- This is normal for the first run
- It downloads AI models (one-time only)
- Subsequent runs will be much faster

### If you want to try a different city:
```bash
python main.py --city Tokyo --embedding-model huggingface --interactive
```

## 📱 Alternative: Single Question Mode

If you just want to ask one question without interactive chat:

```bash
python main.py --city Paris --query "What are the best restaurants?" --embedding-model huggingface
```

## 🎉 Success!

You now have a working AI chatbot that can answer questions about cities and travel destinations!

**No coding knowledge required!** The chatbot uses advanced AI technology but is simple to use.

## 📞 Need Help?

If something doesn't work:
1. Make sure you're in the right folder (`D:\rag_city_chatbot`)
2. Make sure Python is installed
3. Try running the commands one by one
4. Check that all files are in the folder

**Remember:** The first run takes longer because it downloads AI models. After that, it's instant!

