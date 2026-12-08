import json
import re
from shlex import quote
import sqlite3
import struct
import subprocess
import time
import webbrowser
from playsound import playsound
import eel
import os


import pvporcupine
import pyaudio
import pyautogui
import requests
from engine.command import speak
from engine.config import ASSISTANT_NAME,LLM_KEY
#playing assistant sound
import pywhatkit as kit

from engine.helper import extract_yt_term, markdown_to_text ,remove_words
from datetime import datetime
con = sqlite3.connect("jarvis.db")

cursor = con.cursor()

print("playsound imported successfully!")



@eel.expose
# playing assisant 
def playAssistantSound():
    music_dir="www\\assets\\audio\\start_sound.mp3"
    playsound(music_dir)



# open function will be used like youtube,notepad,etc

def openCommand(query):
    query = query.replace("vikasit ai", "").replace(ASSISTANT_NAME, "")
    query = query.replace("open", "")
    query.lower()
    
    app_name = query.strip()  # Extract the application name from the query
    # it will use the commands from CMD to open the application
    if app_name != "":
        try:
            cursor.execute(
                'SELECT path FROM sys_command WHERE name IN (?)', (app_name,))                # Search for the app in the database
            results = cursor.fetchall()

            if len(results) != 0:
                speak("Opening "+query)
                os.startfile(results[0][0])                                                # it returns as tuple and list

            elif len(results) == 0:
                cursor.execute(
                'SELECT url FROM web_command WHERE name IN (?)', (app_name,))
                results = cursor.fetchall()
                
                if len(results) != 0:
                    speak("Opening "+query)
                    webbrowser.open(results[0][0])

                else:
                    speak("Opening "+query)
                    try:
                        os.system('start '+query)
                    except:
                        speak("not found")
        except:
            speak("something went wrong")
def getDateTime():
    now = datetime.now()
    current_time = now.strftime("%I:%M %p")       # e.g., "04:23 PM"
    current_date = now.strftime("%A, %d %B %Y")   # e.g., "Tuesday, 30 July 2025"
    return current_time, current_date   

def PlayYoutube(query):
    search_term = extract_yt_term(query)
    speak("Playing "+ search_term +" on YouTube")
    kit.playonyt(search_term)


def hotword():
    porcupine=None
    paud=None
    audio_stream=None
    try:
       
        # pre trained keywords (Porcupine 1.9.5 supports built-in words like "jarvis", "alexa", "computer")
        porcupine=pvporcupine.create(keywords=["jarvis","alexa"])    # built-in wake words
        paud=pyaudio.PyAudio()
        audio_stream=paud.open(rate=porcupine.sample_rate,channels=1,format=pyaudio.paInt16,input=True,frames_per_buffer=porcupine.frame_length)
        
        # loop for streaming  means continue microphone acsses
        while True:
            keyword=audio_stream.read(porcupine.frame_length)
            keyword=struct.unpack_from("h"*porcupine.frame_length,keyword)

            # processing keyword comes from mic 
            keyword_index=porcupine.process(keyword)

            # checking first keyword detetcted for not
            if keyword_index>=0:
                print("hotword detected")

                # pressing shorcut key win+j
                import pyautogui as autogui     #pyautogui is library used to press the shortcut key
                autogui.keyDown("win")
                autogui.press("j")
                time.sleep(2)
                autogui.keyUp("win")
                
    except:
        if porcupine is not None:
            porcupine.delete()
        if audio_stream is not None:
            audio_stream.close()
        if paud is not None:
            paud.terminate()

         # find contacts
def findContact(query):
    
    
    words_to_remove = [ASSISTANT_NAME, 'ai', 'make', 'a', 'to', 'phone', 'call', 'send', 'message', 'wahtsapp', 'video']
    query = remove_words(query, words_to_remove)

    try:
        query = query.strip().lower()
        cursor.execute("SELECT mobile_no FROM contacts WHERE LOWER(name) LIKE ? OR LOWER(name) LIKE ?", ('%' + query + '%', query + '%'))
        results = cursor.fetchall()
        print(results[0][0])
        mobile_number_str = str(results[0][0])
        
        if not mobile_number_str.startswith('+91'):
            mobile_number_str = '+91' + mobile_number_str

        return mobile_number_str, query
    except:
        speak('not exist in contacts')
        return 0, 0

                     # Create Whatsapp Function in features.py

def whatsApp(mobile_no, message, flag, name):

    if flag == 'message':
        target_tab = 12
        jarvis_message = "message send successfully to "+name

    elif flag == 'call':
        target_tab = 7
        message = ''
        jarvis_message = "calling to "+name

    else:
        target_tab = 6
        message = ''
        jarvis_message = "staring video call with "+name

    # Encode the message to  URL   means adding like "+" and "&"
    encoded_message = quote(message)

    # Construct the URL    "whatsapp://" in background it will
    whatsapp_url = f"whatsapp://send?phone={mobile_no}&text={encoded_message}"

    # Construct the full command
    full_command = f'start "" "{whatsapp_url}"'

    # Open WhatsApp with the constructed URL using cmd.exe
    subprocess.run(full_command, shell=True)
    time.sleep(5)
    subprocess.run(full_command, shell=True)
    
    pyautogui.hotkey('ctrl', 'f')

    for i in range(1, target_tab):
        pyautogui.hotkey('tab')

    pyautogui.hotkey('enter')
    speak(jarvis_message)


