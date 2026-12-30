# 전역 Python 스크립트

공용 명령의 원본은 이 저장소의 `scripts/`에서 관리한다. 각 실행 파일은 `~/.local/bin`에서 원본으로 연결된다. 원본을 고치면 다음 실행부터 반영된다.

## 설치와 확인

`uv`와 Python 3.10 이상이 설치되어 있고 `~/.local/bin`이 PATH에 있어야 한다. 저장소 루트에서 실행한다.

```sh
uv run --offline --no-config --script install.py
uv run --offline --no-config --script install.py --check
python3 -m unittest discover -s tests -v
command -v decision finding lesson failure proposal
```

설치는 없는 링크만 만든다. 다른 파일이나 끊어진 링크가 있으면 중단한다. 확인 모드는 링크를 변경하지 않는다. 명령을 삭제하거나 이름을 바꾸기 전에는 `ls -l`로 이전 링크의 대상을 확인하고 해당 링크만 제거한다.

## 작업 기록

| 명령 | 기록 기준 | 저장 디렉터리 |
| --- | --- | --- |
| `decision` | 기술적 선택과 그 근거 | `.decisions/` |
| `finding` | 직접 확인한 사실과 다시 확인할 수 있는 증거 | `.findings/` |
| `lesson` | 실제로 겪은 문제와 확인된 원인, 효과를 검증한 해결 방법 | `.lessons/` |
| `failure` | 원인이나 해결 여부와 관계없이 관찰한 실패와 발생 조건 | `.failures/` |
| `proposal` | 아직 채택하지 않은 구체적인 개선안과 기대 효과 | `.proposals/` |

```sh
decision '결정한 내용' --reason '결정의 이유와 근거'
finding '확인한 사실' --evidence '확인한 경로나 명령과 관찰 결과'
lesson '겪은 문제' --cause '확인한 원인' --solution '검증한 해결 방법'
failure '발생한 실패' --context '시도한 작업과 발생 조건' --evidence '실제 오류나 관찰 결과'
proposal '제안하는 개선 방법' --context '현재 상황과 문제점' --reason '제안의 근거와 기대 효과'
```

Git 저장소에서는 루트에, Git 루트를 확인할 수 없으면 호출한 디렉터리에 위 저장 디렉터리를 만든다. 파일명은 `YYYY-MM-DD.jsonl`이다. 실행할 때마다 해당 파일에 한 줄을 추가하고 경로를 출력한다. 날짜는 로컬 시간 기준이다. 공통 필드는 실행 시각(`timestamp`)과 실행 디렉터리(`cwd`)다. 빈 값은 거부한다.

## 명령 추가

1. `scripts/my_command.py`처럼 영문 소문자로 시작하고 소문자, 숫자, 밑줄로 구성한 파일을 만든다. 설치 시 밑줄은 하이픈으로 바뀐다. 공개할 명령만 이 디렉터리 바로 아래에 둔다.
2. `decision.py`의 실행 첫 줄과 인라인 메타데이터를 참고한다. 외부 패키지가 필요하면 dependencies에 선언하고 원본 경로에서 `uv run --script scripts/my_command.py --help`로 먼저 준비한다. 오프라인 실행은 필요한 Python과 패키지가 로컬에 있어야 한다.
3. `chmod +x scripts/my_command.py`를 실행하고 테스트를 추가한다. 설치와 확인을 다시 실행한 뒤 저장소 밖에서 `my-command --help`를 검증한다.
