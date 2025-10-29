
import os
import random
import json as js
import time
from datetime import datetime as dt
import threading
from collections import deque
import sys
import platform #새롭게 추가된 라이브러리 library이며: 
import ctypes #역시 새롭게 추가된 라이브러리이며, 


def get_cpu_percent(interval=0.5):
    """Windows용 CPU 사용률 측정 (외부 라이브러리 없이)"""
    idle_time = ctypes.c_ulonglong(0)
    kernel_time = ctypes.c_ulonglong(0)
    user_time = ctypes.c_ulonglong(0)

    # 첫 번째 샘플
    ctypes.windll.kernel32.GetSystemTimes(
        ctypes.byref(idle_time),
        ctypes.byref(kernel_time),
        ctypes.byref(user_time)
    )
    t1_idle, t1_kernel, t1_user = idle_time.value, kernel_time.value, user_time.value
    time.sleep(interval)
    # 두 번째 샘플
    ctypes.windll.kernel32.GetSystemTimes(
        ctypes.byref(idle_time),
        ctypes.byref(kernel_time),
        ctypes.byref(user_time)
    )
    t2_idle, t2_kernel, t2_user = idle_time.value, kernel_time.value, user_time.value

    idle = t2_idle - t1_idle
    total = (t2_kernel - t1_kernel) + (t2_user - t1_user)
    if total == 0:
        return 0.0
    cpu_percent = 100.0 * (1 - (idle / total))
    return round(cpu_percent, 2)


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

class MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [
        ("dwLength", ctypes.c_ulong),
        ("dwMemoryLoad", ctypes.c_ulong),
        ('ullTotalPhys', ctypes.c_ulonglong),
        ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong),
        ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong),
        ("ullAvailVirtual", ctypes.c_ulonglong),
        ("ullAvailExtendedVirtual", ctypes.c_ulonglong)
    ]    


class MissionComputer:
    
    def __init__(self): #생성자. 클래스가 만들어질 때 자동으로 실행된다.
        self.env_values = { #딕셔너리 형식으로 만들어져 있다. 
            "mars_base_internal_temperature": 0, #내부 온도
            "mars_base_external_temperature": 0, #외부 온도
            "mars_base_internal_humidity": 0, #내부 습도
            "mars_base_external_illuminance": 0, #외부 광량
            "mars_base_internal_co2": 0, #내부 CO2
            "mars_base_internal_oxygen": 0 #내부 O2
        }

        self.ds = DummySensor() #DummySensor 클래스를 ds 라는 이름으로 인스턴스화
        self.stop_flag = threading.Event()


        self.history = {k: deque(maxlen=60) for k in self.env_values.keys()}

    def get_sensor_data(self): #get sensor data 메서드 정의
        counter = 0
    
        while not self.stop_flag.is_set():
            
            self.ds.set_env()
            sensor_data = self.ds.get_env()

            self.env_values.update(sensor_data)


            for k, v in sensor_data.items():
                self.history[k].append(v)

            print("\n --미션 컴퓨터 환경 데이터 --")
            json_output = js.dumps(self.env_values, indent=4, ensure_ascii=False)
            print(json_output)
            print("-----------------------------")

            counter += 1

            if counter % 60 == 0:
                avg_values = {k: round(sum(self.history[k]) / len(self.history[k]), 3)
                              for k in self.history if len(self.history[k]) > 0}
                print(" ==== 최근 5 분 평균값 ====")
                print(js.dumps(avg_values, indent=4, ensure_ascii=False))
                print("=================")
            time.sleep(5)
        print("System stopped...")


    def stop(self):
        self.stop_flag.set()

    def get_mission_computer_info(self): 
            #운영체제, CPU, 메모리 등 시스템 정보를 JSON으로 출력함        
            # 여기서 필요한 것은:
            # 운영 체제(platform.system())
            # 운영 체제 버젼 (platform.version())
            # CPU 타입 (platform.processor() / platform.machine())
            # CPU 코어 수 (os.cpu_count())
            # 메모리 크기 (ctypes 활용, GlobalMemoryStatusEx> MB/GB 단위 변환
        info = {} # 빈 딕셔너리로 info를 선언하고,
        try:
            info["os"] = platform.system()
            info["os_version"] = platform.version()
            info["cpu_type"] = platform.processor() or platform.machine()
            info["cpu_cores"] = os.cpu_count()

            # 윈도우즈 메모리 총량(GB)

            stat = MEMORYSTATUSEX()
            stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))
            info["memory_total_gb"] = round(stat.ullTotalPhys / (1024**3), 2)
            
        except Exception as e:
            info["error"] = str(e)
        print("\n -- 미션 컴퓨터 정보 --")
        print(js.dumps(info, indent=4, ensure_ascii=False)) #try-error 끝난 뒤에는 info를 dump한다.
        print("-------------------")
        return info #info return





    def get_mission_computer_load(self): # 현재 메모리 사용률 / CPU 사용률 추정
        #여기서 필요한 것은:
        #CPU 사용량 (%)
        # ->os.getloadavg()
        # 메모리 사용량 (%)
        # ->ctypes

        load = {}
        try: 

            stat = MEMORYSTATUSEX()
            stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))

            load["memory_percent"] = stat.dwMemoryLoad #메모리 사용률



            load["cpu_percent_est"] = get_cpu_percent(0.5) #추후 개선(Windows는 cpu 사용률이 없음)

        except Exception as e: #안되면 error가 뜨는 것이다.
            load["error"] = str(e)

        print("\n --미션 컴퓨터 부하 --")
        print(js.dumps(load, indent=4, ensure_ascii=False))
        print("---------------------------")
        return load





def keyboard_listener(mc: MissionComputer): #"q" 입력시 모든 루프 종료!
    while True:
        cmd = input("종료하려면 'q' 입력하고 Enter 누르시오: ")
        if cmd.lower() == 'q':
            mc.stop() #이게 stop_flag를 True로 바꿔준다
            break

def main():
    RunComputer = MissionComputer()
    #실행 시 바로
    RunComputer.get_mission_computer_load() #시스템 정보 출력 (1회)
    RunComputer.get_mission_computer_info() #부하 정보 출력 (1회)

    t_listener = threading.Thread(target=keyboard_listener, args =(RunComputer,), daemon = True)
    t_listener.start() #백그라운드에서 시작: 'q' 입력 감지용 스레드

    RunComputer.get_sensor_data() #센서데이터는 지속적으로 출력된다

    t_listener.join() # 키보드 입력 스레드 종료 대기

if __name__ == "__main__":
    main()



# 필요한 미션 컴퓨터의 시스템 정보

# 운영체계

# 운영체계 버전

