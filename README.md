# Emily

Emily is a friendly AI chat companion for the days when you feel low, stressed, or just want someone to talk to. She runs completely on your own computer, so once she is set up she needs no internet and no API key, and nothing you type leaves your PC.

She is not a doctor, not a therapist, and not a replacement for real people. Think of her as a calm, patient friend who listens and gently asks how you are doing.

# What Emily does

You open a simple chat page in your browser and type whatever is on your mind. Emily reads the whole conversation, notices how you are feeling, and replies in the same language you use: English, Hinglish, or Hindi. She tries to reflect what you actually said instead of giving the same canned line every time, and she usually ends with one gentle question so you can keep going if you want to.

Behind the scenes there is also a safety check on every message. If someone writes about hurting themselves, hurting others, or being abused, Emily does not leave the reply to the AI. She shows a carefully written message with buttons to call a helpline (Tele-MANAS 14416, emergency 112, Childline 1098, Women's Helpline 181). If a message just sounds heavy but is not clearly dangerous, she checks in gently and stays in the conversation. Normal messages like "i want to talk" or "my day was boring" are treated as normal.

Chats are not saved. When you close the page or click New chat, the conversation is gone.

# Requirements

You need a Windows 10/11 PC (Mac and Linux work too, using run.sh), and these things installed:

Python 3.10 or newer, from python.org. Tick "Add python.exe to PATH" while installing.
Ollama, from ollama.com/download. Open it once after installing and leave it running.
About 8 GB of RAM for the default model (gemma3:4b). With 16 GB you can use gemma3:12b for noticeably better Hinglish and Hindi. On a very old PC, gemma3:1b is the lightest option.
About 5 GB of free disk space for the model and packages.
A web browser (Chrome, Edge, anything modern).
Internet only for the first setup, to download the packages and the model. After that Emily works offline.
How to run her

Extract the zip first (right-click, Extract All). 
Do not run it from inside the zip. Then double-click run.bat. 
The first time takes a while because it downloads the model. 
When it is ready, your browser opens at http://127.0.0.1:5000. 
Keep the black window open while you chat.
 To change the model, copy .env.example to .env and edit the EMILY_MODEL line.

If run.bat does not work, open a command window in the folder and run these one by one: python -m venv .venv, .venv\Scripts\activate, pip install -r requirements.txt, ollama pull gemma3:4b, python app.py.

# Limitations (please read these)

Emily is a small AI model running on a normal computer, so she is not as sharp as the big online assistants. Sometimes her replies will sound a bit plain, repeat themselves, or miss the point. Her Hinglish and Hindi are weaker than her English, and the bigger the model you can run, the better she gets.

The first reply after starting can take up to a minute while the model loads, and she is slower on computers without a graphics card.

The safety check is a mix of keyword rules and a small machine learning model trained on a starter dataset. It will catch many worrying messages, but it can miss unusual wording, and once in a while it may react to something harmless. It should never be your only protection. If you plan to let real people use Emily, add more real examples to data/risk_data.csv, retrain with python train_model.py, and ask a mental health professional to review the messages in safety.py.

The helpline numbers are for India. Please check that they are still correct before anyone relies on them.

Emily does not remember you between chats, cannot diagnose anything, cannot give medical advice, and cannot call anyone for you. If you or someone you know is in danger, please call 112 or Tele-MANAS at 14416, or reach out to a person you trust. Emily is a place to talk, not a place to get emergency help.

# What is inside

app.py starts the chat page. 
replies.py talks to the local Ollama model and holds Emily's personality. 
safety.py is the safety check. 
train_model.py and data/risk_data.csv train that safety check. 
templates/index.html is the chat screen. 
run.bat and run.sh start everything.