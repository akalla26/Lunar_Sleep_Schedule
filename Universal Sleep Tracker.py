# Importing the necessary modules
import os
import sys
import ctypes
import pathlib
import csv
import matplotlib
import matplotlib.dates as mdates
from matplotlib.backends.backend_qtagg import FigureCanvas
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure
from pathlib import Path
from io import StringIO
from datetime import datetime, timezone, timedelta, date, time
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtWidgets import QApplication, QLabel, QWidget
from datetime import datetime, UTC
from PySide6.QtWidgets import QMainWindow, QPushButton, QInputDialog, QLineEdit, QGroupBox, QDateEdit, QDateTimeEdit, QCalendarWidget, QTextEdit, QVBoxLayout
from PySide6.QtCore import Qt, QDateTime, QDate, QTime, QTimeZone, QByteArray
from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QLabel, QMainWindow, QMenuBar,
    QPushButton, QSizePolicy, QStatusBar, QWidget, QTimeEdit, QSplashScreen)
import sys
import numpy as np
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)
from matplotlib.backends.backend_qtagg import (
    FigureCanvasQTAgg as FigureCanvas,
    NavigationToolbar2QT as NavigationToolbar,
)
from matplotlib.figure import Figure

# File path and file data
# The normal text file is simply to hold immediate data while the csv holds long term stuff
filePath = os.path.join(str(pathlib.Path(__file__).parent.resolve()), "data.txt")
filePathCSV = os.path.join(str(pathlib.Path(__file__).parent.resolve()), "data_csv.csv")
fileData = ""
fileDataCSV = ""

# Stores the data for the current time
currDateTime = 0

# Stores the basic data for the user
# These values are placeholders, their proper values are derived from the save file
# In order: fatigue score, 0 >= fatigueScore >= 100, higher indicates more fatigue
# Time to sleep, time to wake, target time, last slept, time slept, starting day
# When sleep is recorded, and it starts on a new day, hrSlept and minSlept are wiped and replaced with the new values
fatigueScore = 0
timeToSleep = time(0,0,0)
timeToWake = time(0,0,0)
hrTarget = 0
minTarget = 0
lastSleptTime = datetime(1, 1, 1)
hrSlept = 0
minSlept = 0
firstDate = 0

# Related to override information
# These are also saved in the save file
overrideStartDate = ""
overrideEndDate = ""
overrideOffsets = [0, 0]

# These values are not associated with sleep timings, rather they are centered around recommendations
# Because recommendations are time sensitive and don't need to be saved between sessions, they aren't saved to a file
shouldExercise = False
shouldSleep = False
shouldNap = False
canEat = False
canHaveCaffiene = False
canTakeSleepMeds = False
canHaveLight = False
canNap = False

isSleeping = False
fifteen_minutes_before_sleep = False
two_hours_before_sleep = False
eight_hours_after_sleep = False
awake = False

# Sets up the ui
app = QApplication(sys.argv)
widget = QtWidgets.QStackedWidget()
main_window = ""
stats_window = ""
log_window = ""
override_window = ""
recommendation_window = ""
advanced_stats_window = ""

# Stores the images 
splashDir = ""
icoDir = ""

# Does a thing
myappid = "Aryan Kalla.Universal Sleep Tracker.Universal Sleep Tracker.0.2.0"  # Arbitrary unique string
ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)

# Writes the data into the file
def Write_Data():
    
    global firstDate, fatigueScore, timeToSleep, timeToWake, hrTarget, minTarget, minSlept, hrSlept, lastSleptTime, overrideStartDate, overrideEndDate, overrideOffsets
    
    Remove_Protection()
    
    fileData = open(filePath, "w", encoding="utf-8")

    fileData.write(f"Starting Date: {firstDate.month}/{firstDate.day}/{firstDate.year}\n")
    fileData.write(f"Fatigue Score: {fatigueScore}\n")
    fileData.write(f"Recommended Sleep Time: {timeToSleep.hour}:{timeToSleep.minute:02d}\n")
    fileData.write(f"Recommended Wake Time: {timeToWake.hour}:{timeToWake.minute:02d}\n")
    fileData.write(f"Sleep duration in mins: {hrTarget * 60 + minTarget}\n")                    
    fileData.write(f"Time slept: {hrSlept * 60 + minSlept}\n")               
    fileData.write(f"Last slept: {lastSleptTime.hour}:{lastSleptTime.minute:02d}:{lastSleptTime.second:02d} {lastSleptTime.month}/{lastSleptTime.day}/{lastSleptTime.year}\n")

    if type(overrideStartDate) == str:
        fileData.write(f"Override start: 1/1/1\n")

    else:
        fileData.write(f"Override start: {overrideStartDate.month}/{overrideStartDate.day}/{overrideStartDate.year}\n")

    if type(overrideEndDate) == str:
        fileData.write(f"Override end: 1/1/1\n")

    else:
        fileData.write(f"Override end: {overrideEndDate.month}/{overrideEndDate.day}/{overrideEndDate.year}\n")    

    if type(overrideOffsets) == str:
        fileData.write(f"Override offset: 0,0")

    else:
        fileData.write(f"Override offset: {overrideOffsets[0]},{overrideOffsets[1]}")
            
    fileData.close()
    Add_Protection()

