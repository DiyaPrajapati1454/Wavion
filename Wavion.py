import pyttsx3
import speech_recognition as sr
from datetime import date
import time
import webbrowser
import datetime
from pynput.keyboard import Key, Controller
import pyautogui
import sys
import os
from os import listdir
from os.path import isfile, join
import smtplib
import wikipedia
import Gesture_Controller
import pygetwindow as gw
import psutil
#import Gesture_Controller_Gloved as Gesture_Controller
import app
from threading import Thread


# -------------Object Initialization---------------
today = date.today()
r = sr.Recognizer()
keyboard = Controller()
engine = pyttsx3.init('sapi5')
engine = pyttsx3.init()
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[0].id)

# ----------------Variables------------------------
file_exp_status = False
files =[]
path = ''
is_awake = True  #Bot status
current_mode = None  # Modes: None, 'presentation', 'media', 'browser'
is_muted = False
is_playing = True


# ------------------Functions----------------------
def reply(audio):
    app.ChatBot.addAppMsg(audio)

    print(audio)
    engine.say(audio)
    engine.runAndWait()


def wish():
    hour = int(datetime.datetime.now().hour)

    if hour>=0 and hour<12:
        reply("Good Morning!")
    elif hour>=12 and hour<18:
        reply("Good Afternoon!")   
    else:
        reply("Good Evening!")  
        
    reply("I am Wavion, how may I help you?")

# Set Microphone parameters
with sr.Microphone() as source:
        r.energy_threshold = 500 
        r.dynamic_energy_threshold = False
def set_mode(mode):
    global current_mode
    current_mode = mode
    if mode:
        reply(f"{mode.capitalize()} mode activated")
    else:
        reply("Mode deactivated")

def is_powerpoint_running():
    # Check if PowerPoint process is running
    for process in psutil.process_iter(['name']):
        if process.info['name'] and "POWERPNT.EXE" in process.info['name'].upper():
            return True
    return False

def start_presentation_mode():
    try:
        if is_powerpoint_running():
            # Wait a bit for PowerPoint to be ready
            time.sleep(1.5)

            # Get all PowerPoint windows
            ppt_windows = [w for w in gw.getWindowsWithTitle('PowerPoint')]

            if ppt_windows:
                window = ppt_windows[0]
                # Check if window is minimized or not active
                if window.isMinimized:
                    window.restore()
                window.activate()
                time.sleep(1)
                pyautogui.press('f5')
                reply("Presentation started successfully.")
            else:
                # Fallback: Just press F5 if window detection fails
                pyautogui.press('f5')
                reply("PowerPoint detected, starting slideshow.")
        else:
            reply("No PowerPoint window detected. Please open a presentation first.")
    except Exception as e:
        reply(f" An error occurred while starting presentation: {str(e)}")

def is_slideshow_active():
    for window in gw.getWindowsWithTitle('PowerPoint'):
        if 'Slide Show' in window.title:
            return True
    return False

def next_slide():
    if is_slideshow_active():
        pyautogui.press('right')
        reply("Next slide")
    else:
        reply("No active slideshow. Please start the presentation first.")

def previous_slide():
    if is_slideshow_active():
        pyautogui.press('left')
        reply("Previous slide")
    else:
        reply("No active slideshow. Please start the presentation first.")
# Audio to String
def record_audio(timeout=0.5):
    with sr.Microphone() as source:
        r.pause_threshold = 0.8
        voice_data = ''
        audio = r.listen(source, phrase_time_limit=5)

        try:
            voice_data = r.recognize_google(audio)
        except sr.RequestError:
            reply('Sorry my Service is down. Plz check your Internet connection')
        except sr.UnknownValueError:
            print('cant recognize')
            pass
        return voice_data.lower()