@eel.expose
def getLocation():
    try:
        response = requests.get('https://ipinfo.io')
        data = response.json()

        city = data.get('city', '')
        region = data.get('region', '')
        country = data.get('country', '')
        loc = data.get('loc', '')  # latitude,longitude
        postal = data.get('postal', '')

        location = f"{city}, {region}, {country}. Your coordinates are {loc} and postal code is {postal}."
        speak("You are currently in " + location)
        return location
    except Exception as e:
        speak("Sorry, I couldn't fetch the location.")
        print("Error fetching location:", e)
        return None
from pywikihow import search_wikihow as wikihow_search
def get_how_to(query, max_results=1, lang='en'):
    """
    Search WikiHow for a query. If no results, fallback to Google search.
    """
    try:
        results = list(wikihow_search(query, max_results, lang))
        if results and len(results) > 0:
            return results
        else:
            # Fallback: open Google in browser
            webbrowser.open(f"https://www.google.com/search?q={query}")
            return []
    except Exception as e:
        print(f"⚠️ WikiHow error: {e}")
        webbrowser.open(f"https://www.google.com/search?q={query}")
        return []
# android automation using adb    
def makeCall(name, mobileNo):
    mobileNo =mobileNo.replace(" ", "")
    speak("Calling "+name)
    command = 'adb shell am start -a android.intent.action.CALL -d tel:'+mobileNo
    os.system(command)

def sendMessage(message, mobileNo, name):
    from engine.helper import replace_spaces_with_percent_s, goback, keyEvent, tapEvents, adbInput
    message = replace_spaces_with_percent_s(message)
    mobileNo = replace_spaces_with_percent_s(mobileNo)
    speak("sending message")
    goback(4)
    time.sleep(1)
    keyEvent(3)
    # open sms app
    tapEvents(513.2, 2126.8)
    #start chat
    tapEvents(899.5, 2153.5)
    # search mobile no
    adbInput(mobileNo)
    #tap on name
    tapEvents(454.7, 422.7)
    # tap on input
    tapEvents(309.7, 2145.5)
    #message
    adbInput(message)
    #send
    tapEvents(977.5,1417.8)
    speak("message send successfully to "+name)    

from google import genai

def geminai(query):
    try:
        query = query.replace("vikasit ai", "").replace(ASSISTANT_NAME, "")
        query = query.replace("search", "")

        if not LLM_KEY:
            msg = "Gemini API key is missing. Add GEMINI_API_KEY in your .env file."
            speak(msg)
            return msg

        client = genai.Client(api_key=LLM_KEY)

        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=query
        )

        if not response.text:
            return "No response from AI."

        filter_text = markdown_to_text(response.text)
        speak(filter_text)
        return filter_text

    except Exception as e:
        if "429" in str(e) or "quota" in str(e).lower():
            speak( "⚠️ AI quota exceeded. Please try again later.")
        else:
            speak( f"❌ AI error: {e}")
  

# setting model           
# Assistant name
@eel.expose
def assistantName():
    name = ASSISTANT_NAME
    return name
    
@eel.expose
def personalInfo():
    try:
        cursor.execute("SELECT * FROM info")
        results = cursor.fetchall()
        jsonArr = json.dumps(results[0])
        eel.getData(jsonArr)
        return 1    
    except:
        print("no data")


@eel.expose
def updatePersonalInfo(name, designation, mobileno, email, city):
    cursor.execute("SELECT COUNT(*) FROM info")
    count = cursor.fetchone()[0]

    if count > 0:
        # Update existing record
        cursor.execute(
            '''UPDATE info 
               SET name=?, designation=?, mobileno=?, email=?, city=?''',
            (name, designation, mobileno, email, city)
        )
    else:
        # Insert new record if no data exists
        cursor.execute(
            '''INSERT INTO info (name, designation, mobileno, email, city) 
               VALUES (?, ?, ?, ?, ?)''',
            (name, designation, mobileno, email, city)
        )

    con.commit()
    personalInfo()
    return 1



@eel.expose
def displaySysCommand():
    cursor.execute("SELECT * FROM sys_command")
    results = cursor.fetchall()
    jsonArr = json.dumps(results)
    eel.displaySysCommand(jsonArr)
    return 1


@eel.expose
def deleteSysCommand(id):
    cursor.execute("DELETE FROM sys_command WHERE id = ?", (id,))
    con.commit()


@eel.expose
def addSysCommand(key, value):
    cursor.execute(
        '''INSERT INTO sys_command VALUES (?, ?, ?)''', (None,key, value))
    con.commit()


@eel.expose
def displayWebCommand():
    cursor.execute("SELECT * FROM web_command")
    results = cursor.fetchall()
    jsonArr = json.dumps(results)
    eel.displayWebCommand(jsonArr)
    return 1


@eel.expose
def addWebCommand(key, value):
    cursor.execute(
        '''INSERT INTO web_command VALUES (?, ?, ?)''', (None, key, value))
    con.commit()


@eel.expose
def deleteWebCommand(id):
    cursor.execute("DELETE FROM web_command WHERE Id = ?", (id,))
    con.commit()


@eel.expose
def displayPhoneBookCommand():
    cursor.execute("SELECT * FROM contacts")
    results = cursor.fetchall()
    jsonArr = json.dumps(results)
    eel.displayPhoneBookCommand(jsonArr)
    return 1


@eel.expose
def deletePhoneBookCommand(id):
    cursor.execute("DELETE FROM contacts WHERE Id = ?", (id,))
    con.commit()


@eel.expose
def InsertContacts(Name, MobileNo, Email, City):
    cursor.execute(
        '''INSERT INTO contacts VALUES (?, ?, ?, ?, ?)''', (None, Name, MobileNo, Email, City))
    con.commit()    