# Loads the data from the file
def Load_Data():
     
    global firstDate, fatigueScore, timeToSleep, timeToWake, hrTarget, minTarget, minSlept, hrSlept, lastSleptTime, overrideStartDate, overrideEndDate, overrideOffsets
    global shouldExercise, shouldNap, shouldSleep, canTakeSleepMeds, canHaveLight, canHaveCaffiene, canEat, canNap
    global isSleeping, fifteen_minutes_before_sleep, two_hours_before_sleep, eight_hours_after_sleep, awake

    Remove_Protection()
    fileData = open(filePath, "r", encoding="utf-8")
    line = fileData.readline()
    index = 0

    # Reads data and initializes it
    while line:
        
        # Gets the starting date
        if index == 0:

            newLine = line.split(" ")
            splitLine = newLine[-1].split("/")
            firstDate = datetime(int(splitLine[2]), int(splitLine[0]), int(splitLine[1]))

        # Gets the fatigue score
        elif index == 1:

            newLine = line.split(" ")
            fatigueScore = int(newLine[2])        

        # Gets the sleep start time
        elif index == 2:

            newLine = line.split(" ")
            splitLine = newLine[-1].split(":")        
            timeToSleep = time(int(splitLine[0]), int(splitLine[1]), 0)

        # Gets the sleep end time
        elif index == 3:

            newLine = line.split(" ")
            splitLine = newLine[-1].split(":")
            timeToWake = time(int(splitLine[0]), int(splitLine[1]), 0)

        # Gets the target sleep time
        elif index == 4:

            newLine = line.split(" ")
            minTarget = int(newLine[-1]) % 60
            hrTarget = int(newLine[-1]) // 60
            
            if (timeToSleep > timeToWake):
                timeToWakeDate = datetime(currDateTime.year, currDateTime.month, currDateTime.day + 1, timeToWake.hour, timeToWake.minute)
                timeToSleepDate = datetime(currDateTime.year, currDateTime.month, currDateTime.day, timeToSleep.hour, timeToSleep.minute)
                diff = timeToWakeDate - timedelta(timeToSleepDate.day, 0, 0, 0, timeToSleepDate.minute, timeToSleepDate.hour, 0)
                minTarget = diff.minute
                hrTarget = diff.hour            
            
            else:
                timeToWakeDate = datetime(currDateTime.year, currDateTime.month, currDateTime.day, timeToWake.hour, timeToWake.minute)
                timeToSleepDate = datetime(currDateTime.year, currDateTime.month, currDateTime.day, timeToSleep.hour, timeToSleep.minute)
                diff = timeToWakeDate - timedelta(timeToSleepDate.day, 0, 0, 0, timeToSleepDate.minute, timeToSleepDate.hour, 0)
                minTarget = diff.minute
                hrTarget = diff.hour
                
        # Gets the time slept
        elif index == 5:

            newLine = line.split(" ")
            minSlept = int(newLine[-1]) % 60
            hrSlept = int(newLine[-1]) // 60
            
        # Gets the time slept
        elif index == 6:
                    
            newLine = line.split(": ")
            newLine = newLine[1]
            newLine = newLine.split(" ")
            timeLine = newLine[0].split(":")
            dateLine = newLine[1].split("/")

            lastSleptTime = datetime(int(dateLine[2]), int(dateLine[0]), int(dateLine[1]), int(timeLine[0]), int(timeLine[1]), int(timeLine[2]))

        # Gets override
        elif index == 7:

            newLine = line.split(": ")
            dateLine = newLine[1].split("/")
            dateLine[2] = dateLine[2].split("\n")
            dateLine[0] = int(dateLine[0])
            dateLine[1] = int(dateLine[1])
            dateLine[2] = int(dateLine[2][0])
            overrideStartDate = datetime(int(dateLine[2]), int(dateLine[0]), int(dateLine[1]))

        # Gets override
        elif index == 8:

            newLine = line.split(": ")
            dateLine = newLine[1].split("/")
            dateLine[2] = dateLine[2].split("\n")
            dateLine[0] = int(dateLine[0])
            dateLine[1] = int(dateLine[1])
            dateLine[2] = int(dateLine[2][0])
            overrideEndDate = datetime(int(dateLine[2]), int(dateLine[0]), int(dateLine[1]))

        # Gets override
        elif index == 9:

            newLine = line.split(": ")
            newLine = newLine[1].split(",")
            
            if currDateTime.date() >= overrideStartDate.date() and currDateTime.date() <= overrideEndDate.date():
            
                overrideOffsets[0] = int(newLine[0])
                overrideOffsets[1] = int(newLine[1])
                
            else:
                
                overrideOffsets[0] = 0
                overrideOffsets[1] = 0

        line = fileData.readline()
        index += 1

    fileData.close()

    Add_Protection()

    # These local methods are inteded to give recommendations based on the time
    
    # When the user should be sleeping
    def Sleep_Time():
    
        global shouldExercise, shouldNap, shouldSleep, canTakeSleepMeds, canHaveLight, canHaveCaffiene, canEat, canNap
        global isSleeping, fifteen_minutes_before_sleep, two_hours_before_sleep, eight_hours_after_sleep, awake
        
        shouldSleep = True
        shouldNap = False
        shouldExercise = False
        canNap = False
        canEat = False
        canHaveCaffiene = False
        canHaveLight = False
        canTakeSleepMeds = True        

        isSleeping = True
        fifteen_minutes_before_sleep = False
        two_hours_before_sleep = False
        eight_hours_after_sleep = False
        awake = False

    # When the user is fully awake
    def Fully_Awake():
    
        global shouldExercise, shouldNap, shouldSleep, canTakeSleepMeds, canHaveLight, canHaveCaffiene, canEat, canNap
        global isSleeping, fifteen_minutes_before_sleep, two_hours_before_sleep, eight_hours_after_sleep, awake

        shouldSleep = False
        shouldNap = False
        shouldExercise = True
        canNap = True
        canEat = True
        canHaveCaffiene = True
        canHaveLight = True
        canTakeSleepMeds = False    

        isSleeping = False
        fifteen_minutes_before_sleep = False
        two_hours_before_sleep = False
        eight_hours_after_sleep = False
        awake = True

    # User is still awake, but its too late for caffiene
    def After_Eight_Hours():
    
        global shouldExercise, shouldNap, shouldSleep, canTakeSleepMeds, canHaveLight, canHaveCaffiene, canEat, canNap
        global isSleeping, fifteen_minutes_before_sleep, two_hours_before_sleep, eight_hours_after_sleep, awake
        
        shouldSleep = False
        shouldNap = False
        shouldExercise = True
        canNap = True
        canEat = True
        canHaveCaffiene = False
        canHaveLight = True
        canTakeSleepMeds = False

        isSleeping = False
        fifteen_minutes_before_sleep = False
        two_hours_before_sleep = False
        eight_hours_after_sleep = True
        awake = False

    # User is supposed to be sleeping soon, two hours before sleep
    def Two_Hours_Before():
    
        global shouldExercise, shouldNap, shouldSleep, canTakeSleepMeds, canHaveLight, canHaveCaffiene, canEat, canNap
        global isSleeping, fifteen_minutes_before_sleep, two_hours_before_sleep, eight_hours_after_sleep, awake

        shouldSleep = False
        shouldNap = False
        shouldExercise = False
        canNap = False
        canEat = True
        canHaveCaffiene = False
        canHaveLight = True
        canTakeSleepMeds = False    

        isSleeping = False
        fifteen_minutes_before_sleep = False
        two_hours_before_sleep = True
        eight_hours_after_sleep = False
        awake = False

    # User sleeps soon
    def Fifteen_Minutes_Before():
    
        global shouldExercise, shouldNap, shouldSleep, canTakeSleepMeds, canHaveLight, canHaveCaffiene, canEat, canNap
        global isSleeping, fifteen_minutes_before_sleep, two_hours_before_sleep, eight_hours_after_sleep, awake

        shouldSleep = True
        shouldNap = False
        shouldExercise = False
        canNap = False
        canEat = False
        canHaveCaffiene = False
        canHaveLight = False
        canTakeSleepMeds = True    

        isSleeping = False
        fifteen_minutes_before_sleep = True
        two_hours_before_sleep = False
        eight_hours_after_sleep = False
        awake = False

    # Sleep times that adjusts to the offsets
    timeToSleepOffsetted = (datetime.combine(currDateTime.date(), timeToSleep) + timedelta(0, 0, overrideOffsets[0] % 60, overrideOffsets[0] // 60))
    timeToWakeOffsetted = (datetime.combine(currDateTime.date(), timeToWake) + timedelta(0, 0, overrideOffsets[1] % 60, overrideOffsets[1] // 60))
    
    timeToSleepOffsetted = time(timeToSleepOffsetted.hour, timeToSleepOffsetted.minute, 0)
    timeToWakeOffsetted = time(timeToWakeOffsetted.hour, timeToWakeOffsetted.minute, 0)

    if timeToSleepOffsetted > timeToWakeOffsetted: # Cases where the user sleeps and wakes on seperate days, like 11PM to 7AM

        timeLeftTillSleep = datetime.combine(currDateTime.date(), timeToSleepOffsetted) - timedelta(days=0, seconds=currDateTime.second, minutes=currDateTime.minute, hours=currDateTime.hour)
        timeLeftTillSleep = time(timeLeftTillSleep.hour, timeLeftTillSleep.minute, timeLeftTillSleep.second) # Calulates how long the user has until its time for them to sleep

        timeSinceWake = currDateTime - timedelta(days=0, seconds=0, minutes=timeToWakeOffsetted.minute, hours=timeToWakeOffsetted.hour)
        timeSinceWake = time(timeSinceWake.hour, timeSinceWake.minute, timeSinceWake.second) # Calulates how long the user has been awake

        if timeToSleepOffsetted < currDateTime.time() or currDateTime.time() < timeToWake: # This is during the time the user should be sleeping
            Sleep_Time()

        elif (timeLeftTillSleep.hour) * 60 + timeLeftTillSleep.minute <= 15: # 15 minutes before they sleep
            Fifteen_Minutes_Before()

        elif (timeLeftTillSleep.hour) * 60 + timeLeftTillSleep.minute <= 120: # 2 hours before sleep
            Two_Hours_Before()

        elif timeSinceWake.hour * 60 > 480: # After the user has been awake for 8+ hours
            After_Eight_Hours()

        else:
            Fully_Awake()

    else: # Cases where the user sleeps and wakes the same day, like 12AM to 8AM

        timeLeftTillSleep = datetime.combine(currDateTime.date(), timeToSleepOffsetted) - timedelta(days=0, seconds=currDateTime.second, minutes=currDateTime.minute, hours=currDateTime.hour)
        timeLeftTillSleep = time(timeLeftTillSleep.hour, timeLeftTillSleep.minute, timeLeftTillSleep.second) # Calulates how long the user has until its time for them to sleep

        timeSinceWake = (currDateTime + timedelta(days=1)) - timedelta(days=0, seconds=0, minutes=timeToWakeOffsetted.minute, hours=timeToWakeOffsetted.hour)
        timeSinceWake = time(timeSinceWake.hour, timeSinceWake.minute, timeSinceWake.second) # Calulates how long the user has been awake
        
        if timeToSleepOffsetted < currDateTime.time() < timeToWake: # This is during the time where the user should be sleeping
            Sleep_Time()

        elif (timeLeftTillSleep.hour) * 60 + timeLeftTillSleep.minute <= 15: # 15 minutes before they sleep
            Fifteen_Minutes_Before()

        elif (timeLeftTillSleep.hour) * 60 + timeLeftTillSleep.minute <= 120: # 2 hours before sleep
            Two_Hours_Before()

        elif timeSinceWake.hour * 60 > 480: # After the user has been awake for 8+ hours (NOT FINISHED YET!)
            After_Eight_Hours()

        else:
            Fully_Awake()
     
    # If at any point the user's fatigue score is calculated to be too low, they are allowed to nap if it isn't too close to sleeping time
    if canNap and fatigueScore > 50:
        shouldNap = True

def Reset_Data():
                
    global firstDate, fatigueScore, timeToSleep, minToSleep, timeToWake, hrTarget, minTarget, minSlept, hrSlept, lastSleptTime, overrideStartDate, overrideEndDate, overrideOffsets
    global shouldExercise, shouldNap, shouldSleep, canTakeSleepMeds, canHaveLight, canHaveCaffiene, canEat, canNap
    global isSleeping, fifteen_minutes_before_sleep, two_hours_before_sleep, eight_hours_after_sleep, awake
    Load_Data()
    Write_Data()

# Main window class, this is where the user will be able to interact with the program
class UI_MainWindow(QMainWindow):
    
    def __init__(self):
        
        super(UI_MainWindow, self).__init__()
        self.setWindowTitle("Universal Sleep Tracker")
        self.setGeometry(200, 200, 800, 600)
        self.setupUi(self)
        
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(800, 600)
        MainWindow.setMinimumSize(QSize(800, 600))
        MainWindow.setMaximumSize(QSize(800, 600))
        MainWindow.setAutoFillBackground(False)
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.title = QLabel(self.centralwidget)
        self.title.setObjectName(u"title")
        self.title.setGeometry(QRect(50, 50, 300, 30))
        self.logButton = QPushButton(self.centralwidget)
        self.logButton.setObjectName(u"logButton")
        self.logButton.setGeometry(QRect(50, 100, 150, 30))
        self.recButton = QPushButton(self.centralwidget)
        self.recButton.setObjectName(u"recButton")
        self.recButton.setGeometry(QRect(50, 150, 150, 30))
        self.statsButton = QPushButton(self.centralwidget)
        self.statsButton.setObjectName(u"statsButton")
        self.statsButton.setGeometry(QRect(50, 200, 150, 30))
        self.overrideButton = QPushButton(self.centralwidget)
        self.overrideButton.setObjectName(u"overrideButton")
        self.overrideButton.setGeometry(QRect(50, 250, 150, 30))
        MainWindow.setCentralWidget(self.centralwidget)
        self.menubar = QMenuBar(MainWindow)
        self.menubar.setObjectName(u"menubar")
        self.menubar.setGeometry(QRect(0, 0, 800, 33))
        MainWindow.setMenuBar(self.menubar)
        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)
    
        self.logButton.clicked.connect(self.enter_sleep_log)
            
        self.recButton.clicked.connect(self.recommend)
        
        self.statsButton.clicked.connect(self.show_stats)
        
        self.overrideButton.clicked.connect(self.override)
        
    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"MainWindow", None))
        self.title.setText(QCoreApplication.translate("MainWindow", u"Universal Sleep Tracker", None))
        self.logButton.setText(QCoreApplication.translate("MainWindow", u"Log Sleep", None))
        self.recButton.setText(QCoreApplication.translate("MainWindow", u"Show Recommendations", None))
        self.statsButton.setText(QCoreApplication.translate("MainWindow", u"Show Stats", None))
        self.overrideButton.setText(QCoreApplication.translate("MainWindow", u"Override", None))

    def enter_sleep_log(self):
        global widget
        
        widget.setCurrentIndex(2)  # Switch to the log window
        
        if type(log_window) is QLabel:
            log_window.notif.setText("Error: Sleep start time must be before sleep end time on the same day.")
        
    def override(self):
        global widget
        
        widget.setCurrentIndex(3)

    def recommend(self):
        global widget

        widget.setCurrentIndex(4)
    
    def show_stats(self):
        
        global widget
        
        widget.setCurrentIndex(1)  # Switch to the stats window
        
        if type(stats_window) is QLabel:
            stats_window.update_stats()
    
    def closeEvent(self, event):
        pass # Possibly does something when the window is closed, like saving data or cleaning up resources

# Stats window, shows the stats of the user
class Stats_Window(QMainWindow):
    
    def __init__(self):
        
        super(Stats_Window, self).__init__()
        self.setWindowTitle("Stats")
        self.setGeometry(200, 200, 800, 600)
        self.setupUi(self)
        
    def update_stats(self):
        
        Update_Time()
        Remove_Protection()

        Reset_Data()

        fileData = open(filePath, "r", encoding="utf-8")
        line = fileData.readline()

        index = 0

        # Reads data and initializes it
        while line:

            if index == 1:
                
                self.fatigue.setText(f"Fatigue Score: {fatigueScore}")
            
            if index == 2:
                
                if int(overrideOffsets[0] % 60) + timeToSleep.minute >= 60:
                    self.recSleep.setText(f"Recommended Sleep Time: {(timeToSleep.hour + int(overrideOffsets[0] / 60) + ((int(overrideOffsets[0] % 60) + timeToSleep.minute)//60)) % 24}:{(int(overrideOffsets[0] % 60) + timeToSleep.minute) % 60:02d}")            
                
                else:
                    self.recSleep.setText(f"Recommended Sleep Time: {(timeToSleep.hour + int(overrideOffsets[0] / 60))}:{int(overrideOffsets[0] % 60) + timeToSleep.minute:02d}")
                
            if index == 3:
                
                if int(overrideOffsets[1] % 60) + timeToWake.minute >= 60:
                    self.recWake.setText(f"Recommended Wake Time: {(timeToWake.hour + int(overrideOffsets[1] / 60) + ((int(overrideOffsets[1] % 60) + timeToWake.minute)//60)) % 24}:{(int(overrideOffsets[1] % 60) + timeToWake.minute) % 60:02d}")
                
                else:
                    self.recWake.setText(f"Recommended Wake Time: {(timeToWake.hour + int(overrideOffsets[1] / 60))}:{int(overrideOffsets[1] % 60) + timeToWake.minute:02d}")

            if index == 4:
                
                self.targetSleep.setText(f"Sleep target: {hrTarget}:{minTarget:02d}")
            
            if index == 5:
                
                self.sleepDuration.setText(f"Time slept: {hrSlept}:{minSlept:02d}")
            
            if index == 6:
                                
                self.lastSlept.setText(f"Last Slept: {lastSleptTime.hour}:{lastSleptTime.minute:02d} {lastSleptTime.month}/{lastSleptTime.day}/{lastSleptTime.year}")
            
            line = fileData.readline()
            index += 1

        fileData.close()
        Add_Protection()
        
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(800, 600)
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.title = QLabel(self.centralwidget)
        self.title.setObjectName(u"title")
        self.title.setGeometry(QRect(50, 50, 200, 30))
        font = QFont()
        font.setPointSize(15)
        self.title.setFont(font)
        self.fatigue = QLabel(self.centralwidget)
        self.fatigue.setObjectName(u"fatigue")
        self.fatigue.setGeometry(QRect(50, 115, 200, 30))
        self.recSleep = QLabel(self.centralwidget)
        self.recSleep.setObjectName(u"recSleep")
        self.recSleep.setGeometry(QRect(50, 175, 200, 30))
        self.recWake = QLabel(self.centralwidget)
        self.recWake.setObjectName(u"recWake")
        self.recWake.setGeometry(QRect(50, 235, 200, 30))
        self.targetSleep = QLabel(self.centralwidget)
        self.targetSleep.setObjectName(u"targetSleep")
        self.targetSleep.setGeometry(QRect(50, 295, 200, 30))
        self.sleepDuration = QLabel(self.centralwidget)
        self.sleepDuration.setObjectName(u"sleepDuration")
        self.sleepDuration.setGeometry(QRect(50, 355, 200, 30))
        self.exit = QPushButton(self.centralwidget)
        self.exit.setObjectName(u"exit")
        self.exit.setGeometry(QRect(50, 500, 150, 30))
        self.lastSlept = QLabel(self.centralwidget)
        self.lastSlept.setObjectName(u"lastSlept")
        self.lastSlept.setGeometry(QRect(50, 415, 200, 30))
        MainWindow.setCentralWidget(self.centralwidget)
        self.menubar = QMenuBar(MainWindow)
        self.menubar.setObjectName(u"menubar")
        self.menubar.setGeometry(QRect(0, 0, 800, 33))
        MainWindow.setMenuBar(self.menubar)
        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)
        self.advancedStats = QPushButton(MainWindow)
        self.advancedStats.setObjectName(u"advancedStats")
        self.advancedStats.setGeometry(QRect(600, 500, 150, 30))

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)
        self.update_stats()
        self.exit.clicked.connect(self.back_to_main)
        self.advancedStats.clicked.connect(self.adv_stats)
        
    def back_to_main(self):
        global widget
        widget.setCurrentIndex(0)  # Switch back to the main window

    def adv_stats(self):
        global widget, advanced_stats_window
        widget.setCurrentIndex(5)
        advanced_stats_window.graph_window.show()

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"MainWindow", None))
        self.title.setText(QCoreApplication.translate("MainWindow", u"Stats", None))
        self.fatigue.setText(QCoreApplication.translate("MainWindow", u"Stats", None))
        self.recSleep.setText(QCoreApplication.translate("MainWindow", u"Stats", None))
        self.recWake.setText(QCoreApplication.translate("MainWindow", u"Stats", None))
        self.sleepDuration.setText(QCoreApplication.translate("MainWindow", u"Stats", None))
        self.lastSlept.setText(QCoreApplication.translate("MainWindow", u"Stats", None))
        self.exit.setText(QCoreApplication.translate("MainWindow", u"Exit", None))
        self.advancedStats.setText(QCoreApplication.translate("MainWindow", u"Advanced Stats", None))
    # retranslateUi

