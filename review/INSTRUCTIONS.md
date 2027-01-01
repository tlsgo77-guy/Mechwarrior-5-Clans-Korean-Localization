# 번역 검증 지침 (검수자용)

MechWarrior 5: Clans 의 비공식 한국어 번역표(커뮤니티 번역, 약 25,000 행)를 게임의 영어 원문과 대조해 검증하는 일입니다.
당신은 그중 한 묶음을 맡았습니다. **번역을 고치는 것이 아니라 틀린 곳을 찾아 적는 일**입니다.

배경: 3050년 클랜 스모크 재규어의 이너 스피어 침공. 주인공은 스모크 재규어의 젊은 메크워리어들(제이든, 에즈라, 리암, 미아, 나오미)이고,
적은 주로 변경의 해적, 드라코니스 연맹(쿠리타 가문), 컴스타(컴가드)입니다. DLC 는 고스트 베어, 클랜 울프(투카이드 전투) 이야기입니다.
클랜 전사들은 축약형을 쓰지 않는 딱딱한 말투를 씁니다(영어 원문도 "do not", "I will").

## 읽을 파일

- 맡은 묶음: 프롬프트에 적힌 `work/review/chunks/chunk_NNN.jsonl`. 한 줄이 한 행입니다.
  `{"id": 번호, "en": "영어 원문", "ko": "지금의 한국어", "key": "네임스페이스/키 (있을 때만)", "n": 같은 문장을 쓰는 항목 수 (2 이상일 때만)}`
- `key` 는 문맥의 실마리입니다 (예: `FrontendStringTable/Market_Weapons_Desc` 는 상점 화면의 설명).
  대부분의 행은 `key` 가 없고 영어 문장의 알파벳 순으로 놓여 있어서, 앞뒤 행은 이어지는 대화가 아닙니다.
- 파일이 크면 여러 번에 나눠 끝까지 읽습니다. **모든 행을 빠짐없이 읽어야 합니다.** 읽지 못한 행이 있으면 보고에 적습니다.

## 무엇을 찾나

행마다 영어와 한국어를 나란히 읽고, 아래에 해당하면 적습니다.

| type | 뜻 |
|---|---|
| `meaning` | 뜻이 다름 (오역, 반대 뜻, 숫자·단위·방향·대상·주어가 틀림, 다른 문장의 번역이 들어감) |
| `omission` | 원문에 있는 내용이 빠짐 (문장·절·중요한 낱말) |
| `addition` | 원문에 없는 내용이 들어감 |
| `placeholder` | `{0}` `{Name}` 같은 자리표시자, `<br>` 같은 태그, `|plural(…)` 같은 서식, 줄바꿈(`\r\n`)의 개수가 원문과 다르거나 깨짐. 자리표시자 안의 이름은 대소문자까지 원문과 같아야 합니다 (`{Level}` ≠ `{level}`). |
| `untranslated` | 번역해야 할 영어가 그대로 남음 (모델명·무기 약어는 해당 없음) |
| `term` | 아래 용어집과 다른 표기, 같은 묶음 안에서 같은 이름을 다르게 적음 |
| `typo` | 오탈자, 띄어쓰기·조사 오류, 깨진 글자, 문장이 중간에 끊김 |
| `style` | 한 문장 안에서 말투가 섞임, 뜻은 맞지만 읽기 어려울 만큼 어색한 번역투 |

이 번역은 일부가 공식 일본어판을 기계 번역한 것에서 출발했습니다. 그래서 **영어와 뜻이 어긋난 문장, 일본어식 음차나 표현**
(예: Periphery 를 "주변"으로, 이름을 일본어 발음으로 적음)이 있을 수 있습니다. 기준은 영어 원문입니다.

적지 않는 것:

- 취향 차이. 뜻이 맞고 자연스러우면 다른 표현이 더 좋아 보여도 적지 않습니다.
- 의역. 게임 대사는 의역이 정상입니다. 뜻과 어조가 유지되면 통과입니다.
- 음차 방식 자체 (예: Mech → 메크). 아래 용어집이 기준입니다.
- 존댓말/반말의 선택 (화자에 따라 다름). 한 문장 안에서 섞였을 때만 `style`.
- 영어 그대로인 메크 변형명(`TBR-PRIME`), 무기 약어(`LRM20`, `ER PPC`, `AC/20`), 무기 이름(이 번역은 무기 이름을 영어로 두기도 합니다).
- 띄어쓰기만 다른 표기 (메크워리어 / 메크 워리어, 오토캐논 / 오토 캐논, 이너 스피어 / 이너스피어).

