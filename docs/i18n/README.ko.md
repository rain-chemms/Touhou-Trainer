# Touhou Trainer

13개 동방 프로젝트 본편 게임을 위한 Windows 데스크톱 트레이너입니다. 실행 중인
게임 메모리를 읽고 수정하며, 선택적으로 런타임 데미지·이동 속도·연사 배율을
제공합니다. 게임 파일을 수정하지 않으며 게임 데이터를 포함하지 않습니다.

![Interface screenshot](../images/screenshots/screenshot.ko.png)

## 지원 게임

| ID | 공식 영문 제목 |
|---|---|
| TH20 | Fossilized Wonders |
| TH18 | Unconnected Marketeers |
| TH17 | Wily Beast and Weakest Creature |
| TH16 | Hidden Star in Four Seasons |
| TH15 | Legacy of Lunatic Kingdom |
| TH14 | Double Dealing Character |
| TH13 | Ten Desires |
| TH12 | Undefined Fantastic Object |
| TH11 | Subterranean Animism |
| TH10 | Mountain of Faith |
| TH08 | Imperishable Night |
| TH07 | Perfect Cherry Blossom |
| TH06 | The Embodiment of Scarlet Devil |

## 기능

- 현재 화력, 잔기, 스펠카드(봄)를 읽고, 설정하고, 고정하며, 게임이 제공하는
  경우 점수도 함께 처리합니다.
- 런타임 데미지 배율(0.10~100.00배), 플레이어 이동 속도 배율(0.10~10.00배),
  그리고 주포와 서브기에 모두 적용되는 연사 배율(0.10~10.00배).
- 패치는 실행 중인 프로세스에만 적용되며, 배율을 비활성화하거나 트레이너를
  종료하면 복원됩니다.
- 선택한 게임 실행 파일의 자동 버전 검증.
- 인터페이스 언어 18개와 스크롤 가능한 언어 목록.
- 시스템 DPI 인식과 자동 Tk 글꼴 크기 조정.

## 인터페이스 언어

简体中文, 繁體中文, 日本語, English, 한국어, العربية, Français, Deutsch, Español,
Русский, Italiano, Bahasa Indonesia, Tiếng Việt, Português (Brasil), ไทย, Polski,
Nederlands, Türkçe.

모든 현지화 README로 연결되는 [언어 색인](README.md)을 참고하세요.

## 요구 사항

- Windows 10 또는 11, 64비트.
- Python 3.10 이상(Python 3.12 권장), 표준 라이브러리의 `tkinter` 포함.
- PyInstaller는 포터블 실행 파일을 빌드할 때만 필요합니다. 빌드 스크립트는
  PyInstaller가 없으면 임시 가상 환경에 설치합니다.
- 지원되는 게임 버전에 맞는 실행 파일이 이미 실행 중이어야 합니다.

## 소스에서 실행

프로젝트 루트에서 실행합니다:

```powershell
cd th20_trainer
python th20_trainer.py
python th20_trainer.py --lang en --game th20
```

`--game` 옵션은 위에 나열된 ID를 받습니다. `--lang` 옵션은 로케일 파일에서
사용하는 인터페이스 언어 코드를 받습니다(예: `en`, `de`, `pt-BR`, `zh-Hans`).
트레이너는 `START.bat`으로도 시작할 수 있습니다.

## 포터블 릴리스 빌드

프로젝트 루트에서 실행합니다:

```powershell
python th20_trainer\build_release.py
```

스크립트는 모든 로케일 파일을 검증하고, PyInstaller로 단일 파일 실행 파일을
빌드하며, `release/使用说明.txt`의 SHA-256을 업데이트하고
`release/TouhouTrainer-portable-win64.zip`을 만듭니다. 현지화된 JSON 파일은
실행 파일에 포함됩니다. `release/使用说明.txt`는 반드시 존재해야 하며, 이
소스 트리에 포함되어 있습니다. 생성된 exe와 zip은 의도적으로 커밋하지
않습니다.

## 프로젝트 구조

```text
Touhou Trainer/
├─ th20_trainer/
│  ├─ th20_trainer.py       # GUI, 메모리 백엔드 및 런타임 패치
│  ├─ i18n.py               # 언어 로딩, 별칭 및 폴백
│  ├─ build_release.py      # 릴리스 빌더
│  ├─ README.md             # 전체 기술 매뉴얼(중국어)
│  ├─ START.bat
│  ├─ assets/
│  └─ locales/              # JSON 카탈로그 18개
├─ release/使用说明.txt      # 최종 사용자 매뉴얼 및 해시 자리표시자/업데이트 파일
├─ docs/
│  ├─ AI_HANDOFF.md         # AI 에이전트용 상세 인수인계 메모
│  ├─ images/
│  └─ i18n/                 # 현지화된 README 파일
├─ AGENTS.md                # AI 에이전트용 간단한 진입 규칙
├─ README.md                # 프로젝트 메인 진입점
└─ .gitignore
```

## 문서

- [전체 기술 매뉴얼(중국어)](../../th20_trainer/README.md)
- [AI 인수인계 메모](../AI_HANDOFF.md)
- [언어 색인](README.md)
- [프로젝트 메인 진입점](../../README.md)

## 참고 사항 및 제한

- 합법적으로 소유한 게임에만 트레이너를 사용하세요. 게임 실행 파일, 데이터
  파일, 에셋은 이 저장소에 포함되지 않습니다.
- 트레이너는 프로세스 메모리만 변경합니다. 트레이너를 종료하거나 게임을 다시
  시작하면 원래 값과 코드 바이트로 복원됩니다.
- 일부 항목은 단일 인스턴스 뮤텍스를 공유합니다(TH12, TH13, TH14). 한 번에
  하나만 실행하세요.
- 트레이너가 이미 실행 중인 상태에서 Windows 디스플레이 배율을 변경하면
  트레이너를 다시 시작할 때까지 창이 일시적으로 흐릿해 보일 수 있습니다. 이
  버전의 Per-Monitor V2는 다중 모니터 배율 변경을 처리하지 않습니다.
- 아랍어 텍스트는 완전히 번역되어 렌더링되지만, 전체 인터페이스 레이아웃은
  여전히 왼쪽에서 오른쪽 방향입니다.