# Logs the sleep data, this is where the user will enter when they slept and when they woke up
class Log_Window(QMainWindow):
    
    def __init__(self):
        
        super(Log_Window, self).__init__()
        self.setWindowTitle("Log Sleep Data")
        self.setGeometry(200, 200, 800, 600)
        self.setupUi(self)
                
    def setupUi(self, MainWindow):
        
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(800, 600)
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.title = QLabel(self.centralwidget)
        self.title.setObjectName(u"title")
        self.title.setGeometry(QRect(50, 50, 300, 30))
        font = QFont()
        font.setPointSize(15)
        self.title.setFont(font)
        self.logSleep = QPushButton(self.centralwidget)
        self.logSleep.setObjectName(u"logSleep")
        self.logSleep.setGeometry(QRect(50, 450, 150, 30))
        palette = QPalette()
        brush = QBrush(QColor(5, 77, 0, 255))
        brush.setStyle(Qt.BrushStyle.SolidPattern)
        palette.setBrush(QPalette.ColorGroup.Active, QPalette.ColorRole.Button, brush)
        palette.setBrush(QPalette.ColorGroup.Inactive, QPalette.ColorRole.Button, brush)
        palette.setBrush(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Button, brush)
        self.logSleep.setPalette(palette)
        self.cancelLog = QPushButton(self.centralwidget)
        self.cancelLog.setObjectName(u"cancelLog")
        self.cancelLog.setGeometry(QRect(50, 500, 150, 30))
        palette1 = QPalette()
        brush1 = QBrush(QColor(240, 0, 4, 255))
        brush1.setStyle(Qt.BrushStyle.SolidPattern)
        palette1.setBrush(QPalette.ColorGroup.Active, QPalette.ColorRole.Button, brush1)
        palette1.setBrush(QPalette.ColorGroup.Inactive, QPalette.ColorRole.Button, brush1)
        palette1.setBrush(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Button, brush1)
        self.cancelLog.setPalette(palette1)
        self.sleepStartTitle = QLabel(self.centralwidget)
        self.sleepStartTitle.setObjectName(u"sleepStartTitle")
        self.sleepStartTitle.setGeometry(QRect(50, 110, 300, 30))
        font1 = QFont()
        font1.setPointSize(9)
        self.sleepStartTitle.setFont(font1)
        self.sleepEndTitle = QLabel(self.centralwidget)
        self.sleepEndTitle.setObjectName(u"sleepEndTitle")
        self.sleepEndTitle.setGeometry(QRect(480, 110, 300, 30))
        self.sleepEndTitle.setFont(font1)
        self.notif = QLabel(self.centralwidget)
        self.notif.setObjectName(u"notif")
        self.notif.setGeometry(QRect(510, 430, 200, 100))
        self.notif.setWordWrap(True)
        self.sleepStartLogDate = QCalendarWidget(self.centralwidget)
        self.sleepStartLogDate.setObjectName(u"sleepStartLogDate")
        self.sleepStartLogDate.setGeometry(QRect(50, 210, 256, 192))
        self.sleepEndLogDate = QCalendarWidget(self.centralwidget)
        self.sleepEndLogDate.setObjectName(u"sleepEndLogDate")
        self.sleepEndLogDate.setGeometry(QRect(480, 210, 256, 192))
        self.sleepStartLogTime = QTimeEdit(self.centralwidget)
        self.sleepStartLogTime.setObjectName(u"sleepStartLogTime")
        self.sleepStartLogTime.setGeometry(QRect(50, 160, 150, 30))
        self.sleepEndLogTime = QTimeEdit(self.centralwidget)
        self.sleepEndLogTime.setObjectName(u"sleepEndLogTime")
        self.sleepEndLogTime.setGeometry(QRect(480, 160, 150, 30))
        MainWindow.setCentralWidget(self.centralwidget)
        self.menubar = QMenuBar(MainWindow)
        self.menubar.setObjectName(u"menubar")
        self.menubar.setGeometry(QRect(0, 0, 800, 33))
        MainWindow.setMenuBar(self.menubar)
        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)
        
        self.logSleep.clicked.connect(self.log_sleep)
        
        self.cancelLog.clicked.connect(self.back_to_main)
        
    # setupUi
    
    def log_sleep(self):
        
        global lastSleptTime, hrSlept, minSlept, fatigueScore
        
        # Create a timezone using an IANA text ID
        tz_id = QByteArray(b"Europe/Paris")
        time_zone = QTimeZone(tz_id)
        
        sleep_start = self.sleepStartLogDate.selectedDate()
        sleep_start_time = self.sleepStartLogTime.time().toPython().replace(tzinfo=timezone.utc)
        sleep_start = datetime(sleep_start.year(), sleep_start.month(), sleep_start.day(), sleep_start_time.hour, sleep_start_time.minute, 0)
        
        sleep_end = self.sleepEndLogDate.selectedDate()
        sleep_end_time = self.sleepEndLogTime.time().toPython().replace(tzinfo=timezone.utc)
        sleep_end = datetime(sleep_end.year(), sleep_end.month(), sleep_end.day(), sleep_end_time.hour, sleep_end_time.minute, 0)

        qsleep_start = QDateTime(sleep_start.year, sleep_start.month, sleep_start.day, sleep_start.hour, sleep_start.minute, 0)
        qsleep_end = QDateTime(sleep_end.year, sleep_end.month, sleep_end.day, sleep_end.hour, sleep_end.minute, 0)

        sleep_start_adjusted = QDateTime(qsleep_start).toTimeZone(time_zone)
        sleep_end_adjusted = QDateTime(qsleep_end).toTimeZone(time_zone)
        
        Update_Time()  # Update the current time to ensure we have the latest time for validation
        
        if (sleep_start >= sleep_end):
            self.notif.setText("Error: Sleep start time must be before sleep end time.")
            self.notif.setStyleSheet("color: red;")
            return
        
        elif sleep_start_adjusted.secsTo(sleep_end_adjusted) >= 24 * 3600:
            self.notif.setText("Error: Sleep duration cannot be 24 hours or more.")
            self.notif.setStyleSheet("color: red;")
            return
        
        elif (sleep_start_adjusted > currDateTime) or (sleep_end_adjusted > currDateTime):
            self.notif.setText("Error: Sleep times cannot be in the future.")
            self.notif.setStyleSheet("color: red;")
            return
        
        elif (sleep_start_adjusted < lastSleptTime) or (sleep_end_adjusted < lastSleptTime):
            self.notif.setText("Error: Sleep times cannot be before the last slept time. (Last slept: " + str(lastSleptTime.hour) + ":" + str(f"{lastSleptTime.minute:02d}") + " " + str(lastSleptTime.month) + "/" + str(lastSleptTime.day) + "/" + str(lastSleptTime.year) + ")")
            self.notif.setStyleSheet("color: red;")
            return
        
        elif (sleep_start == sleep_end):
            self.notif.setText("Error: Sleep start and end times cannot be the same.")
            self.notif.setStyleSheet("color: red;")
            return
        
        elif (sleep_start.date() == sleep_end.date()) and (sleep_start.time() > sleep_end.time()):
            self.notif.setText("Error: Sleep start time must be before sleep end time on the same day.")
            self.notif.setStyleSheet("color: red;")
            return
        
        else:
            
            self.notif.setText("Successfully logged!")
            self.notif.setStyleSheet("color: green;")
                 
            if (lastSleptTime.date() == sleep_end.date()):                
                
                lastSleptTime = sleep_end
                hrSlept += (sleep_end - sleep_start).seconds // 3600
                minSlept += ((sleep_end - sleep_start).seconds % 3600) // 60

                Remove_Protection()

                with open(filePathCSV, 'a', newline='') as csvfile:
                    row = [sleep_start.date(), sleep_start.time(), sleep_end.time(), ((sleep_end - sleep_start).seconds // 60), minSlept + (hrSlept * 60), fatigueScore]
                    fileDataCSV = csv.DictWriter(csvfile, fieldnames=row)
                    fileDataCSV.writeheader()

                Add_Protection()
                
                Write_Data()
                Load_Data()
                stats_window.update_stats()
                
            else:

                if (sleep_start.date() - lastSleptTime.date()).days > 1:

                    daysMissed = (sleep_start.date() - lastSleptTime.date()).days - 1
                    sleepMissed = daysMissed * (minTarget + hrTarget * 60)
                    fatigueScore += sleepMissed // 15
                                                
                lastSleptTime = sleep_end
                
                hrSlept += (sleep_end - sleep_start).seconds // 3600
                minSlept += ((sleep_end - sleep_start).seconds % 3600) // 60

                hrDiff = hrSlept - hrTarget
                minDiff = minSlept - minTarget
                
                # Limits on fatigue score, it cannot go below 0 or above 100
                # The fatigue score is calculated based on the difference between the actual sleep duration and the target sleep duration
                                    
                if (hrDiff == 0):
                    if (minDiff == 0):
                        fatigueScore -= 0  # No change in fatigue score if the sleep duration matches the target duration
                    else:
                        fatigueScore -= minDiff // 15  # Each 15 minutes of difference changes the fatigue score by 1 point
                    
                fatigueScore -= (hrDiff * 60 + minDiff) // 15  # Each 15 minutes of difference changes the fatigue score by 1 point
                
                if (fatigueScore < 0):
                    fatigueScore = 0
                    
                elif (fatigueScore > 100):
                    fatigueScore = 100

                Remove_Protection()

                with open(filePathCSV, 'a', newline='') as csvfile:
                    row = [sleep_start.date(), sleep_start.time(), sleep_end.time(), ((sleep_end - sleep_start).seconds // 60), minSlept + (hrSlept * 60), fatigueScore]
                    fileDataCSV = csv.DictWriter(csvfile, fieldnames=row)
                    fileDataCSV.writeheader()

                Add_Protection()
                
                hrSlept = 0
                minSlept = 0
                
                Write_Data()
                Load_Data()
                stats_window.update_stats()
                    
    def back_to_main(self):
        global widget
        widget.setCurrentIndex(0)  # Switch back to the main window

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"MainWindow", None))
        self.title.setText(QCoreApplication.translate("MainWindow", u"Enter Sleep Log", None))
        self.logSleep.setText(QCoreApplication.translate("MainWindow", u"Log Sleep", None))
        self.cancelLog.setText(QCoreApplication.translate("MainWindow", u"Cancel", None))
        self.sleepStartTitle.setText(QCoreApplication.translate("MainWindow", u"Enter start time of sleep", None))
        self.sleepEndTitle.setText(QCoreApplication.translate("MainWindow", u"Enter end time of sleep", None))
        self.notif.setText("")
    # retranslateUi

# Override window that allows you to override
class Override_Window(QMainWindow):
    
    def __init__(self):
        
        super(Override_Window, self).__init__()
        self.setWindowTitle("Override Sleep Times")
        self.setGeometry(200, 200, 800, 600)
        self.setupUi(self)
        
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(800, 600)
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.title = QLabel(self.centralwidget)
        self.title.setObjectName(u"title")
        self.title.setGeometry(QRect(50, 50, 300, 30))
        font = QFont()
        font.setPointSize(15)
        self.title.setFont(font)
        self.startCalendar = QCalendarWidget(self.centralwidget)
        self.startCalendar.setObjectName(u"startCalendar")
        self.startCalendar.setGeometry(QRect(50, 120, 256, 192))
        self.startLabel = QLabel(self.centralwidget)
        self.startLabel.setObjectName(u"startLabel")
        self.startLabel.setGeometry(QRect(50, 100, 120, 15))
        self.endLabel = QLabel(self.centralwidget)
        self.endLabel.setObjectName(u"endLabel")
        self.endLabel.setGeometry(QRect(50, 325, 115, 15))
        self.endCalendar = QCalendarWidget(self.centralwidget)
        self.endCalendar.setObjectName(u"endCalendar")
        self.endCalendar.setGeometry(QRect(50, 345, 256, 192))
        self.sleepStartShiftLabel = QLabel(self.centralwidget)
        self.sleepStartShiftLabel.setObjectName(u"sleepStartShiftLabel")
        self.sleepStartShiftLabel.setGeometry(QRect(360, 30, 200, 15))
        self.sleepEndShiftLabel = QLabel(self.centralwidget)
        self.sleepEndShiftLabel.setObjectName(u"sleepEndShiftLabel")
        self.sleepEndShiftLabel.setGeometry(QRect(360, 120, 200, 15))
        self.overrideConfirm = QPushButton(self.centralwidget)
        self.overrideConfirm.setObjectName(u"overrideConfirm")
        self.overrideConfirm.setGeometry(QRect(360, 450, 150, 30))
        palette = QPalette()
        brush = QBrush(QColor(19, 193, 0, 255))
        brush.setStyle(Qt.BrushStyle.SolidPattern)
        palette.setBrush(QPalette.ColorGroup.Active, QPalette.ColorRole.Button, brush)
        palette.setBrush(QPalette.ColorGroup.Inactive, QPalette.ColorRole.Button, brush)
        palette.setBrush(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Button, brush)
        self.overrideConfirm.setPalette(palette)
        self.quit = QPushButton(self.centralwidget)
        self.quit.setObjectName(u"quit")
        self.quit.setGeometry(QRect(360, 500, 150, 30))
        palette1 = QPalette()
        brush1 = QBrush(QColor(240, 0, 4, 255))
        brush1.setStyle(Qt.BrushStyle.SolidPattern)
        palette1.setBrush(QPalette.ColorGroup.Active, QPalette.ColorRole.Button, brush1)
        palette1.setBrush(QPalette.ColorGroup.Inactive, QPalette.ColorRole.Button, brush1)
        palette1.setBrush(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Button, brush1)
        self.quit.setPalette(palette1)
        self.sleepShiftStart = QTextEdit(self.centralwidget)
        self.sleepShiftStart.setObjectName(u"sleepShiftStart")
        self.sleepShiftStart.setGeometry(QRect(360, 60, 200, 30))
        self.sleepShiftEnd = QTextEdit(self.centralwidget)
        self.sleepShiftEnd.setObjectName(u"sleepShiftEnd")
        self.sleepShiftEnd.setGeometry(QRect(360, 150, 200, 30))
        self.info = QLabel(self.centralwidget)
        self.info.setObjectName(u"info")
        self.info.setGeometry(QRect(360, 200, 351, 231))
        self.info.setWordWrap(True)
        MainWindow.setCentralWidget(self.centralwidget)
        self.menubar = QMenuBar(MainWindow)
        self.menubar.setObjectName(u"menubar")
        self.menubar.setGeometry(QRect(0, 0, 800, 33))
        MainWindow.setMenuBar(self.menubar)
        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)
        
        self.quit.clicked.connect(self.return_home)
        self.overrideConfirm.clicked.connect(self.override_set)
        
    # setupUi
    
    def override_set(self):
        global firstDate, fatigueScore, timeToSleep, minToSleep, timeToWake, hrTarget, minTarget, minSlept, hrSlept, lastSleptTime, overrideStartDate, overrideEndDate, overrideOffsets

        # Create a timezone using an IANA text ID
        tz_id = QByteArray(b"Europe/Paris")
        time_zone = QTimeZone(tz_id)
        startingShift = self.startCalendar.selectedDate()
        endingShift = self.endCalendar.selectedDate()        
        startingShiftAdjusted = datetime(int(startingShift.year()), int(startingShift.month()), int(startingShift.day()))
        endingShiftAdjusted = datetime(int(endingShift.year()), int(endingShift.month()), int(endingShift.day()))
        Update_Time()
        
        if overrideEndDate.date() >= currDateTime.date():
            self.info.setText("Override already exists")
            self.info.setStyleSheet("color: red;")
        
        elif startingShiftAdjusted.date() < currDateTime.date():
            self.info.setText("Please select a today or a day in the future")
            self.info.setStyleSheet("color: red;")
            
        elif endingShiftAdjusted.date() < startingShiftAdjusted.date():
            self.info.setText("Ending date must be after the starting date")
            self.info.setStyleSheet("color: red;")
                        
        else:
            
            startInput = self.sleepShiftStart.toPlainText()
            endInput = self.sleepShiftEnd.toPlainText()
            intStartInput = 0
            intEndInput = 0
            
            try:
                intStartInput = int(startInput)
                intEndInput = int(endInput)
                
                if abs(intStartInput) > 300 or abs(intEndInput) > 300:
                    self.info.setText("Your sleep schedule cannot shift by more than 5 hours")
                    self.info.setStyleSheet("color: red;")
                    
                else:                    
                    self.info.setText("Override set!")
                    self.info.setStyleSheet("color: green;")
                    overrideStartDate = datetime(startingShift.year(), startingShift.month(), startingShift.day())
                    overrideEndDate = datetime(endingShift.year(), endingShift.month(), endingShift.day())
                    overrideOffsets[0] = intStartInput
                    overrideOffsets[1] = intEndInput
                    minTarget -= overrideOffsets[0]
                    minTarget += overrideOffsets[1]
                    hrTarget += minTarget // 60
                    minTarget = minTarget % 60
                    Write_Data()
                    Load_Data()
                    stats_window.update_stats()
                
            except:                
                self.info.setText("Please enter a numerical value")
                self.info.setStyleSheet("color: red;")
    
    def return_home(self):
        global widget
        widget.setCurrentIndex(0)

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"MainWindow", None))
        self.title.setText(QCoreApplication.translate("MainWindow", u"Override", None))
        self.startLabel.setText(QCoreApplication.translate("MainWindow", u"Enter start of override", None))
        self.endLabel.setText(QCoreApplication.translate("MainWindow", u"Enter end of override", None))
        self.sleepStartShiftLabel.setText(QCoreApplication.translate("MainWindow", u"Sleep start override (time in minutes)", None))
        self.sleepEndShiftLabel.setText(QCoreApplication.translate("MainWindow", u"Sleep end override (time in minutes)", None))
        self.overrideConfirm.setText(QCoreApplication.translate("MainWindow", u"Override", None))
        self.quit.setText(QCoreApplication.translate("MainWindow", u"Quit", None))
        self.info.setText(QCoreApplication.translate("MainWindow", u"When offsetting, negative numbers indicate earlier sleep and positive numbers indicate later sleep", None))
    # retranslateUi

