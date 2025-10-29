import os
import random
from datetime import datetime as dt

class DummySensor:
    def __init__(self): #생성자. 클래스가 만들어질 때 자동으로 실행된다.
        self.env_values = { #딕셔너리 형식으로 만들어져 있다. 
            "mars_base_internal_temperature": 0, #내부 온도
            "mars_base_external_temperature": 0, #외부 온도
            "mars_base_internal_humidity": 0, #내부 습도
            "mars_base_external_illuminance": 0, #외부 광량
            "mars_base_internal_co2": 0, #내부 CO2
            "mars_base_internal_oxygen": 0 #내부 O2
        }                                   #죄다 0으로 설정해 준다.
        self.log_path = "sensor_log.txt" # .py 파일이 있는 위치의 sensor_log.txt라는 파일에 뭔가를 해야 한다는 것을 알려줌

        if not os.path.exists(self.log_path): #sensor_log.txt가 없으면
            with open(self.log_path, "w", encoding="utf-8") as f: #sensor_log.txt를 새로 만들어주고
                f.write("datetime, internal_temp, external_temp, internal_humidity, external_illuminance, internal_co2, internal_oxygen \n") # 다음 항목들을 적어준다.

    def set_env(self): #환경값 setting method (dictionary 형태의 self.env_values 값을 random으로 채운다.)
        self.env_values["mars_base_internal_temperature"] = round(random.uniform(18, 30), 2) #18과 30 사이의 random한 실수를 소숫점 2자리까지 
        self.env_values["mars_base_external_temperature"] = round(random.uniform(0,21), 2) #반올림해서 setting한다.
        self.env_values["mars_base_internal_humidity"] = round(random.uniform(50,60), 2)
        self.env_values["mars_base_external_illuminance"] = round(random.uniform(500, 715), 2)
        self.env_values["mars_base_internal_co2"] = round(random.uniform(0.02,0.1), 2)
        self.env_values["mars_base_internal_oxygen"] = round(random.uniform(4,7), 2)

    def get_env(self):
        # 여기서부터 보너스 내용

        now = dt.now().strftime("%Y년 %m월 %d일 %H시 %M분 %S초") #현재 시간을 dt.now()로 가져온다.
        data_line = f"{now}\n 내부 온도: {self.env_values['mars_base_internal_temperature']}℃, 외부 온도: {self.env_values['mars_base_external_temperature']}℃,"
        data_line += f"내부 습도: {self.env_values['mars_base_internal_humidity']}%, 외부 광량: {self.env_values['mars_base_external_illuminance']}lux, "
        data_line += f"내부 CO2 농도: {self.env_values['mars_base_internal_co2']} %, 내부 O2 농도: {self.env_values['mars_base_internal_oxygen']}%\n "
        # data_line(string)을 만들어서 내부온도, 외부 온도, , 내부 습도, 외부 광량, 내부 CO2 농도, 내부 O2 농도를 차례대로 덕지덕지 붙이고...
        with open("sensor_log.txt", "a", encoding="utf-8") as f: #sensor_log.txt를 열어서 "a"ppend 모드로
            f.write(data_line) #data_line을 적어준다.


        #보너스 내용 끝
        return self.env_values #원래 get_env는 이것만 하면 된다.
    



def main():
    ds = DummySensor() #ds라는 인스턴스를 정의해 주고
    ds.set_env()       # ds의 self.env_values에 랜덤 값을 죄다 배정해준 뒤에
    print(ds.get_env()) #ds.get_env 출력값을 출력해 준다!
    





if __name__ == "__main__":
    main()