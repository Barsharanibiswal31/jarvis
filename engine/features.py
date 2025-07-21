from playsound import playsound
import eel
print("playsound imported successfully!")

@eel.expose
# playing assisant 
def playAssistantSound():
    music_dir="www\\assets\\audio\\start_sound.mp3"
    playsound(music_dir)