# Recommendation window
class Recommendation_Window(QMainWindow):
    
    def __init__(self):
        
        super(Recommendation_Window, self).__init__()
        self.setWindowTitle("Recommendations")
        self.setGeometry(200, 200, 800, 600)
        self.setupUi(self)

    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"Dialog")
        MainWindow.resize(800, 600)
        self.title = QLabel(MainWindow)
        self.title.setObjectName(u"title")
        self.title.setGeometry(QRect(50, 50, 300, 30))
        font = QFont()
        font.setPointSize(15)
        self.title.setFont(font)
        self.returnHome = QPushButton(MainWindow)
        self.returnHome.setObjectName(u"returnHome")
        self.returnHome.setGeometry(QRect(50, 520, 150, 30))
        self.recommendationLabel = QLabel(MainWindow)
        self.recommendationLabel.setObjectName(u"recommendationLabel")
        self.recommendationLabel.setGeometry(QRect(50, 100, 700, 400))

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow) 
        
        self.returnHome.clicked.connect(self.back_to_main)

    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"MainWindow", None))
        self.title.setText(QCoreApplication.translate("MainWindow", u"Recommendations", None))
        self.returnHome.setText(QCoreApplication.translate("MainWindow", u"Return", None))
        self.title.setText(QCoreApplication.translate("Dialog", u"Recommendations", None))
        self.recommendationLabel.setText("")

    # retranslateUi

    def showEvent(self, event):
        self.set_text()
        super().showEvent(event)

    def set_text(self):

        if isSleeping:
            self.recommendationLabel.setText("Its time to sleep.\nTurn off the lights, avoid eating snacks, and relax.\nIf you need sleep medication to help you sleep, please do so.")

        elif fifteen_minutes_before_sleep:
            self.recommendationLabel.setText("Time to wind down.\nAvoid bright lights, relax, and don't eat\nIf you need sleep medication to help you fall alseep, please do so soon.")

        elif two_hours_before_sleep:
            self.recommendationLabel.setText("Let's take some steps to better your sleep soon.\nKeep stay away from caffiene and strenuous activities not related to your missions.")

        elif eight_hours_after_sleep:
            self.recommendationLabel.setText("It's too late for caffiene now, but you can still exercise if you want to wake yourself up.")

        else:
            self.recommendationLabel.setText("Rise and Shine!\nDo some light exercise or take some caffiene if you still need to wake yourself up.")

        if shouldNap:
            self.recommendationLabel.setText(self.recommendationLabel.text() + "\nIf you're feeling exhausted, take a nap as needed.")

        self.recommendationLabel.setText(f"It is {currDateTime.time().hour}:{currDateTime.time().minute:02d} {currDateTime.date().month}/{currDateTime.date().day}/{currDateTime.date().year}\nYour bed time is {timeToSleep.hour}:{timeToSleep.minute} and waking time at {timeToWake.hour}:{timeToWake.minute} for a total of {hrTarget} hours and {minTarget} minutes of sleep\n{self.recommendationLabel.text()}")

    def back_to_main(self):
        global widget
        widget.setCurrentIndex(0)  # Switch back to the main window

