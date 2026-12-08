# you have to install pyttsx3 of latest version used for voice from microsoft
import pyttsx3
# you have to install latest version of speech_recognition so in terminal type pip install SpeechRecognition
# you have to install pyaudio for microphone input so in terminal type pip install pyaudio becuse speechRecognisation will not work without it
import speech_recognition as sr
import eel
import time







def speak(text):
    text = str(text)
    engine = pyttsx3.init('sapi5')
    voices = engine.getProperty('voices')
    engine.setProperty('voice', voices[0].id)            # we have two voices, 0 for david and 1 for zira
    engine.setProperty('rate', 174)                      # setting up new voice rate and 174 is a standard/normal rate but by default it is 125
                                                         # print(voices)   show whatever voices are available in your system
    eel.DisplayMessage(text)                   
    engine.say(text)
   
    eel.receiverText(text)                               # it will show the text in the hood
    engine.runAndWait()                                  #it will take small small space during you speak

                                     

def takecommand():
    r = sr.Recognizer()                                  # Recognizer is a class in speech_recognition module
     
    with sr.Microphone() as source:                      # Microphone is a class in speech_recognition module
        print("Listening...")
        eel.DisplayMessage("Listening...")                                  
        r.pause_threshold = 1                                   # it will take 1 second to start listening after you stop speaking
        r.adjust_for_ambient_noise(source)                      # it will adjust the recognizer sensitivity to ambient noise

        audio = r.listen(source , 10 ,6)                        # it will listen to the audio from the microphone
    try:
        print("Recognizing...")
        eel.DisplayMessage("Recognizing...")           
        query = r.recognize_google(audio, language='en-in')       # it will recognize the audio using google speech recognition
        print(f"User said: {query}")                              # it will print the recognized text whatever you said
        eel.DisplayMessage(query) 
        time.sleep(2)                                              # it will wait for 2 second after hood show
        #speak(query)                                              # it will speak the recognized text
                                                    
    except Exception as e:
          return ""
    return query.lower()                                           # it will return the recognized text in lower case
@eel.expose                                                        # this will expose the function to javascript so that we can call it from javascript
def allCommands(message=1):


    if message == 1:
        query = takecommand()                                      # it will take the command from the user
        print(query)
        eel.senderText(query)
    else:
        query = message    
        eel.senderText(query)

    try:
       # query = takecommand()  # it will take the command from the user
        #print(query)

                                                 # it will show the hood after recognizing the text

        if query is None or query.strip() == "":
          speak("I didn't catch that.")
        else:
            query = query.lower()             # make matching case-insensitive

        if "open" in query:
            from engine.features import openCommand
            openCommand(query)

        elif "on youtube" in query:
            from engine.features import PlayYoutube
            PlayYoutube(query)
        elif "send message" in query or "phone call" in query or "video call" in query:
            from engine.features import findContact, whatsApp, makeCall ,sendMessage
            contact_no, name = findContact(query)
            if(contact_no != 0):
                speak("Which mode you want to use whatsapp or mobile")
                preferance = takecommand()
                print(preferance)

                if "mobile" in preferance:
                    if "send message" in query or "send sms" in query: 
                        speak("what message to send")
                        message = takecommand()
                        sendMessage(message,contact_no,name)
                    elif "phone call" in query:
                        makeCall(name, contact_no)
                    else:
                        speak("please try again")
                elif "whatsapp" in preferance:
                    message = ""
                    if "send message" in query:
                        message = 'message'
                        speak("what message to send")
                        query = takecommand()
                                        
                    elif "phone call" in query:
                        message = 'call'
                    else:
                        message = 'video call'
                                        
                    whatsApp(contact_no, query, message, name)
           
        elif "my location" in query or "where am i" in query or "what is my location" in query or "where are you" in query:
                 from engine.features import getLocation  # Call the function you added earlier
                 location = getLocation()
                 print("Your location is:", location)
        elif "what is the date and time" in query or "what is the date" in query or "what is the time" in query or "tell me the date and time" in query or "tell me the date" in query or "tell me the time" in query or "current time" in query or "current date" in query or "time" in query or "date" in query or "today's date" in query or "today's time" in query or "what is date" in query or "what is time" in query :
                 from engine.features import getDateTime
                 time, date = getDateTime()
                 speak(f"The current time is {time} and today's date is {date}.")         

        elif query.strip().lower() in ["hello", "hi", "hii", "hey"]:
                speak("Hello! How can I assist you today?")

        

        elif"activate how to do mode" in query:
            from engine.features import get_how_to
            speak("How to do mode activated, pleae tell me what you want to know.") 
            while True:
                speak("Please tell me what you want to know")
                how = takecommand()
                try:
                   if how is None:
                       speak("I didn't catch that, please repeat.")
                       continue

                   if "exit" in how or "stop" in how or "close" in how:
                       speak("How to do mode deactivated. You can activate it again by saying activate how to do mode.")
                       break

                   else:
                       max_results = 1
                       how_to = get_how_to(how, max_results)

                       if how_to and len(how_to) > 0:
                    # Print full steps in console
                             how_to[0].print()
                    # Read summary aloud
                             speak(how_to[0].summary)
                       else:
                             speak("I couldn’t find that on WikiHow, so I searched Google for you.")
 
                except Exception as e:
                    error_msg = f"An error occurred: {str(e)}"
                    print(error_msg)
                    speak(error_msg)
        else:
             from engine.features import geminai

             result = geminai(query)

             if "quota" in result.lower():
                 speak(result)
                 # OPTIONAL: fallback to offline AI
                  # local_ai(query)
             else:
                 speak(result)


    except:
        print("error")
        
    eel.ShowHood() 


        