# Executes Commands (input: string)
def respond(voice_data):
    global file_exp_status, files, is_awake, path
    print(voice_data)
    # voice_data.replace('proton','')
    app.eel.addUserMsg(voice_data)

    if is_awake==False:
        if 'wake up' in voice_data:
            is_awake = True
            wish()

    # STATIC CONTROLS
    elif 'hello' in voice_data:
        wish()

    elif 'what is your name' in voice_data:
        reply('My name is Wavion!')

    elif 'current date' in voice_data:
        reply(today.strftime("%B %d, %Y"))

    elif 'current time' in voice_data:
        reply(str(datetime.datetime.now()).split(" ")[1].split('.')[0])

    elif 'search' in voice_data:
        reply('Searching for ' + voice_data.split('search')[1])
        url = 'https://google.com/search?q=' + voice_data.split('search')[1]
        try:
            webbrowser.get().open(url)
            reply('This is what I found Sir')
        except:
            reply('Please check your Internet')

    elif 'location' in voice_data:
        reply('Which place are you looking for ?')
        temp_audio = record_audio()
        app.eel.addUserMsg(temp_audio)
        reply('Locating...')
        url = 'https://google.nl/maps/place/' + temp_audio + '/&amp;'
        try:
            webbrowser.get().open(url)
            reply('This is what I found Sir')
        except:
            reply('Please check your Internet')

    elif ('bye' in voice_data) or ('by' in voice_data):
        reply("Good bye Sir! Have a nice day.")
        is_awake = False

    elif ('exit' in voice_data) or ('terminate' in voice_data):
        if Gesture_Controller.GestureController.gc_mode:
            Gesture_Controller.GestureController.gc_mode = 0
        app.ChatBot.close()
        #sys.exit() always raises SystemExit, Handle it in main loop
        sys.exit()
    elif "start presentation" in voice_data:
        start_presentation_mode()
        set_mode("presentation")
    elif "stop presentation" in voice_data:
        pyautogui.press('esc')
        set_mode(None)
        reply("Presentation stopped.")
    elif "next slide" in voice_data:
        next_slide()
    elif "previous slide" in voice_data:
        previous_slide()
    # elif "play media" in voice_data:
    #     set_mode("media")
    # elif "stop media" in voice_data:
    #     set_mode(None)
    
    # DYNAMIC CONTROLS
    elif 'launch gesture recognition' in voice_data:
        if Gesture_Controller.GestureController.gc_mode:
            reply('Gesture recognition is already active')
        else:
            gc = Gesture_Controller.GestureController()
            t = Thread(target = gc.start)
            t.start()
            reply('Launched Successfully')

    elif ('stop gesture recognition' in voice_data) or ('top gesture recognition' in voice_data):
        if Gesture_Controller.GestureController.gc_mode:
            Gesture_Controller.GestureController.gc_mode = 0
            reply('Gesture recognition stopped')
        else:
            reply('Gesture recognition is already inactive')
    
    elif 'minimize window'  in voice_data or 'minimise window' in voice_data:
        pyautogui.hotkey('win','down')
        reply('window minimized')
    
    elif 'maximize window' in voice_data or 'maximise window' in voice_data:
        pyautogui.hotkey('win','up')
        reply('window maximized')
    
    elif 'restore window' in voice_data:
        pyautogui.hotkey('win','down')
        time.sleep(0.2)
        pyautogui.hotkey('win','down')
        reply('window restored')
    
    elif 'close window' in voice_data or 'close app' in voice_data:
        pyautogui.hotkey('alt','f4')
        reply('window closed')
    
    elif 'switch window' in voice_data:
        pyautogui.hotkey('alt','tab')
        reply('window switched')
    
    elif 'show desktop' in voice_data:
        pyautogui.hotkey('win','d')
        reply('showing desktop')
    
    elif 'open notepad' in voice_data:
        os.system('notepad')
        reply('opening notepad')
    
    elif 'open calculator' in voice_data:
        os.system('calc')
        reply('opening calculator')
    
    elif 'open chrome' in voice_data:
        reply('opening chrome')
        os.startfile("C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe")
    
    elif 'screenshot' in voice_data:
        filename = f"screenshot_{int(time.time())}.png"
        pyautogui.screenshot(filename)
        reply(f'Screenshot taken and saved as {filename}')

    elif 'volume up' in voice_data:
        for i in range(5):
            pyautogui.press('volumeup')
        reply('Volume increased')

    elif 'volume down' in voice_data:
        for i in range(5):
            pyautogui.press('volumedown')
        reply('Volume decreased')

    elif 'mute' in voice_data:
        pyautogui.press('volumemute')
        reply('Volume muted')

    elif 'unmute' in voice_data:
        pyautogui.press('volumemute')
        reply('Volume unmuted')

    elif 'lock system' in voice_data or 'lock screen' in voice_data:
        reply('Locking the system')
        os.system('rundll32.exe user32.dll,LockWorkStation')

    elif 'shutdown' in voice_data:
        reply('Are you sure you want to shutdown')
        confirmation=record_audio()
        if 'yes' in confirmation:
            reply('Shutting down the system in 5 seconds')
            os.system('shutdown /s /t 5')
        else:
            reply('shutdown cancelled')

    elif 'restart' in voice_data:
        reply('Restarting the system in 5 seconds')
        os.system('shutdown /r /t 5')

    elif 'sleep' in voice_data:
        reply('Putting system to sleep')
        os.system('rundll32.exe powrprof.dll,SetSuspendState 0,1,0')
        
    elif 'copy' in voice_data:
        with keyboard.pressed(Key.ctrl):
            keyboard.press('c')
            keyboard.release('c')
        reply('Copied')
          
    elif 'page' in voice_data or 'pest'  in voice_data or 'paste' in voice_data:
        with keyboard.pressed(Key.ctrl):
            keyboard.press('v')
            keyboard.release('v')
        reply('Pasted')
        
    # File Navigation (Default Folder set to C://)
    elif 'list' in voice_data:
        counter = 0
        path = 'C://'
        files = listdir(path)
        filestr = ""
        for f in files:
            counter+=1
            print(str(counter) + ':  ' + f)
            filestr += str(counter) + ':  ' + f + '<br>'
        file_exp_status = True
        reply('These are the files in your root directory')
        app.ChatBot.addAppMsg(filestr)
        
    elif file_exp_status == True:
        counter = 0   
        if 'open' in voice_data:
            if isfile(join(path,files[int(voice_data.split(' ')[-1])-1])):
                os.startfile(path + files[int(voice_data.split(' ')[-1])-1])
                file_exp_status = False
            else:
                try:
                    path = path + files[int(voice_data.split(' ')[-1])-1] + '//'
                    files = listdir(path)
                    filestr = ""
                    for f in files:
                        counter+=1
                        filestr += str(counter) + ':  ' + f + '<br>'
                        print(str(counter) + ':  ' + f)
                    reply('Opened Successfully')
                    app.ChatBot.addAppMsg(filestr)
                    
                except:
                    reply('You do not have permission to access this folder')
                                    
        if 'back' in voice_data:
            filestr = ""
            if path == 'C://':
                reply('Sorry, this is the root directory')
            else:
                a = path.split('//')[:-2]
                path = '//'.join(a)
                path += '//'
                files = listdir(path)
                for f in files:
                    counter+=1
                    filestr += str(counter) + ':  ' + f + '<br>'
                    print(str(counter) + ':  ' + f)
                reply('ok')
                app.ChatBot.addAppMsg(filestr)             
    else: 
        reply('I am not functioned to do this !')

# ------------------Driver Code--------------------

t1 = Thread(target = app.ChatBot.start)
t1.start()

# Lock main thread until Chatbot has started
while not app.ChatBot.started:
    time.sleep(0.5)

wish()
voice_data = None
while True:
    if app.ChatBot.isUserInput():
        print("taking user input")
        #take input from GUI
        voice_data = app.ChatBot.popUserInput()
        print(voice_data)
    else:
        #take input from Voice
        # print("Record audio")
        voice_data = record_audio()
        # print("Voice input found")

    #process voice_data
    if voice_data:
        # print('Data found ',voice_data)
        try:
            #Handle sys.exit()
            respond(voice_data)
        except SystemExit:
            reply("Exit Successfull")
            break
        except:
            #some other exception got raised
            print("EXCEPTION raised while closing.") 
            break
        