class MplCanvas(FigureCanvas):

    def __init__(self, parent=None, width=5, height=4, dpi=100):
        fig = Figure(figsize=(width, height), dpi=dpi)
        self.axes = fig.add_subplot(111)
        super().__init__(fig)

class Graph_Window(QMainWindow):  

    def __init__(self):
        
        super(Graph_Window, self).__init__()
        self.setWindowTitle("Advanced Stats")
        self.setGeometry(200, 200, 800, 600)
        self.setupUi(self)
        self.dataType = "Date"

    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"Dialog")

        MainWindow.setMinimumSize(QSize(800, 600))
        MainWindow.setMaximumSize(QSize(800, 600))
        
        fig = Figure(figsize=(5, 4), dpi=100)
        self.axes = fig.add_subplot(111)

        self.canvas = MplCanvas(self, width=5, height=4, dpi=100)
        self.setCentralWidget(self.canvas)
        self.draw_date()

    # setupUi
    
    def closeEvent(self, event):
        global widget
        widget.setCurrentIndex(1)

    def return_to_stats(self):
        global widget
        widget.setCurrentIndex(1)
               
    def draw_date(self):
            
        self.canvas.axes.cla()
    
        try:
            
            with open(filePathCSV, 'r') as csvfile:
                
                reader = csv.DictReader(csvfile)
                dates = []
                                
                for row in reader:
                    a = date(int(row["Date"].split("-")[0]), int(row["Date"].split("-")[1]), int(row["Date"].split("-")[2]))
                    dates.append(a) # Debugging line to print the entire row
                    
                unique_dict = {}

                for value in dates:
                    if value in unique_dict:
                        unique_dict[value] += 1
                    else:
                        unique_dict[value] = 1
                
                self.canvas.axes.bar(dates, [unique_dict[date] for date in dates])
                self.canvas.axes.set_xlabel('Date')
                self.canvas.axes.set_ylabel('Unique Dates')
                self.canvas.axes.set_title('Date Distribution')
        
        except:
            
            pass
        
        self.canvas.draw()
            
    def draw_time_slept(self):
            
        self.canvas.axes.cla()
    
        try:
            
            with open(filePathCSV, 'r') as csvfile:
                
                reader = csv.DictReader(csvfile)
                dates = []
                slept_times = []
                                
                for row in reader:
                    a = date(int(row["Date"].split("-")[0]), int(row["Date"].split("-")[1]), int(row["Date"].split("-")[2]))
                    b = time(int(row["Time Slept"].split(":")[0]), int(row["Time Slept"].split(":")[1]), 0)
                    b = matplotlib.dates.date2num(datetime.combine(date.min + timedelta(days=1), b))  # Convert time to a number for plotting
                    
                    dates.append(a)
                    slept_times.append(b)      
                
                self.canvas.axes.scatter(dates, slept_times)
                self.canvas.axes.yaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
                self.canvas.axes.set_xlabel('Date')
                self.canvas.axes.set_ylabel('Time Slept')
                self.canvas.axes.set_title('Time Slept Distribution')
                self.canvas.axes.xaxis.set_major_locator(mdates.DayLocator())
                self.canvas.axes.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m-%d"))
                
        except:
            
            pass
        
        self.canvas.draw()
    
    def draw_time_woken(self):
            
        self.canvas.axes.cla()
    
        try:
            
            with open(filePathCSV, 'r') as csvfile:
                
                reader = csv.DictReader(csvfile)
                dates = []
                                
                for row in reader:
                    print(row["Date"])
                    a = date(int(row["Date"].split("-")[0]), int(row["Date"].split("-")[1]), int(row["Date"].split("-")[2]))
                    dates.append(a) # Debugging line to print the entire row
                    
                unique_dict = {}

                for value in dates:
                    if value in unique_dict:
                        unique_dict[value] += 1
                    else:
                        unique_dict[value] = 1
                
                self.canvas.axes.bar(dates, [unique_dict[date] for date in dates])
                self.canvas.axes.set_xlabel('Date')
                self.canvas.axes.set_ylabel('Unique Dates')
                self.canvas.axes.set_title('Date Distribution')
        
        except:
            
            pass
        
        self.canvas.draw()

    def draw_sessions(self):
            
        self.canvas.axes.cla()
    
        try:
            
            with open(filePathCSV, 'r') as csvfile:
                
                reader = csv.DictReader(csvfile)
                dates = []
                                
                for row in reader:
                    print(row["Date"])
                    a = date(int(row["Date"].split("-")[0]), int(row["Date"].split("-")[1]), int(row["Date"].split("-")[2]))
                    dates.append(a) # Debugging line to print the entire row
                    
                unique_dict = {}

                for value in dates:
                    if value in unique_dict:
                        unique_dict[value] += 1
                    else:
                        unique_dict[value] = 1
                
                self.canvas.axes.bar(dates, [unique_dict[date] for date in dates])
                self.canvas.axes.set_xlabel('Date')
                self.canvas.axes.set_ylabel('Unique Dates')
                self.canvas.axes.set_title('Date Distribution')
        
        except:
            
            pass
        
        self.canvas.draw()

    def draw_total_sleep(self):
            
        self.canvas.axes.cla()
    
        try:
            
            with open(filePathCSV, 'r') as csvfile:
                
                reader = csv.DictReader(csvfile)
                dates = []
                                
                for row in reader:
                    print(row["Date"])
                    a = date(int(row["Date"].split("-")[0]), int(row["Date"].split("-")[1]), int(row["Date"].split("-")[2]))
                    dates.append(a) # Debugging line to print the entire row
                    
                unique_dict = {}

                for value in dates:
                    if value in unique_dict:
                        unique_dict[value] += 1
                    else:
                        unique_dict[value] = 1
                
                self.canvas.axes.bar(dates, [unique_dict[date] for date in dates])
                self.canvas.axes.set_xlabel('Date')
                self.canvas.axes.set_ylabel('Unique Dates')
                self.canvas.axes.set_title('Date Distribution')
        
        except:
            
            pass
        
        self.canvas.draw()

    def draw_fatigue_score(self):
            
        self.canvas.axes.cla()
    
        try:
            
            with open(filePathCSV, 'r') as csvfile:
                
                reader = csv.DictReader(csvfile)
                dates = []
                                
                for row in reader:
                    print(row["Date"])
                    a = date(int(row["Date"].split("-")[0]), int(row["Date"].split("-")[1]), int(row["Date"].split("-")[2]))
                    dates.append(a) # Debugging line to print the entire row
                    
                unique_dict = {}

                for value in dates:
                    if value in unique_dict:
                        unique_dict[value] += 1
                    else:
                        unique_dict[value] = 1
                
                self.canvas.axes.bar(dates, [unique_dict[date] for date in dates])
                self.canvas.axes.set_xlabel('Date')
                self.canvas.axes.set_ylabel('Unique Dates')
                self.canvas.axes.set_title('Date Distribution')
        
        except:
            
            pass
        
        self.canvas.draw()

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("Advanced Stats", u"Dialog", None))
    # retranslateUi

