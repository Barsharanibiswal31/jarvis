import os
import eel
from engine.features import *
from engine.command import *
from engine.auth import recoganize

def start():
    
    eel.init("www")
    playAssistantSound()
    @eel.expose
    def init():
        eel.hideLoader()
        eel.setAppState("auth", "Face Authentication")
        speak("Ready for Face Authentication")
        flag = recoganize.AuthenticateFace()
        if flag == 1:
            eel.hideFaceAuth()
            eel.setAppState("success", "Verified")
            speak("Face Authentication Successful")
            eel.hideFaceAuthSuccess()
            speak("Hello, Welcome to Vikasit AI, How can I help you?")
            eel.hideStart()
            eel.setAppState("ready", "Online")
            playAssistantSound()
        else:
            eel.setAppState("error", "Auth Failed")
            eel.showFaceAuthFailed()
            speak("Face Authentication Failed")

    @eel.expose
    def retryFaceAuth():
        init()
                
                      
    os.system('start msedge.exe --app="http://localhost:8000/index.html"')

    eel.start('index.html', mode=None, host='localhost', block=True)    

