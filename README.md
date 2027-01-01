# Mechwarrior 5 Clans 비공식 한글 패치
[![GitHub](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/TariTomo/Mechwarrior-5-Clans-Korean-Localization/blob/master/LICENSE)
[Steam - Tari_Tomo](https://steamcommunity.com/id/Tari_Tomo/)
![맥워리어 온라인 비공식 한글패치](./screenshots/main.jpg)

### 멕워리어 5 / 멕워리어 온라인 한국 커뮤니티
| 디시인사이드 배틀테크-맥워리어 갤러리 | 멕워리어 온라인 네이버 카페 |
|:-------------:|:-------------:|
| [![디시인사이드 배틀테크-맥워리어 갤러리](./screenshots/dcgall.jpg)](https://gall.dcinside.com/mgallery/board/lists?id=mwo) | [![멕워리어 온라인 네이버 카페](./screenshots/navercafe.PNG)](https://cafe.naver.com/mechon) |

<br>

[맥워리어5 클랜 (Steam, PC)](https://store.steampowered.com/app/2000890/MechWarrior_5_Clans)의 비공식 한글 패치입니다.<br>
20250111추가: 게임패스 버전도 동일하게 적용됩니다.

<!-- #### 모든 수정사항은 [여기](./version_history.md) 에서 확인이 가능합니다. -->


## 이 포크에서 바뀐 것 (번역 검수본)

원본([angel606k/Mechwarrior-5-Clans-Korean-Localization](https://github.com/angel606k/Mechwarrior-5-Clans-Korean-Localization))의 번역표 25,209행을 게임의 영어 원문과 대조해 고친 판입니다.

- 기존 번역 17,939행 중 4,551행의 문장을 고쳤습니다 (오역, 빠진 내용, 오탈자, 용어 표기, 일괄 치환 사고로 깨진 문장).
- 번역이 없어 영어로 나오던 행 중 6,341행을 새로 번역했습니다. 부호·약어·개발용 문자열 등은 영어로 두었습니다.
- 고친 뒤의 표 전체를 한 번 더 읽어(3차 검수) 남은 오역과 표기 불일치를 고쳤습니다.
- 같은 이름이 여러 표기로 적힌 것을 다수 표기로 통일했습니다 (클랜 ○○, 호출 부호 하나/둘/셋, 항성 합중국, 루시엔 장갑 공업 등).
- 앞 작품 MW5: Mercenaries 의 한글 번역([검수본](https://github.com/tlsgo77-guy/Mechwarrior-5-Korean-Localization))과 용어를 맞췄습니다 (2,132행):
  멕워리어, 이너스피어, 성간 연대, 강습상륙함, 도약선, 조종석, 포탑, 클랜의 Trial 은 시련, 스트라바그·잡생, DCMS·ISF 등.
  클랜 계급(스타 커널, 스타 캡틴 …)과 선창자는 이 번역의 표기를 MW5 쪽이 따랐습니다.
- 두 번역에서 표기가 갈리던 말 8개도 같은 말로 맞췄습니다 (124행): 로드아웃, 쿨다운, Salvage 는 회수·회수품, WarShip 은 전함,
  Military District 는 군관구, 랜스메이트·스타메이트, 메크 베이, NARC·비컨.
- 글꼴 pak 과 적용 방법은 원본과 같습니다. 수정본은 [릴리스](https://github.com/tlsgo77-guy/Mechwarrior-5-Clans-Korean-Localization/releases/latest)에서 받을 수 있고, 같은 파일이 [`Build/Mechwarrior_5_Clans_Korean_Localization.zip`](./Build/Mechwarrior_5_Clans_Korean_Localization.zip) 에도 있습니다.

**한계:** 검수와 번역은 모두 AI 가 했고 사람이 한 줄씩 확인하지 않았습니다. 게임을 설치하지 않은 상태에서 한 작업이라 화면에서 확인한 것도 없습니다.
무엇을 어떻게 했고 무엇을 확인하지 못했는지는 [`review/README.md`](./review/README.md) 에 있습니다.

번역표는 `translation/` 의 글자 파일에서 `python tools/build.py` 로 다시 만들 수 있습니다.

## ※멕워리어5 클랜 한글패치 참여방법
### [멕워리어 5 - 클랜 한글 번역 시트](https://docs.google.com/spreadsheets/d/1AoHF1gcY2FjVotVW_V6Uytf4zo-XGO7SFd5NrAFoggg/edit?usp=sharing)
### 디스코드: https://discord.gg/c5MeTpQ8D6 에 접속하셔서 확인 부탁드립니다!

## 1. 테스트 패치 다운로드 및 적용방법
### Microsoft Store (Xbox 게임패스)
- 유정군의게임이야기 유튜브의 [메카닉 액션! [멕워리어 5: 클랜], 한글패치 플레이](https://youtu.be/rPl0k_YDFlU) 영상을 참고하시길 바랍니다.
### 스팀판
1. [「`스팀워크샵`」](https://steamcommunity.com/sharedfiles/filedetails/?id=3844782763)에서 해당 모드를 구독합니다. (※ 워크샵 모드는 원본 번역입니다. 이 포크의 검수본은 아래 에픽스토어 항목의 방법으로 직접 복사해 설치합니다.)
### 에픽스토어
1. [Release](https://github.com/tlsgo77-guy/Mechwarrior-5-Clans-Korean-Localization/releases/latest)에 있는 최신버전의 한글패치(검수본)를 다운로드 합니다.<br>
(※ Mechwarrior_5_Clans_Korean_Localization.zip 파일을 다운로드 합니다.)<br>
(※ Source code 의 다운로드는 불필요 합니다.)
2. 맥워리어5 클랜이 설치된 디렉터리 (스팀, 게임패스버전 경로 상이, 스팀판의경우 일반적으로 `C:\Program files\Steam\steamapps\common\MechWarrior 5 Clans`)로 이동합니다.
3. 다운로드 한 파일 [Mechwarrior_5_Clans_Korean_Localization.zip](https://github.com/tlsgo77-guy/Mechwarrior-5-Clans-Korean-Localization/releases/latest)의 압축을 해제하여 `\MW5Clans\Content` 에 복사합니다.
4. 멕워리어5 클랜를 실행하여 Options -> Language 옵션을 Korea(South Korea)으로 선택하시면 언어 변경이 완료됩니다.
  (※ 한국어(북한) 언어는 번역 디버그용입니다.) 
<!--
## 1. 테스트 패치 다운로드 및 적용방법
### ([「`스팀 창작마당`」](https://steamcommunity.com/sharedfiles/filedetails/?id=2518884137)에서 모드를 구독하였을시 모드파일의 다운로드는 불필요합니다.)
1. [Release](https://github.com/angel606k/Mechwarrior-5-Korean-Localization/releases/latest)에 있는 최신버전의 한글패치를 다운로드 합니다.<br>
(※ Mechwarrior-5-Korean-Language_<버전>.zip 파일을 다운로드 합니다.)<br>
(※ Source code 의 다운로드는 불필요 합니다.)
2. 맥워리어5가 설치된 디렉터리 (일반적으로 `C:\Program files\Steam\steamapps\common\MechWarrior 5 Mercenaries`)로 이동합니다.
3. 다운로드 한 모드파일 [「`Mechwarrior-5-Korean-Mod_<버전>.zip`」](https://github.com/angel606k/Mechwarrior-5-Korean-Localization/tree/master/Build))을 `\MW5Mercs\Mods` 에 압축 해제합니다. (Mods 폴더가 없으시면 새 폴더를 작성 후 압축해제)
  (※ Mods 폴더 이하에 Korean 폴더가 존재하여야 정상입니다.)
4. 다운로드 한 언어파일 [「`Mechwarrior-5-Korean-Language_<버전>.zip`」](https://github.com/angel606k/Mechwarrior-5-Korean-Localization/releases/latest))을 `\MW5Mercs\Content` 에 압축 해제합니다.
  (※ Content 폴더 이하에 Localization 폴더가 존재햐여야 정상입니다.)
5. 멕워리어5 클랜를 실행하여 MODS -> Korean Localization_<버전> 모드를 활성화 후 게임을 재시작합니다.
6. 재시작 후 Options -> Language 옵션을 Korea(South Korea)으로 선택하시면 언어 변경이 완료됩니다.
  (※ 한국어(북한) 언어는 번역 디버그용입니다.) 
-->
## 2. 번역/검수 및 피드백은 어디에서 할 수 있나요?
・[디시인사이드 배틀테크-맥워리어 마이너 갤러리](https://gall.dcinside.com/mgallery/board/lists?id=mwo) 또는 [디스코드](https://discord.gg/c5MeTpQ8D6) 를 참고하셔서 번역/검수에 참여하거나 피드백을 남겨주세요!<br>
・여러분들의 도움이 절실합니다!<br>
<!--
### 「게임이 버전업 됨에 따라 번역문도 추가 예정입니다.」
-->
[![멕워리어 5 - 클랜 한글 번역 시트](./screenshots/dcgall.jpg)](https://docs.google.com/spreadsheets/d/1AoHF1gcY2FjVotVW_V6Uytf4zo-XGO7SFd5NrAFoggg/edit?usp=sharing)

## 스크린샷
![한글패치 적용 스크린샷 1](./screenshots/1.png)
![한글패치 적용 스크린샷 2](./screenshots/2.png)
![한글패치 적용 스크린샷 3](./screenshots/3.png)
![한글패치 적용 스크린샷 4](./screenshots/4.png)
![한글패치 적용 스크린샷 5](./screenshots/5.png)

## License

본 프로젝트는 [MIT License](./LICENSE) 하에 제공됩니다.