class Advanced_Stats(QMainWindow):
    
    def __init__(self):
        
        super(Advanced_Stats, self).__init__()
        self.setWindowTitle("Advanced Stats")
        self.setGeometry(200, 200, 800, 600)
        self.setupUi(self)

    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"Dialog")
        MainWindow.resize(800, 600)
        self.title = QLabel(MainWindow)
        self.title.setObjectName(u"title")
        self.title.setGeometry(QRect(60, 50, 300, 30))
        font = QFont()
        font.setPointSize(15)
        self.title.setFont(font)
        self.returnToStats = QPushButton(MainWindow)
        self.returnToStats.setObjectName(u"returnToStats")
        self.returnToStats.setGeometry(QRect(50, 540, 150, 30))
        self.info = QLabel(MainWindow)
        self.info.setObjectName(u"info")
        self.info.setGeometry(QRect(68, 100, 681, 51))
        self.startCalendar = QCalendarWidget(MainWindow)
        self.startCalendar.setObjectName(u"startCalendar")
        self.startCalendar.setGeometry(QRect(70, 200, 256, 192))
        self.endCalendar = QCalendarWidget(MainWindow)
        self.endCalendar.setObjectName(u"endCalendar")
        self.endCalendar.setGeometry(QRect(470, 200, 256, 192))
        self.startDate = QLabel(MainWindow)
        self.startDate.setObjectName(u"startDate")
        self.startDate.setGeometry(QRect(70, 180, 111, 16))
        self.endDate = QLabel(MainWindow)
        self.endDate.setObjectName(u"endDate")
        self.endDate.setGeometry(QRect(470, 180, 111, 16))
        self.date = QPushButton(MainWindow)
        self.date.setObjectName(u"date")
        self.date.setGeometry(QRect(50, 415, 150, 30))
        palette = QPalette()
        brush = QBrush(QColor(244, 255, 255, 179))
        brush.setStyle(Qt.BrushStyle.SolidPattern)
        palette.setBrush(QPalette.ColorGroup.Active, QPalette.ColorRole.Button, brush)
        palette.setBrush(QPalette.ColorGroup.Inactive, QPalette.ColorRole.Button, brush)
        palette.setBrush(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Button, brush)
        self.date.setPalette(palette)
        self.timeSlept = QPushButton(MainWindow)
        self.timeSlept.setObjectName(u"timeSlept")
        self.timeSlept.setGeometry(QRect(325, 415, 150, 30))
        palette1 = QPalette()
        brush1 = QBrush(QColor(111, 119, 227, 179))
        brush1.setStyle(Qt.BrushStyle.SolidPattern)
        palette1.setBrush(QPalette.ColorGroup.Active, QPalette.ColorRole.Button, brush1)
        palette1.setBrush(QPalette.ColorGroup.Inactive, QPalette.ColorRole.Button, brush1)
        palette1.setBrush(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Button, brush1)
        self.timeSlept.setPalette(palette1)
        self.timeWaken = QPushButton(MainWindow)
        self.timeWaken.setObjectName(u"timeWaken")
        self.timeWaken.setGeometry(QRect(600, 415, 150, 30))
        palette2 = QPalette()
        brush2 = QBrush(QColor(255, 182, 80, 179))
        brush2.setStyle(Qt.BrushStyle.SolidPattern)
        palette2.setBrush(QPalette.ColorGroup.Active, QPalette.ColorRole.Button, brush2)
        palette2.setBrush(QPalette.ColorGroup.Inactive, QPalette.ColorRole.Button, brush2)
        palette2.setBrush(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Button, brush2)
        self.timeWaken.setPalette(palette2)
        self.sessionDuration = QPushButton(MainWindow)
        self.sessionDuration.setObjectName(u"sessionDuration")
        self.sessionDuration.setGeometry(QRect(50, 475, 150, 30))
        palette3 = QPalette()
        brush3 = QBrush(QColor(202, 255, 217, 179))
        brush3.setStyle(Qt.BrushStyle.SolidPattern)
        palette3.setBrush(QPalette.ColorGroup.Active, QPalette.ColorRole.Button, brush3)
        palette3.setBrush(QPalette.ColorGroup.Inactive, QPalette.ColorRole.Button, brush3)
        palette3.setBrush(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Button, brush3)
        self.sessionDuration.setPalette(palette3)
        self.totalSleptToday = QPushButton(MainWindow)
        self.totalSleptToday.setObjectName(u"totalSleptToday")
        self.totalSleptToday.setGeometry(QRect(325, 475, 150, 30))
        palette4 = QPalette()
        brush4 = QBrush(QColor(255, 206, 206, 179))
        brush4.setStyle(Qt.BrushStyle.SolidPattern)
        palette4.setBrush(QPalette.ColorGroup.Active, QPalette.ColorRole.Button, brush4)
        palette4.setBrush(QPalette.ColorGroup.Inactive, QPalette.ColorRole.Button, brush4)
        palette4.setBrush(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Button, brush4)
        self.totalSleptToday.setPalette(palette4)
        self.fatigueScore = QPushButton(MainWindow)
        self.fatigueScore.setObjectName(u"fatigueScore")
        self.fatigueScore.setGeometry(QRect(600, 475, 150, 30))
        palette5 = QPalette()
        brush5 = QBrush(QColor(171, 171, 171, 179))
        brush5.setStyle(Qt.BrushStyle.SolidPattern)
        palette5.setBrush(QPalette.ColorGroup.Active, QPalette.ColorRole.Button, brush5)
        palette5.setBrush(QPalette.ColorGroup.Inactive, QPalette.ColorRole.Button, brush5)
        palette5.setBrush(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Button, brush5)
        self.fatigueScore.setPalette(palette5)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)

        self.graph_window = Graph_Window()

        self.date.clicked.connect(self.load_date)
        self.timeSlept.clicked.connect(self.load_slept)
        self.timeWaken.clicked.connect(self.load_woken)
        self.sessionDuration.clicked.connect(self.load_sessions)
        self.totalSleptToday.clicked.connect(self.total_sleep)
        self.fatigueScore.clicked.connect(self.load_fatigue)
        self.returnToStats.clicked.connect(self.return_to_stats)
    
    # setupUi

    def load_date(self):
        self.graph_window.draw_date()
        
    def load_slept(self):
        self.graph_window.draw_time_slept()
        
    def load_woken(self):
        self.graph_window.draw_time_woken()
        
    def total_sleep(self):
        self.graph_window.draw_total_sleep()
        
    def load_sessions(self):
        self.graph_window.draw_sessions()
        
    def load_fatigue(self):
        self.graph_window.draw_fatigue_score()

    def closeEvent(self, event):
        self.graph_window.close()

    def return_to_stats(self):
        global widget
        widget.setCurrentIndex(1)
        self.graph_window.close()

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"Advanced Stats", None))
        self.title.setText(QCoreApplication.translate("MainWindow", u"Advanced Stats", None))
        self.returnToStats.setText(QCoreApplication.translate("MainWindow", u"Back to Stats", None))
        self.info.setText(QCoreApplication.translate("MainWindow", u"The advanced stats allows you to see the data you have tracked over time\n"
"You can toggle between the different settings to visualize different types of data and set a time frame", None))
        self.startDate.setText(QCoreApplication.translate("MainWindow", u"Starting Date", None))
        self.endDate.setText(QCoreApplication.translate("MainWindow", u"Ending Date", None))
        self.date.setText(QCoreApplication.translate("MainWindow", u"Date", None))
        self.timeSlept.setText(QCoreApplication.translate("MainWindow", u"Time Slept", None))
        self.timeWaken.setText(QCoreApplication.translate("MainWindow", u"Time Woken Up", None))
        self.sessionDuration.setText(QCoreApplication.translate("MainWindow", u"Session Duration", None))
        self.totalSleptToday.setText(QCoreApplication.translate("MainWindow", u"Total Sleep Today", None))
        self.fatigueScore.setText(QCoreApplication.translate("MainWindow", u"Fatigue Score", None))
    # retranslateUi