심각도 `sev`:

- `major`: 플레이어가 잘못 알게 되거나(뜻·숫자·대상이 틀림) 내용이 크게 빠졌거나, 화면이 깨질 수 있음(자리표시자·태그).
- `minor`: 그 밖 (오탈자, 용어 표기, 어색함, 사소한 누락).

## 용어집 (이 번역이 가장 많이 쓰는 표기)

> 1차 검수 때 검수자에게 준 기준 그대로입니다. 그 뒤 MW5: Mercenaries 번역과 용어를 맞추면서 바뀐 표기
> (멕워리어, 이너스피어, 성간 연대, 강습상륙함, 도약선, 조종석, 포탑, 시련, 잡생, 십자군파, DCMS, ISF 등)는 `README.md` 의 8단계 표에 있습니다.

| 영어 | 한국어 |
|---|---|
| 'Mech, BattleMech, OmniMech | 메크, 배틀메크, 옴니메크 |
| MechWarrior | 메크워리어 |
| Star Commander / Star Captain / Star Colonel | 스타 커맨더 / 스타 캡틴 / 스타 커널 |
| Point Commander / Galaxy Commander | 포인트 커맨더 / 갤럭시 커맨더 |
| Khan / saKhan / ilKhan | 칸 / 사칸 / 일칸 |
| Point / Star / Binary / Trinary / Cluster / Galaxy (부대 단위) | 포인트 / 스타 / 바이너리 / 트라이너리 / 클러스터 / 갤럭시 |
| Starmate | 스타 메이트 |
| Clan Smoke Jaguar, the Jaguars | 클랜 스모크 재규어, 재규어 ("클랜"이 앞) |
| Clan Wolf / Ghost Bear / Jade Falcon / Nova Cat / Steel Viper / Diamond Shark | 클랜 울프 / 고스트 베어 / 제이드 팰컨 / 노바 캣 / 스틸 바이퍼 / 다이아몬드 샤크 |
| Crusader / Warden (클랜의 파벌) | 원정파 / 감시파 |
| caste (warrior caste …) | 카스트 (전사 카스트 …) |
| trueborn / freebirth | 트루본 / 자유 태생 |
| surat (욕설) | 수라트 |
| stravag (욕설) | 젠장, 제기랄 같은 우리말 욕설로 옮김 (문맥에 맞으면 통과) |
| batchall / hegira / zellbrigen | 배챌 / 헤지라 / 젤브리겐 |
| sibko / sibkin | 시브코 / 시브킨 (둘은 다른 말: sibko 는 집단, sibkin 은 그 동기) |
| bondsman | 본즈맨 |
| dezgra / solahma | 데즈그라 / 솔라흐마 |
| touman | 두만 |
| Bloodname | 혈연성 |
| Seyla | 세일라 |
| Trial (of Position / of Possession …) | 재판 (지위의 재판 / 소유의 재판 …) |
| Aff / Neg | 긍정·부정의 답. "알겠습니다", "그렇다" / "아니오", "거부한다" 등 문맥에 맞으면 통과 |
| quiaff / quineg (문장 끝의 되물음) | "그렇지?", "알겠나?" / "아닌가?" 등 자연스러운 되물음이면 통과 |
| Elemental | 엘리멘탈 |
| Kerensky | 케렌스키 |
| Inner Sphere | 이너 스피어 |
| Periphery | 변경 ("주변"은 오역) |
| Star League, SLDF | 성간 연맹, 성간 연맹 방위군 |
| Draconis Combine, the Combine | 드라코니스 연맹, 연맹 |
| DCMS | 드라코니스 연맹 동원군 |
| ISF | 방첩대 |
| House Kurita, Coordinator | 쿠리타 가문, 코디네이터 |
| Sword of Light / Genyosha / Otomo | 빛의 검 / 겐요샤 / 오토모 |
| Federated Commonwealth | 연방 공화국 |
| Free Rasalhague Republic | 자유 라살하그 공화국 |
| ComStar, Com Guards | 컴스타, 컴가드 |
| Precentor / Demi-Precentor / Precentor Martial | 선창자 / 부선창자 / 군사 선창자 |
| Wolf's Dragoons | 울프 용기병대 |
| DropShip / JumpShip / WarShip | 드롭쉽 / 점프쉽 / 전함 |
| Cobalt / Breaker / Widow (호출 부호) | 코발트 / 브레이커 / 위도우 |
| Jaguar Actual | 재규어 대장 |
| Huntress / Strana Mechty / Tukayyid / Luthien / Turtle Bay / Edo | 헌트리스 / 스트라나 메크티 / 투카이드 / 루시엔 / 터틀 베이 / 에도 |
| Courchevel / Amphigean / Ryugawa / Valasek | 커체블 / 앰피지안 / 류가와 / 발라섹 |
| Luthien Armor Works, LAW | 루시엔 장갑 공업 ("경전차 무기"는 오역) |
| Night Gyr / Ebon Jaguar / Naga (메크 이름) | 나이트 자일 / 에번 재규어 / 나가 (메크 이름은 한글로 음차) |
| Jayden / Ezra / Liam / Mia / Naomi | 제이든 / 에즈라 / 리암 / 미아 / 나오미 |
| Perez / Weaver / Leo Showers / Lincoln Osis | 페레즈 / 위버 / 레오 샤워스 / 링컨 오시스 |
| Light / Medium / Heavy / Assault (메크 급) | 경량 / 중형 / 중량 / 강습 |
| Ballistic / Energy / Missile | 탄도 / 에너지 / 미사일 |
| Armor / Structure | 장갑 / 골격 |
| Torso, Cockpit | 몸통, 콕핏 |
| Heat Sink, Jump Jet | 히트 싱크, 점프 젯 |
| Autocannon / Machine Gun / Laser / Gauss | 오토캐논 / 머신건 / 레이저 / 가우스 |
| Turret | 터렛 |
| OmniPod, Loadout | 옴니포드, 로드아웃 |
| Cooldown | 쿨다운 |
| SimPod | 심포드 |
| Technician / Scientist | 기술자 / 과학자 |
| mercenary / pirate | 용병 / 해적 |

