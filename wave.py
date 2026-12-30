import cv2
import numpy as np

# 1. 시뮬레이션 및 영상 설정
HEIGHT, WIDTH = 400, 400 # 실제 시뮬레이션 공간 크기~

arr = np.full((HEIGHT, WIDTH), 0.4) # (c * deltaT / h)**2 의 값을 공간의 각 점마다 매핑하여, 매질면 속도 차이를 구현해둠. ㅇㅋ? 
#arr[200:300, 1:-1]= 0.1              ## 200:500, 1:-1   ## 600:-1, 200:400

friction= 1 # 감쇠 계수

rec_x= 50          ##500 #녹화(테스트) 할 좌표. 프로그램 종료시 plot으로 그래프 띄워줌~~
rec_y= 50          ##500


#sin 함수 정보. 지금은 주석처리해두고 안쓰는중.
sinWave= [(399, 375, 100), (399, 425, 100)] # x,y, 주기(10의 배수만 가능)         ##xy = 500 +- 200 상하좌우 4개

FPS= 60 #찍을 영상의 FPS
display_size = (1000, 1000) #보여지는 크기. 시뮬레이션 크기를 이 크기에 맞춰 확대/축소함.


gamma = 0.4 # 뭐더라ㅏㅏ... 아, 색감 변화를 극대화하려고 지수를 설정했던것 같넹

##################################################### # 십자가로 점 찍는 함수
def makeDot(x,y,n=3):
    a=[]
    for i in range(n):
        a.append((x+i+1, y))
        a.append((x-i-1, y))
        a.append((x, y+1+i))
        a.append((x, y-1-i))
    return a
########################################################
overlay= np.ones((HEIGHT, WIDTH, 3), dtype=np.uint8)*100

alpha_map = arr[:, :, np.newaxis]
alpha_map= (overlay.astype(float) * alpha_map).astype(np.uint8)
#########################################################
res= []
frame=0

pi= 3.141592653589793238
########################################################
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter('wave_simulation.mp4', fourcc, FPS, display_size)
########################################################
wave_field_past = np.zeros((HEIGHT, WIDTH), dtype=np.float32)
wave_field = np.zeros((HEIGHT, WIDTH), dtype=np.float32)
wave_field_next = np.zeros((HEIGHT, WIDTH), dtype=np.float32)
######################################################


print("시뮬레이션 및 녹화를 시작합니다...")

#노가다로 점찍어 두기
#간단한 테스트용임. 나중에 바꾸면 더 활용가능.
wave_field[30][30]= 1
wave_field[31][31]= 1
wave_field[31][30]= 1
wave_field[30][31]= 1
wave_field[-31][-31]= -1
wave_field[-32][-32]= -1
wave_field[-31][-32]= -1
wave_field[-32][-31]= -1

while True:
    frame+= 1
    #for x,y,p in sinWave:
    #    wave_field[x][y]= np.sin(2*pi*frame/p)      #sin 파 찍는 부분.

    wave_field_next[1:-1, 1:-1]= 2*wave_field[1:-1, 1:-1]-wave_field_past[1:-1, 1:-1] + \
        arr[1:-1, 1:-1] * (wave_field[1:-1, 2:]+wave_field[1:-1, :-2]+wave_field[2:, 1:-1]+wave_field[:-2, 1:-1]-4*wave_field[1:-1, 1:-1]) # numpy의 행렬로 계산 최적화해둠. 안하면 많이 느림;;

    '''
    for i in range(1, len(wave_field) - 1):
        for j in range(1, len(wave_field[0]) - 1):
            wave_field_next[i, j] = (
                2 * wave_field[i, j]
                - wave_field_past[i, j]
                + arr[i, j] * (
                    wave_field[i, j + 1]
                    + wave_field[i, j - 1]
                    + wave_field[i + 1, j]
                    + wave_field[i - 1, j]
                    - 4 * wave_field[i, j]
                )
            )
    '''
    
    wave_field_next[1:-1, 1:-1] *= friction # 감쇠

    #이 부분 너무 비효율 적이야... 아쉬워라
    wave_field_past= wave_field.copy() 
    wave_field= wave_field_next.copy()

    #값 녹화
    if wave_field[rec_x][rec_y] != 0:
        res.append(wave_field[rec_x][rec_y]*100)
    print(wave_field[rec_x][rec_y]*100)

    # wave_field의 값을 기반으로 얼마나 색감을 줄것인지 정하는 부분.
    img = alpha_map.copy()
    amplitude = np.clip(np.abs(wave_field) * 255, 0, np.abs(wave_field) * 255).astype(np.uint8)

    norm_data= amplitude / 255.0

    transformed = np.power(norm_data, gamma)

    amplitude= transformed*255.0

        #이 코드는 봐도봐도 신기하다니까
    img[(wave_field > 0) & (abs(wave_field) >= 0.01), 2] = amplitude[(wave_field > 0) & (abs(wave_field) >= 0.01)]  # 파란색 채널 (RGB 중 B)
    img[(wave_field < 0) & (abs(wave_field) >= 0.01), 0] = amplitude[(wave_field < 0) & (abs(wave_field) >= 0.01)]  # 빨간색 채널 (RGB 중 R)

    #이미지 보여주기 위한 크기 변경.
    img_large = cv2.resize(img, display_size, interpolation=cv2.INTER_LINEAR)

    cv2.imshow('2D Wave Simulation', img_large)

    out.write(img_large) #비디오

    if cv2.waitKey(1) & 0xFF == ord('q'):
        print("사용자에 의해 시뮬레이션이 중단되었습니다.")
        break


out.release()
cv2.destroyAllWindows()
print("영상 저장이 완료되었습니다: wave_simulation.mp4")

import matplotlib.pyplot as plt

plt.plot(list(map(int, range(1, len(res)+1))), res)
plt.show()