# Updates the current time
def Update_Time():

    global currDateTime

    currDateTime = datetime.now(UTC)

# Removes protections, allows the overwriting of data
# Protection should be removed first, then readded
def Remove_Protection():

    FILE_ATTRIBUTE_PROTECTED = None
    ctypes.windll.kernel32.SetFileAttributesW(filePath, FILE_ATTRIBUTE_PROTECTED)
    ctypes.windll.kernel32.SetFileAttributesW(filePathCSV, FILE_ATTRIBUTE_PROTECTED)

# Readds protections, prevents overwriting of data
# Protection should be removed first, then readded
def Add_Protection():

    FILE_ATTRIBUTE_PROTECTED = 0x02 | 0x04
    ctypes.windll.kernel32.SetFileAttributesW(filePath, FILE_ATTRIBUTE_PROTECTED)
    ctypes.windll.kernel32.SetFileAttributesW(filePathCSV, FILE_ATTRIBUTE_PROTECTED)

# Set up
Update_Time()
Remove_Protection()

# Attempts to open the file
# If it exists, it closes it, if it doesn't it sets it up again before closing it
try:
    fileData = open(filePath, "r", encoding="utf-8")
except:
    fileData = open(filePath, "w", encoding="utf-8")
    fileData.write("Starting Date: " + str(currDateTime.month) + "/" + str(currDateTime.day) + "/" + str(currDateTime.year) + "\n")
    fileData.write("Fatigue Score: 30\n")
    fileData.write("Recommended Sleep Time: 22:30\n")
    fileData.write("Recommended Wake Time: 06:30\n")
    fileData.write("Sleep duration in mins: 480\n")
    fileData.write("Time slept: 0\n")
    fileData.write("Last slept: " + str(currDateTime.hour) + ":" + str(currDateTime.minute) + ":" + str(currDateTime.second) + " " + str(currDateTime.month) + "/" + str(currDateTime.day) + "/" + str(currDateTime.year) + "\n")
    fileData.write("Override start: 1/1/1 \n")
    fileData.write("Override end: 1/1/1 \n")
    fileData.write("Override offset: " + str(overrideOffsets[0]) + "," + str(overrideOffsets[1]))

