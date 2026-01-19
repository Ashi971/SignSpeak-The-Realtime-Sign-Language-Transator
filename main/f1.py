import numpy as np
import math
import cv2
import pyttsx3
from keras.models import load_model
from cvzone.HandTrackingModule import HandDetector
import enchant
from collections import deque
import time
import tkinter as tk
from PIL import Image, ImageTk
import threading

class OptimizedSignLanguageApp:
    def __init__(self):
        print("Initializing...")
        self.vs = cv2.VideoCapture(0)
        self.vs.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.vs.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        print("Loading model...")
        self.model = load_model('cnn8grps_rad1_model.h5')
        print("Model loaded!")
        
        self.hd = HandDetector(maxHands=1, detectionCon=0.7)
        self.hd2 = HandDetector(maxHands=1, detectionCon=0.7)
        
        # Optimizations
        self.frame_count = 0
        self.PROCESS_EVERY_N_FRAMES = 2
        self.prediction_buffer = deque(maxlen=7)
        self.letter_stability_count = 0
        self.prev_stable_letter = ""
        self.STABILITY_THRESHOLD = 4
        self.white_template = np.ones((400, 400, 3), np.uint8) * 255
        
        # Speech
        self.speak_engine = pyttsx3.init()
        self.speak_engine.setProperty("rate", 120)
        self.is_speaking = False
        
        # Dictionary
        try:
            self.ddd = enchant.Dict("en-US")
        except:
            self.ddd = None
        
        # State
        self.str = ""
        self.word = ""
        self.current_symbol = ""
        self.word1 = self.word2 = self.word3 = self.word4 = ""
        self.pts = None
        self.prev_char = ""
        self.count = -1
        self.ten_prev_char = [" "] * 10
        self.offset = 29
        
        # FPS
        self.fps = 0
        self.fps_counter = 0
        self.fps_start_time = time.time()
        
        self.setup_gui()
        
    def setup_gui(self):
        self.root = tk.Tk()
        self.root.title("Sign Language - Optimized")
        self.root.protocol('WM_DELETE_WINDOW', self.destructor)
        self.root.geometry("1300x750")
        self.root.configure(bg='#2C3E50')
        
        self.panel = tk.Label(self.root, bg='black')
        self.panel.place(x=20, y=60, width=640, height=480)
        
        self.panel2 = tk.Label(self.root, bg='white')
        self.panel2.place(x=680, y=60, width=400, height=400)
        
        tk.Label(self.root, text="Sign Language Recognition - Optimized", 
                font=("Arial", 24, "bold"), bg='#2C3E50', fg='white').place(x=20, y=10)
        
        self.fps_label = tk.Label(self.root, text="FPS: 0", 
                                 font=("Arial", 14), bg='#2C3E50', fg='#2ECC71')
        self.fps_label.place(x=1100, y=10)
        
        tk.Label(self.root, text="Current:", font=("Arial", 16, "bold"), 
                bg='#2C3E50', fg='white').place(x=20, y=560)
        self.panel3 = tk.Label(self.root, text="-", font=("Arial", 40, "bold"),
                              bg='#34495E', fg='#3498DB', width=5)
        self.panel3.place(x=140, y=550)
        
        tk.Label(self.root, text="Text:", font=("Arial", 16, "bold"),
                bg='#2C3E50', fg='white').place(x=20, y=610)
        self.panel5 = tk.Label(self.root, text="", font=("Arial", 14),
                              bg='#34495E', fg='white', wraplength=1000, 
                              justify='left', anchor='w')
        self.panel5.place(x=100, y=610, width=980, height=50)
        
        tk.Label(self.root, text="Suggestions:", font=("Arial", 14, "bold"),
                fg='#E74C3C', bg='#2C3E50').place(x=20, y=680)
        
        self.b1 = tk.Button(self.root, text="", font=("Arial", 11), 
                           command=self.action1, bg='#3498DB', fg='white')
        self.b1.place(x=160, y=680, width=200, height=35)
        
        self.b2 = tk.Button(self.root, text="", font=("Arial", 11),
                           command=self.action2, bg='#3498DB', fg='white')
        self.b2.place(x=370, y=680, width=200, height=35)
        
        self.b3 = tk.Button(self.root, text="", font=("Arial", 11),
                           command=self.action3, bg='#3498DB', fg='white')
        self.b3.place(x=580, y=680, width=200, height=35)
        
        self.b4 = tk.Button(self.root, text="", font=("Arial", 11),
                           command=self.action4, bg='#3498DB', fg='white')
        self.b4.place(x=790, y=680, width=200, height=35)
        
        tk.Button(self.root, text="Speak", font=("Arial", 12, "bold"),
                 command=self.speak_fun, bg='#2ECC71', fg='white').place(x=1100, y=610, width=120, height=40)
        
        tk.Button(self.root, text="Clear", font=("Arial", 12, "bold"),
                 command=self.clear_fun, bg='#E74C3C', fg='white').place(x=1100, y=660, width=120, height=40)
    
    def distance(self, x, y):
        return math.sqrt((x[0] - y[0])**2 + (x[1] - y[1])**2)
    
    def smooth_prediction(self, new_pred):
        if not new_pred:
            return None
        self.prediction_buffer.append(new_pred)
        if len(self.prediction_buffer) < 4:
            return None
        
        pred_counts = {}
        for p in self.prediction_buffer:
            pred_counts[p] = pred_counts.get(p, 0) + 1
        
        most_common = max(pred_counts, key=pred_counts.get)
        
        if most_common == self.prev_stable_letter:
            self.letter_stability_count += 1
        else:
            self.letter_stability_count = 1
            self.prev_stable_letter = most_common
        
        if self.letter_stability_count >= self.STABILITY_THRESHOLD:
            return most_common
        return None
    
    def draw_hand_skeleton(self, pts, w, h):
        white = self.white_template.copy()
        os_x = ((400 - w) // 2) - 15
        os_y = ((400 - h) // 2) - 15
        
        connections = [
            (0,1), (1,2), (2,3), (3,4), (5,6), (6,7), (7,8),
            (9,10), (10,11), (11,12), (13,14), (14,15), (15,16),
            (17,18), (18,19), (19,20), (0,5), (5,9), (9,13), (13,17), (0,17)
        ]
        
        for start, end in connections:
            pt1 = (pts[start][0] + os_x, pts[start][1] + os_y)
            pt2 = (pts[end][0] + os_x, pts[end][1] + os_y)
            cv2.line(white, pt1, pt2, (0, 255, 0), 3)
        
        for i in range(21):
            cv2.circle(white, (pts[i][0] + os_x, pts[i][1] + os_y), 3, (0, 0, 255), -1)
        
        return white
    
    def predict(self, test_image):
       def predict(self, test_image):
        white=test_image
        white = white.reshape(1, 400, 400, 3)
        prob = np.array(self.model.predict(white)[0], dtype='float32')
        ch1 = np.argmax(prob, axis=0)
        prob[ch1] = 0
        ch2 = np.argmax(prob, axis=0)
        prob[ch2] = 0
        ch3 = np.argmax(prob, axis=0)
        prob[ch3] = 0

        pl = [ch1, ch2]

        # condition for [Aemnst]
        l = [[5, 2], [5, 3], [3, 5], [3, 6], [3, 0], [3, 2], [6, 4], [6, 1], [6, 2], [6, 6], [6, 7], [6, 0], [6, 5],
             [4, 1], [1, 0], [1, 1], [6, 3], [1, 6], [5, 6], [5, 1], [4, 5], [1, 4], [1, 5], [2, 0], [2, 6], [4, 6],
             [1, 0], [5, 7], [1, 6], [6, 1], [7, 6], [2, 5], [7, 1], [5, 4], [7, 0], [7, 5], [7, 2]]
        if pl in l:
            if (self.pts[6][1] < self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and self.pts[18][1] < self.pts[20][
                1]):
                ch1 = 0

        # condition for [o][s]
        l = [[2, 2], [2, 1]]
        if pl in l:
            if (self.pts[5][0] < self.pts[4][0]):
                ch1 = 0
                print("++++++++++++++++++")
                # print("00000")

        # condition for [c0][aemnst]
        l = [[0, 0], [0, 6], [0, 2], [0, 5], [0, 1], [0, 7], [5, 2], [7, 6], [7, 1]]
        pl = [ch1, ch2]
        if pl in l:
            if (self.pts[0][0] > self.pts[8][0] and self.pts[0][0] > self.pts[4][0] and self.pts[0][0] > self.pts[12][0] and self.pts[0][0] > self.pts[16][
                0] and self.pts[0][0] > self.pts[20][0]) and self.pts[5][0] > self.pts[4][0]:
                ch1 = 2

        # condition for [c0][aemnst]
        l = [[6, 0], [6, 6], [6, 2]]
        pl = [ch1, ch2]
        if pl in l:
            if self.distance(self.pts[8], self.pts[16]) < 52:
                ch1 = 2


        # condition for [gh][bdfikruvw]
        l = [[1, 4], [1, 5], [1, 6], [1, 3], [1, 0]]
        pl = [ch1, ch2]

        if pl in l:
            if self.pts[6][1] > self.pts[8][1] and self.pts[14][1] < self.pts[16][1] and self.pts[18][1] < self.pts[20][1] and self.pts[0][0] < self.pts[8][
                0] and self.pts[0][0] < self.pts[12][0] and self.pts[0][0] < self.pts[16][0] and self.pts[0][0] < self.pts[20][0]:
                ch1 = 3



        # con for [gh][l]
        l = [[4, 6], [4, 1], [4, 5], [4, 3], [4, 7]]
        pl = [ch1, ch2]
        if pl in l:
            if self.pts[4][0] > self.pts[0][0]:
                ch1 = 3

        # con for [gh][pqz]
        l = [[5, 3], [5, 0], [5, 7], [5, 4], [5, 2], [5, 1], [5, 5]]
        pl = [ch1, ch2]
        if pl in l:
            if self.pts[2][1] + 15 < self.pts[16][1]:
                ch1 = 3

        # con for [l][x]
        l = [[6, 4], [6, 1], [6, 2]]
        pl = [ch1, ch2]
        if pl in l:
            if self.distance(self.pts[4], self.pts[11]) > 55:
                ch1 = 4

        # con for [l][d]
        l = [[1, 4], [1, 6], [1, 1]]
        pl = [ch1, ch2]
        if pl in l:
            if (self.distance(self.pts[4], self.pts[11]) > 50) and (
                    self.pts[6][1] > self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and self.pts[18][1] <
                    self.pts[20][1]):
                ch1 = 4

        # con for [l][gh]
        l = [[3, 6], [3, 4]]
        pl = [ch1, ch2]
        if pl in l:
            if (self.pts[4][0] < self.pts[0][0]):
                ch1 = 4

        # con for [l][c0]
        l = [[2, 2], [2, 5], [2, 4]]
        pl = [ch1, ch2]
        if pl in l:
            if (self.pts[1][0] < self.pts[12][0]):
                ch1 = 4

        # con for [l][c0]
        l = [[2, 2], [2, 5], [2, 4]]
        pl = [ch1, ch2]
        if pl in l:
            if (self.pts[1][0] < self.pts[12][0]):
                ch1 = 4

        # con for [gh][z]
        l = [[3, 6], [3, 5], [3, 4]]
        pl = [ch1, ch2]
        if pl in l:
            if (self.pts[6][1] > self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and self.pts[18][1] < self.pts[20][
                1]) and self.pts[4][1] > self.pts[10][1]:
                ch1 = 5

        # con for [gh][pq]
        l = [[3, 2], [3, 1], [3, 6]]
        pl = [ch1, ch2]
        if pl in l:
            if self.pts[4][1] + 17 > self.pts[8][1] and self.pts[4][1] + 17 > self.pts[12][1] and self.pts[4][1] + 17 > self.pts[16][1] and self.pts[4][
                1] + 17 > self.pts[20][1]:
                ch1 = 5

        # con for [l][pqz]
        l = [[4, 4], [4, 5], [4, 2], [7, 5], [7, 6], [7, 0]]
        pl = [ch1, ch2]
        if pl in l:
            if self.pts[4][0] > self.pts[0][0]:
                ch1 = 5

        # con for [pqz][aemnst]
        l = [[0, 2], [0, 6], [0, 1], [0, 5], [0, 0], [0, 7], [0, 4], [0, 3], [2, 7]]
        pl = [ch1, ch2]
        if pl in l:
            if self.pts[0][0] < self.pts[8][0] and self.pts[0][0] < self.pts[12][0] and self.pts[0][0] < self.pts[16][0] and self.pts[0][0] < self.pts[20][0]:
                ch1 = 5

        # con for [pqz][yj]
        l = [[5, 7], [5, 2], [5, 6]]
        pl = [ch1, ch2]
        if pl in l:
            if self.pts[3][0] < self.pts[0][0]:
                ch1 = 7

        # con for [l][yj]
        l = [[4, 6], [4, 2], [4, 4], [4, 1], [4, 5], [4, 7]]
        pl = [ch1, ch2]
        if pl in l:
            if self.pts[6][1] < self.pts[8][1]:
                ch1 = 7

        # con for [x][yj]
        l = [[6, 7], [0, 7], [0, 1], [0, 0], [6, 4], [6, 6], [6, 5], [6, 1]]
        pl = [ch1, ch2]
        if pl in l:
            if self.pts[18][1] > self.pts[20][1]:
                ch1 = 7

        # condition for [x][aemnst]
        l = [[0, 4], [0, 2], [0, 3], [0, 1], [0, 6]]
        pl = [ch1, ch2]
        if pl in l:
            if self.pts[5][0] > self.pts[16][0]:
                ch1 = 6


        # condition for [yj][x]
        print("2222  ch1=+++++++++++++++++", ch1, ",", ch2)
        l = [[7, 2]]
        pl = [ch1, ch2]
        if pl in l:
            if self.pts[18][1] < self.pts[20][1] and self.pts[8][1] < self.pts[10][1]:
                ch1 = 6

        # condition for [c0][x]
        l = [[2, 1], [2, 2], [2, 6], [2, 7], [2, 0]]
        pl = [ch1, ch2]
        if pl in l:
            if self.distance(self.pts[8], self.pts[16]) > 50:
                ch1 = 6

        # con for [l][x]

        l = [[4, 6], [4, 2], [4, 1], [4, 4]]
        pl = [ch1, ch2]
        if pl in l:
            if self.distance(self.pts[4], self.pts[11]) < 60:
                ch1 = 6

        # con for [x][d]
        l = [[1, 4], [1, 6], [1, 0], [1, 2]]
        pl = [ch1, ch2]
        if pl in l:
            if self.pts[5][0] - self.pts[4][0] - 15 > 0:
                ch1 = 6

        # con for [b][pqz]
        l = [[5, 0], [5, 1], [5, 4], [5, 5], [5, 6], [6, 1], [7, 6], [0, 2], [7, 1], [7, 4], [6, 6], [7, 2], [5, 0],
             [6, 3], [6, 4], [7, 5], [7, 2]]
        pl = [ch1, ch2]
        if pl in l:
            if (self.pts[6][1] > self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and self.pts[14][1] > self.pts[16][1] and self.pts[18][1] > self.pts[20][
                1]):
                ch1 = 1

        # con for [f][pqz]
        l = [[6, 1], [6, 0], [0, 3], [6, 4], [2, 2], [0, 6], [6, 2], [7, 6], [4, 6], [4, 1], [4, 2], [0, 2], [7, 1],
             [7, 4], [6, 6], [7, 2], [7, 5], [7, 2]]
        pl = [ch1, ch2]
        if pl in l:
            if (self.pts[6][1] < self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and self.pts[14][1] > self.pts[16][1] and
                    self.pts[18][1] > self.pts[20][1]):
                ch1 = 1

        l = [[6, 1], [6, 0], [4, 2], [4, 1], [4, 6], [4, 4]]
        pl = [ch1, ch2]
        if pl in l:
            if (self.pts[10][1] > self.pts[12][1] and self.pts[14][1] > self.pts[16][1] and
                    self.pts[18][1] > self.pts[20][1]):
                ch1 = 1

        # con for [d][pqz]
        fg = 19
        # print("_________________ch1=",ch1," ch2=",ch2)
        l = [[5, 0], [3, 4], [3, 0], [3, 1], [3, 5], [5, 5], [5, 4], [5, 1], [7, 6]]
        pl = [ch1, ch2]
        if pl in l:
            if ((self.pts[6][1] > self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and
                 self.pts[18][1] < self.pts[20][1]) and (self.pts[2][0] < self.pts[0][0]) and self.pts[4][1] > self.pts[14][1]):
                ch1 = 1

        l = [[4, 1], [4, 2], [4, 4]]
        pl = [ch1, ch2]
        if pl in l:
            if (self.distance(self.pts[4], self.pts[11]) < 50) and (
                    self.pts[6][1] > self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and self.pts[18][1] <
                    self.pts[20][1]):
                ch1 = 1

        l = [[3, 4], [3, 0], [3, 1], [3, 5], [3, 6]]
        pl = [ch1, ch2]
        if pl in l:
            if ((self.pts[6][1] > self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and
                 self.pts[18][1] < self.pts[20][1]) and (self.pts[2][0] < self.pts[0][0]) and self.pts[14][1] < self.pts[4][1]):
                ch1 = 1

        l = [[6, 6], [6, 4], [6, 1], [6, 2]]
        pl = [ch1, ch2]
        if pl in l:
            if self.pts[5][0] - self.pts[4][0] - 15 < 0:
                ch1 = 1

        # con for [i][pqz]
        l = [[5, 4], [5, 5], [5, 1], [0, 3], [0, 7], [5, 0], [0, 2], [6, 2], [7, 5], [7, 1], [7, 6], [7, 7]]
        pl = [ch1, ch2]
        if pl in l:
            if ((self.pts[6][1] < self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and
                 self.pts[18][1] > self.pts[20][1])):
                ch1 = 1

        # con for [yj][bfdi]
        l = [[1, 5], [1, 7], [1, 1], [1, 6], [1, 3], [1, 0]]
        pl = [ch1, ch2]
        if pl in l:
            if (self.pts[4][0] < self.pts[5][0] + 15) and (
            (self.pts[6][1] < self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and
             self.pts[18][1] > self.pts[20][1])):
                ch1 = 7

        # con for [uvr]
        l = [[5, 5], [5, 0], [5, 4], [5, 1], [4, 6], [4, 1], [7, 6], [3, 0], [3, 5]]
        pl = [ch1, ch2]
        if pl in l:
            if ((self.pts[6][1] > self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and
                 self.pts[18][1] < self.pts[20][1])) and self.pts[4][1] > self.pts[14][1]:
                ch1 = 1

        # con for [w]
        fg = 13
        l = [[3, 5], [3, 0], [3, 6], [5, 1], [4, 1], [2, 0], [5, 0], [5, 5]]
        pl = [ch1, ch2]
        if pl in l:
            if not (self.pts[0][0] + fg < self.pts[8][0] and self.pts[0][0] + fg < self.pts[12][0] and self.pts[0][0] + fg < self.pts[16][0] and
                    self.pts[0][0] + fg < self.pts[20][0]) and not (
                    self.pts[0][0] > self.pts[8][0] and self.pts[0][0] > self.pts[12][0] and self.pts[0][0] > self.pts[16][0] and self.pts[0][0] > self.pts[20][
                0]) and self.distance(self.pts[4], self.pts[11]) < 50:
                ch1 = 1

        # con for [w]

        l = [[5, 0], [5, 5], [0, 1]]
        pl = [ch1, ch2]
        if pl in l:
            if self.pts[6][1] > self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and self.pts[14][1] > self.pts[16][1]:
                ch1 = 1

        # -------------------------condn for 8 groups  ends

        # -------------------------condn for subgroups  starts
        #
        if ch1 == 0:
            ch1 = 'S'
            if self.pts[4][0] < self.pts[6][0] and self.pts[4][0] < self.pts[10][0] and self.pts[4][0] < self.pts[14][0] and self.pts[4][0] < self.pts[18][0]:
                ch1 = 'A'
            if self.pts[4][0] > self.pts[6][0] and self.pts[4][0] < self.pts[10][0] and self.pts[4][0] < self.pts[14][0] and self.pts[4][0] < self.pts[18][
                0] and self.pts[4][1] < self.pts[14][1] and self.pts[4][1] < self.pts[18][1]:
                ch1 = 'T'
            if self.pts[4][1] > self.pts[8][1] and self.pts[4][1] > self.pts[12][1] and self.pts[4][1] > self.pts[16][1] and self.pts[4][1] > self.pts[20][1]:
                ch1 = 'E'
            if self.pts[4][0] > self.pts[6][0] and self.pts[4][0] > self.pts[10][0] and self.pts[4][0] > self.pts[14][0] and self.pts[4][1] < self.pts[18][1]:
                ch1 = 'M'
            if self.pts[4][0] > self.pts[6][0] and self.pts[4][0] > self.pts[10][0] and self.pts[4][1] < self.pts[18][1] and self.pts[4][1] < self.pts[14][1]:
                ch1 = 'N'

        if ch1 == 2:
            if self.distance(self.pts[12], self.pts[4]) > 42:
                ch1 = 'C'
            else:
                ch1 = 'O'

        if ch1 == 3:
            if (self.distance(self.pts[8], self.pts[12])) > 72:
                ch1 = 'G'
            else:
                ch1 = 'H'

        if ch1 == 7:
            if self.distance(self.pts[8], self.pts[4]) > 42:
                ch1 = 'Y'
            else:
                ch1 = 'J'

        if ch1 == 4:
            ch1 = 'L'

        if ch1 == 6:
            ch1 = 'X'

        if ch1 == 5:
            if self.pts[4][0] > self.pts[12][0] and self.pts[4][0] > self.pts[16][0] and self.pts[4][0] > self.pts[20][0]:
                if self.pts[8][1] < self.pts[5][1]:
                    ch1 = 'Z'
                else:
                    ch1 = 'Q'
            else:
                ch1 = 'P'

        if ch1 == 1:
            if (self.pts[6][1] > self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and self.pts[14][1] > self.pts[16][1] and self.pts[18][1] > self.pts[20][
                1]):
                ch1 = 'B'
            if (self.pts[6][1] > self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and self.pts[18][1] < self.pts[20][
                1]):
                ch1 = 'D'
            if (self.pts[6][1] < self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and self.pts[14][1] > self.pts[16][1] and self.pts[18][1] > self.pts[20][
                1]):
                ch1 = 'F'
            if (self.pts[6][1] < self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and self.pts[18][1] > self.pts[20][
                1]):
                ch1 = 'I'
            if (self.pts[6][1] > self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and self.pts[14][1] > self.pts[16][1] and self.pts[18][1] < self.pts[20][
                1]):
                ch1 = 'W'
            if (self.pts[6][1] > self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and self.pts[18][1] < self.pts[20][
                1]) and self.pts[4][1] < self.pts[9][1]:
                ch1 = 'K'
            if ((self.distance(self.pts[8], self.pts[12]) - self.distance(self.pts[6], self.pts[10])) < 8) and (
                    self.pts[6][1] > self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and self.pts[18][1] <
                    self.pts[20][1]):
                ch1 = 'U'
            if ((self.distance(self.pts[8], self.pts[12]) - self.distance(self.pts[6], self.pts[10])) >= 8) and (
                    self.pts[6][1] > self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and self.pts[18][1] <
                    self.pts[20][1]) and (self.pts[4][1] > self.pts[9][1]):
                ch1 = 'V'

            if (self.pts[8][0] > self.pts[12][0]) and (
                    self.pts[6][1] > self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and self.pts[18][1] <
                    self.pts[20][1]):
                ch1 = 'R'

        if ch1 == 1 or ch1 =='E' or ch1 =='S' or ch1 =='X' or ch1 =='Y' or ch1 =='B':
            if (self.pts[6][1] > self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and self.pts[18][1] > self.pts[20][1]):
                ch1=" "



        print(self.pts[4][0] < self.pts[5][0])
        if ch1 == 'E' or ch1=='Y' or ch1=='B':
            if (self.pts[4][0] < self.pts[5][0]) and (self.pts[6][1] > self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and self.pts[14][1] > self.pts[16][1] and self.pts[18][1] > self.pts[20][1]):
                ch1="next"


        if ch1 == 'Next' or 'B' or 'C' or 'H' or 'F' or 'X':
            if (self.pts[0][0] > self.pts[8][0] and self.pts[0][0] > self.pts[12][0] and self.pts[0][0] > self.pts[16][0] and self.pts[0][0] > self.pts[20][0]) and (self.pts[4][1] < self.pts[8][1] and self.pts[4][1] < self.pts[12][1] and self.pts[4][1] < self.pts[16][1] and self.pts[4][1] < self.pts[20][1]) and (self.pts[4][1] < self.pts[6][1] and self.pts[4][1] < self.pts[10][1] and self.pts[4][1] < self.pts[14][1] and self.pts[4][1] < self.pts[18][1]):
                ch1 = 'Backspace'


        if ch1=="next" and self.prev_char!="next":
            if self.ten_prev_char[(self.count-2)%10]!="next":
                if self.ten_prev_char[(self.count-2)%10]=="Backspace":
                    self.str=self.str[0:-1]
                else:
                    if self.ten_prev_char[(self.count - 2) % 10] != "Backspace":
                        self.str = self.str + self.ten_prev_char[(self.count-2)%10]
            else:
                if self.ten_prev_char[(self.count - 0) % 10] != "Backspace":
                    self.str = self.str + self.ten_prev_char[(self.count - 0) % 10]


        if ch1=="  " and self.prev_char!="  ":
            self.str = self.str + "  "

        self.prev_char=ch1
        self.current_symbol=ch1
        self.count += 1
        self.ten_prev_char[self.count%10]=ch1


        if len(self.str.strip())!=0:
            st=self.str.rfind(" ")
            ed=len(self.str)
            word=self.str[st+1:ed]
            self.word=word
            if len(word.strip())!=0:
                ddd.check(word)
                lenn = len(ddd.suggest(word))
                if lenn >= 4:
                    self.word4 = ddd.suggest(word)[3]

                if lenn >= 3:
                    self.word3 = ddd.suggest(word)[2]

                if lenn >= 2:
                    self.word2 = ddd.suggest(word)[1]

                if lenn >= 1:
                    self.word1 = ddd.suggest(word)[0]
            else:
                self.word1 = " "
                self.word2 = " "
                self.word3 = " "
                self.word4 = " "


    
    def update_suggestions(self):
        if not self.ddd or not self.word.strip():
            self.word1 = self.word2 = self.word3 = self.word4 = ""
            return
        
        try:
            suggestions = self.ddd.suggest(self.word)[:4]
            self.word1 = suggestions[0] if len(suggestions) > 0 else ""
            self.word2 = suggestions[1] if len(suggestions) > 1 else ""
            self.word3 = suggestions[2] if len(suggestions) > 2 else ""
            self.word4 = suggestions[3] if len(suggestions) > 3 else ""
        except:
            self.word1 = self.word2 = self.word3 = self.word4 = ""
    
    def video_loop(self):
        try:
            ok, frame = self.vs.read()
            if not ok:
                self.root.after(10, self.video_loop)
                return
            
            frame = cv2.flip(frame, 1)
            self.frame_count += 1
            
            # FPS
            self.fps_counter += 1
            if (time.time() - self.fps_start_time) > 1:
                self.fps = self.fps_counter
                self.fps_counter = 0
                self.fps_start_time = time.time()
                self.fps_label.config(text=f"FPS: {self.fps}")
            
            # Hand detection
            hands = self.hd.findHands(frame, draw=True, flipType=True)
            
            # Update video
            cv2image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(cv2image)
            imgtk = ImageTk.PhotoImage(image=img)
            self.panel.imgtk = imgtk
            self.panel.config(image=imgtk)
            
            # Process every Nth frame
            if (self.frame_count % self.PROCESS_EVERY_N_FRAMES == 0) and hands:
                hand = hands[0]
                x, y, w, h = hand['bbox']
                
                try:
                    y_start = max(0, y - self.offset)
                    y_end = min(frame.shape[0], y + h + self.offset)
                    x_start = max(0, x - self.offset)
                    x_end = min(frame.shape[1], x + w + self.offset)
                    
                    image = frame[y_start:y_end, x_start:x_end]
                    
                    if image.size > 0:
                        handz = self.hd2.findHands(image, draw=False, flipType=True)
                        
                        if handz:
                            hand_crop = handz[0]
                            self.pts = hand_crop['lmList']
                            
                            white = self.draw_hand_skeleton(self.pts, w, h)
                            predicted = self.predict(white)
                            stable = self.smooth_prediction(predicted)
                            
                            if stable and stable not in ['', ' ', None]:
                                self.current_symbol = stable
                            
                            img2 = Image.fromarray(white)
                            imgtk2 = ImageTk.PhotoImage(image=img2)
                            self.panel2.imgtk = imgtk2
                            self.panel2.config(image=imgtk2)
                except Exception as e:
                    print(f"Error: {e}")
            
            # Update UI
            self.panel3.config(text=self.current_symbol if self.current_symbol else "-")
            self.panel5.config(text=self.str)
            self.update_suggestions()
            self.b1.config(text=self.word1)
            self.b2.config(text=self.word2)
            self.b3.config(text=self.word3)
            self.b4.config(text=self.word4)
            
        except Exception as e:
            print(f"Loop error: {e}")
        
        finally:
            self.root.after(1, self.video_loop)
    
    def action1(self):
        if self.word1:
            self.str = self.str[:self.str.rfind(self.word)] + self.word1 + " "
    
    def action2(self):
        if self.word2:
            self.str = self.str[:self.str.rfind(self.word)] + self.word2 + " "
    
    def action3(self):
        if self.word3:
            self.str = self.str[:self.str.rfind(self.word)] + self.word3 + " "
    
    def action4(self):
        if self.word4:
            self.str = self.str[:self.str.rfind(self.word)] + self.word4 + " "
    
    def speak_fun(self):
        if not self.is_speaking and self.str.strip():
            self.is_speaking = True
            def speak():
                try:
                    self.speak_engine.say(self.str)
                    self.speak_engine.runAndWait()
                finally:
                    self.is_speaking = False
            threading.Thread(target=speak, daemon=True).start()
    
    def clear_fun(self):
        self.str = ""
        self.word = ""
        self.current_symbol = ""
        self.word1 = self.word2 = self.word3 = self.word4 = ""
    
    def destructor(self):
        print("Closing...")
        self.vs.release()
        cv2.destroyAllWindows()
        self.root.destroy()

if __name__ == "__main__":
    print("Starting...")
    app = OptimizedSignLanguageApp()
    app.video_loop()
    app.root.mainloop()