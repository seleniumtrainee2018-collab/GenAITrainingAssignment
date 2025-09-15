@echo off
echo.
echo ========================================
echo    RAG City Chatbot - Auto Setup
echo ========================================
echo.
echo This will automatically install everything and start the chatbot!
echo.
echo Step 1: Installing required software...
echo (This may take 5-10 minutes the first time)
echo.
pip install -r requirements.txt
echo.
echo Step 2: Starting the chatbot...
echo.
echo The chatbot will start in interactive mode for Paris.
echo Type 'quit' to exit when you're done.
echo.
python main.py --city Paris --embedding-model huggingface --interactive
echo.
echo Thank you for using the RAG City Chatbot!
pause