# Does the same for csv files
try:

    with open(filePathCSV, 'r', newline='') as csvfile:
        pass

except:
    
    with open(filePathCSV, 'w', newline='') as csvfile:
        row = ['Date', 'Time Slept', 'Time Woken Up', 'Session duration', 'Total sleep so far today', 'Fatigue Score']
        fileDataCSV = csv.DictWriter(csvfile, fieldnames=row)
        fileDataCSV.writeheader()

fileData.close()
Add_Protection()
Remove_Protection()

# Reads data and initializes it
Load_Data()

# Start of program 

# Loads images
try:
    splashDir = sys._MEIPASS
except:
    splashDir = os.path.abspath(".")

def resource_path(relative_path):
    """Get the absolute path to a resource (icon, etc.) bundled with the app."""
    # PyInstaller creates a temp folder for bundled app resources
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)

splash = QSplashScreen(QPixmap(splashDir + "/Splash.png"))      
splash.show()

# Sets everything else
widget.setWindowTitle("Universal Sleep Tracker")
widget.setFixedHeight(600)
widget.setFixedWidth(800)
main_window = UI_MainWindow()
widget.addWidget(main_window)
stats_window = Stats_Window()
widget.addWidget(stats_window)
log_window = Log_Window()
widget.addWidget(log_window)
override_window = Override_Window()
widget.addWidget(override_window)
recommendation_window = Recommendation_Window()
widget.addWidget(recommendation_window)
advanced_stats_window = Advanced_Stats()
widget.addWidget(advanced_stats_window)
app.setWindowIcon(QIcon(resource_path("Moon.ico")))

widget.show()

splash.finish(widget)

try:
    import pyi_splash
    pyi_splash.close()
except ImportError:
    pass
    
sys.exit(app.exec())