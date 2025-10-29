
import os
import random
import json as js
import time
from datetime import datetime as dt
import threading
from collections import deque
import sys


class DummySensor:
    def __init__(self): #생성자. 클래스가 만들어질 때 자동으로 실행된다.
        self.env_values = { #딕셔너리 형식으로 만들어져 있다. 
            "mars_base_internal_temperature": 0, #내부 온도
            "mars_base_external_temperature": 0, #외부 온도
            "mars_base_internal_humidity": 0, #내부 습도
            "mars_base_external_illuminance": 0, #외부 광량
            "mars_base_internal_co2": 0, #내부 CO2
            "mars_base_internal_oxygen": 0 #내부 O2
        }
        self.log_path = "sensor_log.txt"

        if not os.path.exists(self.log_path):
            with open(self.log_path, "w", encoding="utf-8") as f:
                f.write("datetime, internal_temp, external_temp, internal_humidity, external_illuminanace, internal_co2, internal_oxygen \n")

    def set_env(self): #환경값 setting method (값을 random으로 채운다.)
        self.env_values["mars_base_internal_temperature"] = round(random.uniform(18, 30), 2) #18과 30 사이의 랜덤 정수
        self.env_values["mars_base_external_temperature"] = round(random.uniform(0,21), 2)
        self.env_values["mars_base_internal_humidity"] = round(random.uniform(50,60), 2)
        self.env_values["mars_base_external_illuminance"] = round(random.uniform(500, 715), 2)
        self.env_values["mars_base_internal_co2"] = round(random.uniform(0.02,0.1), 2)
        self.env_values["mars_base_internal_oxygen"] = round(random.uniform(4,7), 2)

    def get_env(self):
        # 여기서부터 보너스 내용

        now = dt.now().strftime("%Y년 %m월 %d일 %H시 %M분 %S초")
        data_line = f"{now}\n 내부 온도: {self.env_values['mars_base_internal_temperature']}℃, 외부 온도: {self.env_values['mars_base_external_temperature']}℃,"
        data_line += f"내부 습도: {self.env_values['mars_base_internal_humidity']}%, 외부 광량: {self.env_values['mars_base_external_illuminance']}lux, "
        data_line += f"내부 CO2 농도: {self.env_values['mars_base_internal_co2']} %, 내부 O2 농도: {self.env_values['mars_base_internal_oxygen']}%\n "

        with open("sensor_log.txt", "a", encoding="utf-8") as f:
            f.write(data_line)


        #보너스 내용 끝
        return self.env_values
    


class MissionComputer: #MissionComputer 클래스의 설계도
    
    def __init__(self): #생성자. 클래스가 만들어질 때 자동으로 실행된다.
        self.env_values = { #딕셔너리 형식으로 만들어져 있다. 
            "mars_base_internal_temperature": 0, #내부 온도
            "mars_base_external_temperature": 0, #외부 온도
            "mars_base_internal_humidity": 0, #내부 습도
            "mars_base_external_illuminance": 0, #외부 광량
            "mars_base_internal_co2": 0, #내부 CO2
            "mars_base_internal_oxygen": 0 #내부 O2
        }

        self.ds = DummySensor() #DummySensor 클래스를 ds 라는 이름으로 인스턴스화. mc.self.ds 하면 DummySensor를 가져올 수 있다.
        self.stop_flag = threading.Event() #연속 출력을 stop하는 이벤트 객체.


        self.history = {k: deque(maxlen=60) for k in self.env_values.keys()} #각 항목별 최근 측정값(최대 60개)를 저장하는 deque

    def get_sensor_data(self): #5초마다 센서 데이터를 읽고 화면에 출력됨
        counter = 0
    
        while not self.stop_flag.is_set(): #self.stop_flag가 set()되기 전까지 반복:
            
            self.ds.set_env() #더미센서에서 새 데이터 생성 (instance)
            sensor_data = self.ds.get_env() #미션컴퓨터 -> 더미센서 -> get_env()를 해서 센서 데이터를 가져옴

            self.env_values.update(sensor_data) #계속 sensor_data를 업데이트함


            for k, v in sensor_data.items(): #위에서 정의한 메모리 60개짜리 self.history에ㅔ
                self.history[k].append(v) #최근 60개 데이터를 기록함

            print("\n --미션 컴퓨터 환경 데이터 --")
            json_output = js.dumps(self.env_values, indent=4, ensure_ascii=False)
            print(json_output)
            print("-----------------------------")

            counter += 1 #한 번 출력할 때마다 카운터가 올라감

            if counter % 60 == 0: #60회 * 5초 = 약 5분마다 평균값 계산 및 출력함
                avg_values = {k: round(sum(self.history[k]) / len(self.history[k]), 3)
                              for k in self.history if len(self.history[k]) > 0}
                print(" ==== 최근 5 분 평균값 ====")
                print(js.dumps(avg_values, indent=4, ensure_ascii=False))
                print("=================")
            time.sleep(5) #5초 대기 후 다음 센서값을 가져옴
        print("System stopped...") #While loop를 빠져나오면 루프 종료


    def stop(self): #stop_vlag를 True로 설정, 루프 중단해줌.
        self.stop_flag.set()

def keyboard_listener(mc: MissionComputer): #q값을 입력하면 stop하게 만드는 키보드 입력 thread
    while True:
        cmd = input("종료하려면 'q' 입력하고 Enter 누르시오: ")
        if cmd.lower() == 'q':
            mc.stop() #메인 루프 정지
            break

def main():
    RunComputer = MissionComputer() #미션 컴퓨터 인스턴스 생성!

    t_listener = threading.Thread(target=keyboard_listener, args =(RunComputer,), daemon = True) # 메인 코드가 돌아가는 동안 동시에 키보드 입력을 감시하는 thread
    t_listener.start() #실행!.  키보드 입력을 별도의 스레드로 실행하는 코드. daemon = True: 데몬 스레드로 실행되며, 데몬 스레드는 메인 프로그램 종료 시 자동 정리됨.

    RunComputer.get_sensor_data() #센서 데이터 지속 출력(메인 루프)

    t_listener.join() #키보드 스레드 종료 대기

if __name__ == "__main__":
    main()
