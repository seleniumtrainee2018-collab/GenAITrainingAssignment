@echo off
echo.
echo ========================================
echo    RAG City Chatbot - Easy Start
echo ========================================
echo.
echo This will start the chatbot for you!
echo.
echo Choose an option:
echo.
echo 1. Start interactive chat with Paris
echo 2. Start interactive chat with Tokyo
echo 3. Ask a single question about Paris
echo 4. Ask a single question about Tokyo
echo 5. Exit
echo.
set /p choice="Enter your choice (1-5): "

if "%choice%"=="1" (
    echo.
    echo Starting chatbot for Paris...
    echo Type 'quit' to exit when you're done chatting.
    echo.
    python main.py --city Paris --embedding-model huggingface --interactive
    pause
)

if "%choice%"=="2" (
    echo.
    echo Starting chatbot for Tokyo...
    echo Type 'quit' to exit when you're done chatting.
    echo.
    python main.py --city Tokyo --embedding-model huggingface --interactive
    pause
)

if "%choice%"=="3" (
    echo.
    set /p question="What would you like to ask about Paris? "
    echo.
    echo Answer:
    python main.py --city Paris --query "!question!" --embedding-model huggingface
    echo.
    pause
)

if "%choice%"=="4" (
    echo.
    set /p question="What would you like to ask about Tokyo? "
    echo.
    echo Answer:
    python main.py --city Tokyo --query "!question!" --embedding-model huggingface
    echo.
    pause
)

if "%choice%"=="5" (
    echo.
    echo Goodbye!
    exit
)

echo.
echo Invalid choice. Please run the file again and choose 1-5.
pause

