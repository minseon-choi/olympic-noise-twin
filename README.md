# 🎶 올림픽공원 야외 페스티벌 소음 트윈
(한국체육산업개발(주) 공공데이터 활용 경진대회)

**team. 떠든사람** : 최민선, 양지요

공연 일정·관람객, 실측 바람, 건물 높이로 올림픽공원 야외 페스티벌 소음이 주변 아파트 몇 층까지 닿는지 계산하고, 시뮬레이터로 소음이 얼마나 줄어드는지 보여주는 웹 서비스

## 🛠 기술 스택 (Tech Stack)

![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![Three.js](https://img.shields.io/badge/Three.js-000000?style=for-the-badge&logo=threedotjs&logoColor=white)
![WebGL](https://img.shields.io/badge/WebGL-990000?style=for-the-badge&logo=webgl&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![OpenStreetMap](https://img.shields.io/badge/OpenStreetMap-7EBC6F?style=for-the-badge&logo=openstreetmap&logoColor=white)

## ✨ 주요 기능 (Key Features)

- 🗺️ **소음 지도 · 2025 야외 공연 리플레이**
  - 2025년 올림픽공원 야외 페스티벌 5개(13일)를 날짜·시각별로 재생
  - 55dB 이상 구역을 히트맵과 5dB 간격 등음선으로 3D 지도에 표시
  - 소음 지도 높이를 10층(30m)·지면(4m)으로 바꿔 보며 고층으로 넘어가는 소리 확인
  - 아파트 외벽을 층 높이별 소음으로 칠해 몇 층부터 기준을 넘는지 표시
- 🎛️ **소음 조절 시뮬레이터**
  - 무대 출력, 스피커 방향, 무대 위치(88호수수변무대로 옮기기), 종료 시각을 바꾸면 기준 넘는 세대·동 수가 대책 전후로 얼마나 줄어드는지 표시
  - "이 시각 최적 조합 찾기"로 초과 세대가 가장 적은 조합을 자동 탐색
- 🏢 **주거지별 피해**
  - 단지 4곳과 그 밖의 주거지(성내동 등)별로 "전체 ○세대 중 ○세대 기준 초과"와 동 수 표시
  - 소음·진동관리법 시행규칙 별표 8 생활소음 규제기준(주거지역·확성기 옥외 설치: 아침·저녁 60dB, 주간 65dB, 야간 60dB)으로 판정
  - 소음 지도 위 서랍으로 지도를 보면서 바로 확인
- 📑 **근거**
  - 시뮬레이터 효과: 하루 시간대별 기준 넘는 세대 수를 대책 전후로 비교
  - 사용한 공공데이터와 출처 정리

## 📊 사용 데이터

| 데이터 | 출처 |
|---|---|
| 2025 공연명·시간대별 관람객 수, 올림픽공원 대관 정보 | 한국체육산업개발(주) · 문화공공데이터광장 |
| S-DoT 센서 위치·시간별 소음·기온 (2025) | 서울시 |
| 방재기상관측(AWS) 송파 시간별 풍향·풍속 (2025) | 기상청 |
| 공동주택 단지 면적 정보(K-apt) · 단지별 실제 세대 수 | 국토교통부 |
| 건물 모양·높이, 도로, 공원, 호수 | OpenStreetMap |

## 📁 폴더 구조

```
├── index.html          화면 · 소음 모델 · 3D 지도 (Three.js)
├── osm.json            OpenStreetMap 지도 데이터
├── sdot.js             S-DoT 소음·기온 (자동 생성)
├── wind.js             기상청 AWS 풍향·풍속 (자동 생성)
├── kapt.js             K-apt 단지별 세대 수 (자동 생성)
├── fonts/              SUIT 글꼴
├── tools/
│   ├── build_sdot.py   S-DoT 원본 CSV → sdot.js
│   ├── build_wind.py   기상청 AWS CSV(data/wind/) → wind.js
│   └── build_kapt.py   K-apt 엑셀(data/) → kapt.js
└── data/               원본 데이터 (깃 제외)
```

> 지도 토큰이 필요 없습니다. `index.html`이 `osm.json`을 불러오므로 Live Server나 GitHub Pages처럼 웹 서버로 열어야 합니다.

<details>
<summary>🔊 소음 모델</summary>

공연 사운드(거리 감쇠, 공기 흡음, 지면 효과, 풍향 보정, 스피커 지향성, 야간 기온역전, 건물 차폐) + 입·퇴장 인파 + 도로 교통 소음을 에너지 합산합니다.

- 건물 차폐: 무대와 받는 지점 사이 건물 높이(OSM)로 회절 감쇠를 계산하고, 틈새·반사로 새어 드는 소리를 감안해 최대 10dB까지만 적용합니다.
- 층별 계산: 아파트마다 여러 높이에서 소음을 따로 계산하고, 기준을 넘는 층이 하나라도 있으면 1동으로 셉니다.
- 세대 수: 건물 바닥면적 × 층수를 세대당 면적으로 나눈 추정값이며, 세대당 면적은 K-apt 실제 세대 수(잠실 파크리오·올림픽선수기자촌·올림픽파크포레온)로 맞췄습니다.
- 무대 스피커 소리 크기는 현장에서 직접 잰 값이 없어 비슷한 야외공연 수준으로 어림잡았습니다. dB 숫자 자체보다 대책 전후로 얼마나 줄었는지를 보는 것이 정확합니다.
- 잠실 파크리오, 올림픽선수기자촌, 올림픽파크포레온은 전체 동 중 소음 영향권 내의 동만 사용했습니다.

지도 위 선은 같은 소음 크기를 이은 등음선(5dB 간격)이고, 퍼져 나가는 파동 움직임은 시각 효과입니다.
</details>

## 📚 데이터 출처

한국체육산업개발(주) · 문화공공데이터광장 · 서울특별시 S-DoT · 기상청 기상자료개방포털 · 국토교통부(K-apt) · © OpenStreetMap contributors