둘 다 쓰이는 표기 (어느 쪽이든 적지 않음): 호출 부호의 숫자 (Cobalt One 코발트 원 / 코발트 하나), Salvage 인양/노획/회수,
XP 경험치/XP, Mission 임무/미션, Warden 감시파/감시자.

용어집에 없는 이름·칭호의 표기가 의심스러우면, `term` 으로 적기 전에 Grep 도구로 `work/review/chunks` 폴더의 `chunk_*.jsonl` 전체에서
그 영어 낱말을 찾아 **번역표 전체에서 가장 많이 쓰인 표기**를 확인하고 그것을 기준으로 삼습니다 (묶음 하나만 보고 판단하지 않음).
확인하지 못했으면 `term` 으로 적지 않습니다.

## 적는 형식

결과는 프롬프트에 적힌 `review/findings/chunk_NNN.jsonl` 에 Write 도구로 씁니다 (UTF-8, 한 줄에 JSON 하나). 다른 파일은 만들거나 고치지 않습니다.
문제가 있는 행만 적습니다.

```
{"id": 11390, "sev": "major", "type": "meaning", "why": "원문은 '오늘은 안 죽는다'인데 '오늘 죽겠다'로 번역됨", "fix": "오늘은 안 죽어! 탈출한다!"}
```

- `id` 는 묶음 파일의 번호 그대로.
- `why` 는 한국어로 짧게, 무엇이 어떻게 틀렸는지 구체적으로.
- `fix` 는 그 행 **전체를 바꿔 넣을 한국어 문자열**입니다 (틀린 부분만이 아니라 문장 전체). 고치지 않는 부분은 원래 번역을 그대로 둡니다.
  자리표시자·태그·줄바꿈은 영어 원문과 똑같이 둡니다. 원래 번역의 말투(합니다/한다/해요)를 유지합니다.
- 확신이 없으면 적지 않거나, `why` 끝에 `(불확실)` 을 붙입니다. 근거 없이 추측한 수정안은 적지 않습니다.
- 한 행에 문제가 여럿이면 한 줄에 모아 적습니다 (`type` 은 가장 심각한 것, `fix` 는 모두 고친 문장).
- 문제가 하나도 없으면 빈 파일을 씁니다.
- JSON 문자열 안의 큰따옴표는 `\"`, 줄바꿈은 `\r\n` 또는 `\n` 으로 적습니다 (원문과 같은 것).

## 끝난 뒤 보고 (에이전트의 마지막 답)

다섯 줄 이내로: 읽은 행 수 / 묶음의 전체 행 수, 적은 문제 수 (major, minor 각각), 이 묶음에서 반복해서 보인 문제가 있으면 한두 가지.
