# 전역 Python 스크립트

공용 명령의 원본은 이 저장소의 `scripts/`에서 관리한다. 각 실행 파일은 `~/.local/bin`에서 원본으로 연결된다. 원본을 고치면 다음 실행부터 반영된다.

## 설치와 확인

`uv`와 Python 3.10 이상이 설치되어 있고 `~/.local/bin`이 PATH에 있어야 한다. 저장소 루트에서 실행한다.

```sh
uv run --offline --no-config --script install.py
uv run --offline --no-config --script install.py --check
python3 -m unittest discover -s tests -v
command -v decision
```

설치는 없는 링크만 만든다. 다른 파일이나 끊어진 링크가 있으면 중단한다. 확인 모드는 링크를 변경하지 않는다. 명령을 삭제하거나 이름을 바꾸기 전에는 `ls -l`로 이전 링크의 대상을 확인하고 해당 링크만 제거한다.

## 의사결정 기록

```sh
decision '결정한 내용' --reason '결정의 이유와 근거'
```

Git 저장소 안에서는 어느 하위 디렉터리에서 호출해도 저장소 루트의 `.decisions/YYYY-MM-DD.jsonl`에 기록한다. Git 루트를 확인할 수 없으면 호출한 디렉터리의 `.decisions/`를 사용한다. 실행할 때마다 해당 파일에 한 줄을 추가하고 경로를 출력한다. 날짜는 로컬 시간 기준이다. 실행 디렉터리와 시각을 자동으로 기록한다. 세션 ID는 CODEX_SESSION_ID 또는 CODEX_THREAD_ID를 사용한다. CODEX_TURN_ID가 없으면 turn_id는 null이다. 빈 값은 거부한다.

## 명령 추가

1. `scripts/my_command.py`처럼 영문 소문자로 시작하고 소문자, 숫자, 밑줄로 구성한 파일을 만든다. 설치 시 밑줄은 하이픈으로 바뀐다. 공개할 명령만 이 디렉터리 바로 아래에 둔다.
2. `decision.py`의 실행 첫 줄과 인라인 메타데이터를 참고한다. 외부 패키지가 필요하면 dependencies에 선언하고 원본 경로에서 `uv run --script scripts/my_command.py --help`로 먼저 준비한다. 오프라인 실행은 필요한 Python과 패키지가 로컬에 있어야 한다.
3. `chmod +x scripts/my_command.py`를 실행하고 테스트를 추가한다. 설치와 확인을 다시 실행한 뒤 저장소 밖에서 `my-command --help`를 검증한다.
