# 06-pjt 어린왕자의 서재 (B612)

읽은 책의 감상을 쓰레드로 남기면, AI가 그 감정을 읽어 어린왕자 동화 같은 표지를 그려주는 독서 커뮤니티입니다. 같은 책을 읽은 사람들의 표지가 작은 행성처럼 모이고, 내 프로필에는 내가 띄운 행성들이 쌓입니다.

## 팀

| 이름 | 담당 |
|---|---|
| 김진영 (팀장) | 프로젝트 공통 세팅, 회원 기능 전체 (F601~F603, F607~F614), README 취합 |
| 장현지 | 도서 CRUD, AI 작가 정보, 카테고리 (F604, F606, F615~F619, F625, F628) |
| 류상준 | 쓰레드 CRUD·좋아요, AI 커버 이미지, 댓글, 디자인 (F605, F606, F620~F624, F626, F627) |

## 실행 방법

Python 3.11 이상, Django 5.2 (명세서 기준)

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # GMS_KEY, SECRET_KEY 입력
python manage.py migrate   # 카테고리 7개도 데이터 마이그레이션으로 같이 들어감
python manage.py runserver
```

## 주요 기능

- 회원: 회원가입(관심 장르 다중 선택), 로그인·로그아웃, 프로필, 팔로우, 회원정보 수정, 비밀번호 변경(로그인 유지), 탈퇴
- 도서: 등록·조회·수정·삭제, 카테고리 필터. 등록할 때 위키피디아와 gpt-5-nano로 작가 소개와 대표작을 만들어 저장
- 쓰레드: 도서별 감상 작성·조회·수정·삭제, 좋아요, 댓글. 작성할 때 gpt-5-nano로 감정 키워드 5개를 뽑고 gemini로 커버 이미지를 그려 저장
- 권한: 수정·삭제는 작성자만, 쓰기 기능은 로그인 필요, view마다 허용 HTTP Method 제한

### 모델 관계

- User ↔ User: 팔로우 (M:N)
- User ↔ Category: 관심 장르 (M:N)
- Book → User, Book → Category (N:1)
- Thread → Book, Thread → User (N:1), Thread ↔ User: 좋아요 (M:N)
- Comment → Thread, Comment → User (N:1)

## 협업 규칙 (NF601)

### 브랜치

- `master`는 항상 실행되는 상태로 유지하고, 작업은 `feature/<요구사항번호>` 브랜치에서 한다 (예: `feature/F601`)
- 머지는 GitLab MR로 하고, 머지 전에 최신 master를 받아 충돌을 먼저 정리한다
- 모델 변경은 담당자만 하고, 바꾸면 바로 공유한다

### 커밋

- 요구사항 번호가 드러나게 쓴다: `[F601] 프로젝트 공통 세팅` 또는 `feat: Book 모델 추가 (F604)`
- view 하나(url, 템플릿 포함) 단위로 커밋한다
- `.env`, `db.sqlite3`, `media/`, `venv/`는 커밋하지 않는다 (`.gitignore`)

### 규칙이 지켜졌는지 점검

- 브랜치: 처음 두 개(`task/initalization`, `task/roles`) 이후로는 모두 `feature/<요구사항번호>` 규칙을 따랐다
- 커밋: 요구사항 번호는 모든 기능 커밋에 들어갔지만, 형식이 `[F번호] 설명`과 `feat: 설명 (F번호)` 두 가지로 섞였다. 처음에 ROLES.md에 `feat:` 형식을 적었는데 실제로는 각자 익숙한 형식을 써서 생긴 일이라, 다음에는 예시 커밋을 하나 정해 두고 시작하는 게 좋겠다

### 브랜치별 용도

| 브랜치 | 용도 |
|---|---|
| `task/initalization` | 앱 초기 세팅 |
| `task/roles` | 역할 분담 문서 (ROLES.md) |
| `feature/F601` | 공통 세팅 (settings, base.html, navbar) |
| `feature/F602` | User 모델, 최초 마이그레이션, 회원 폼 |
| `feature/F607` | 회원 view 전체 (F607~F614) |
| `feature/F601-gms` | OpenAI 키를 GMS_KEY, GMS 주소로 변경 |
| `feature/F604` | Book 모델, 도서 CRUD |
| `feature/F628` | 카테고리 모델, 도서 등록 시 선택, 목록 필터 |
| `feature/F625` | AI 작가 정보 |
| `feature/F605` | Thread·Comment 모델, 쓰레드 CRUD, 좋아요, 댓글, AI 커버 |
| `feature/F627` | 댓글 전송 버튼 수정 |
| `feature/F626` | 커버 이미지 모델 변경 (gpt-image-2), README 기록 |
| `feature/design-concept` | 첫 디자인 컨셉, 쓰레드 감정 키워드 저장 |
| `feature/F628-data` | 카테고리 기본 데이터를 데이터 마이그레이션으로 변경 |
| `feature/theme-starlight` | 어린왕자 테마, 커버 모델 gemini로 변경, 글씨체 |
| `feature/F628-user` | 회원 관심 장르, 회원정보·비밀번호 수정 후 메인 이동 |
| `feature/NF601-readme` | README 정리, 실행 결과 캡처 |

### 커밋 그래프

<!-- GitLab Repository > Graph 화면을 캡처해서 docs/screenshots/commit_graph.png 로 저장 -->
![커밋 그래프](docs/screenshots/commit_graph.png)

## 충돌 기록

### 1. books 임시 view와 실제 구현 충돌
- **상황**: 현지가 `feature/F604`에서 books CRUD를 구현하는 동안, 진영이 navbar 링크가 동작하도록 `books/urls.py`, `books/views.py`에 임시 `index`, `create` view를 만들어 master에 머지함
- **충돌**: 같은 파일을 양쪽에서 새로 만들어서 `books/urls.py`(add/add), `books/views.py` 충돌
- **해결**: push 전이라 현지 브랜치를 최신 master 위로 rebase. 임시 view 주석에 "현지가 실제 구현으로 교체"라고 적혀 있어서 현지 구현을 채택. index 커밋 시점에는 create 임시 view를 남겨 두고, create 커밋에서 교체
- **배운 점**: 다른 사람 담당 파일에 임시 코드를 넣을 때 주석으로 담당자와 교체 시점을 남기니 충돌 해결이 쉬웠다

### 2. requirements.txt 패키지 중복
- **상황**: 현지가 AI 기능(F625)용으로 `openai`, `python-dotenv`를 추가했는데, 진영도 공통 세팅에서 같은 패키지를 다른 버전으로 추가함
- **충돌**: git 자동 병합은 성공했지만 같은 패키지가 버전만 다르게 두 줄씩 들어가 `pip install` 시 오류가 날 상태
- **해결**: 진영 버전만 남기고 현지가 추가한 줄 삭제
- **배운 점**: 자동 병합이 성공해도 공용 설정 파일은 결과를 직접 확인해야 한다

### 3. squash 머지 후 이어진 브랜치 충돌 (MR !10 F628, MR !11 F625)
- **상황**: 현지 브랜치는 `feature/F604` → `feature/F628` → `feature/F625` 순서로 이어서 작업함. F604 MR이 **squash**(커밋 8개 → 1개)로 머지됨
- **충돌**: 내용은 같아도 squash 커밋은 해시가 달라서 git이 다른 변경으로 인식. 옛 F604 커밋을 가진 F628 MR(!10)에서 `books/` 파일 6개 충돌. 이후 F628도 squash로 머지되면서 F625 MR(!11)에서 `books/views.py`가 같은 이유로 다시 충돌
- **해결**
  1. 머지된 master와 원래 브랜치를 `git diff`로 비교해 books 내용이 완전히 같은지 먼저 확인
  2. 최신 master를 각 브랜치에 merge하고, 충돌 파일은 기능이 더 추가된 브랜치 쪽(`--ours`)을 채택
  3. 이미 push된 브랜치라 rebase + 강제 push 대신 merge 커밋으로 해결해 이력을 덮어쓰지 않음
- **배운 점**: 브랜치를 이어서 만들면 앞 MR을 squash로 머지할 때마다 뒤 MR에 충돌이 생긴다. 이어진 브랜치는 squash 없이 머지하거나, 앞 MR 머지 후 최신 master에서 다음 브랜치를 시작하는 것이 좋다

### 4. GMS 설정 변경으로 인한 AI 호출 오류 위험
- **상황**: 진영이 `feature/F601-gms`에서 settings의 `OPENAI_API_KEY`를 없애고 `GMS_KEY`, `GMS_BASE_URL`로 변경
- **문제**: git 충돌은 없었지만, 현지의 `books/utils.py`가 `settings.OPENAI_API_KEY`를 참조하고 있어 그대로 머지하면 AI 호출 시 `AttributeError` 발생
- **해결**: `books/utils.py`가 `settings.GMS_KEY`, `settings.GMS_BASE_URL`을 사용하도록 수정하고 `.env.example`도 `GMS_KEY=`로 맞춤
- **배운 점**: 공용 설정 이름을 바꿀 때는 팀에 공유하고, 머지 전에 그 설정을 쓰는 코드를 검색해 봐야 한다

## AI 모델 변경 기록

### 1. 쓰레드 커버 이미지 모델 dall-e-3 → gpt-image-2 (F626, MR !13)
- **상황**: 명세서는 제공된 키를 쓸 경우 커버 이미지에 dall-e-3을 쓰도록 되어 있어서, 상준이 F626을 dall-e-3으로 구현함
- **문제**: 서버를 띄워 쓰레드를 작성해 보니 GMS가 `[GMS 에러] Model dall-e-3 is not available`로 응답해 커버가 생성되지 않음. 커버 생성 실패 시에도 쓰레드는 저장되게 해 두어서 테스트에서는 드러나지 않았음
- **해결**
  1. GMS에서 쓸 수 있는 이미지 모델 중 OpenAI 이미지 API(`images.generate`)를 그대로 쓸 수 있는 `gpt-image-2`로 변경. `gpt-image-2.5-sunburst`, `-flare`는 실험판 이름이라 제외, gemini 계열은 호출 방식이 달라 제외
  2. gpt-image 계열은 결과를 base64로만 돌려줘서 `response_format` 옵션 삭제
  3. 나머지 흐름(gpt-5-nano로 감정 키워드 5개 추출 → 프롬프트 작성 → 이미지 생성 → `cover_image` 저장)은 명세 그대로 유지. 실제 GMS 호출로 생성 확인(쓰레드 하나에 약 40초)
- **배운 점**: 외부 API를 mock으로만 테스트하면 모델 지원 여부 같은 문제는 못 잡는다. AI 기능은 실제 키로 한 번은 끝까지 호출해 봐야 한다

### 2. 쓰레드 커버 이미지 모델 gpt-image-2 → gemini-3.1-flash-lite-image (F626)
- **상황**: GMS 공지로 이미지 생성 크레딧이 빠르게 소진된다는 안내가 나옴. gemini-3.1-flash-lite-image가 GMS 이미지 모델 중 가장 저렴함
- **문제**: gemini 모델은 지금 쓰는 OpenAI 주소(`/gmsapi/api.openai.com/v1`)로 부르면 요청이 OpenAI로 넘어가서 쓸 수 없음
- **해결**
  1. 이미지 생성만 GMS의 Gemini 주소(`settings.GMS_GEMINI_URL`, `models/<모델>:generateContent`)로 호출하도록 `generate_image()` 추가. 새 패키지 없이 위키피디아 호출과 같은 `urllib` 사용
  2. 키는 URL이 아니라 `x-goog-api-key` 헤더로 보내서 로그에 키가 남지 않게 함
  3. 응답의 `inlineData`(base64)를 꺼내 `cover_image`에 저장. Gemini는 jpeg로 돌려줄 수 있어서 확장자를 응답 mimeType에서 가져옴
  4. 실제 GMS 호출 1회로 생성 확인. 쓰레드 하나에 약 15초(gpt-image-2는 약 40초)
- **배운 점**: 같은 GMS 키라도 모델 회사마다 호출 주소와 형식이 다르다. 비용이 드는 API는 잘못된 요청(빈 contents)을 먼저 보내서 경로만 확인하면 크레딧 없이 점검할 수 있다

텍스트 생성(F625 작가 정보, F626 키워드 추출)은 명세대로 gpt-5-nano를 사용한다.

## 실행 결과

### F607 로그인 전 네비게이션
![F607 로그인 전 네비게이션](docs/screenshots/F607_nav_logged_out.png)

### F607 로그인
![F607 로그인](docs/screenshots/F607_login.png)

### F609 회원가입 (F628 관심 장르 선택)
![F609 회원가입 (F628 관심 장르 선택)](docs/screenshots/F609_signup_F628_genres.png)

### F615 도서 목록, F607 로그인 후 네비게이션
![F615 도서 목록, F607 로그인 후 네비게이션](docs/screenshots/F615_index_F607_nav_logged_in.png)

### F628 카테고리 필터
![F628 카테고리 필터](docs/screenshots/F628_filter_category.png)

### F628 필터 결과 없음
![F628 필터 결과 없음](docs/screenshots/F628_filter_empty.png)

### F616 도서 등록
![F616 도서 등록](docs/screenshots/F616_book_create.png)

### F617 도서 상세, F625 AI 작가 정보
![F617 도서 상세, F625 AI 작가 정보](docs/screenshots/F617_book_detail_F625_author.png)

### F618 도서 수정
![F618 도서 수정](docs/screenshots/F618_book_update.png)

### F620 쓰레드 작성
![F620 쓰레드 작성](docs/screenshots/F620_thread_create.png)

### F621 쓰레드 상세, F626 AI 커버
![F621 쓰레드 상세, F626 AI 커버](docs/screenshots/F621_thread_detail_F626_cover.png)

### F622 쓰레드 수정
![F622 쓰레드 수정](docs/screenshots/F622_thread_update.png)

### F624 좋아요, F627 댓글
![F624 좋아요, F627 댓글](docs/screenshots/F624_like_F627_comment.png)

### F610 내 프로필 (F628 관심 장르)
![F610 내 프로필 (F628 관심 장르)](docs/screenshots/F610_profile_own_F628_genres.png)

### F610·F611 다른 사람 프로필, 팔로우
![F610·F611 다른 사람 프로필, 팔로우](docs/screenshots/F610_F611_profile_other_follow.png)

### F612 회원정보 수정
![F612 회원정보 수정](docs/screenshots/F612_user_update.png)

### F614 비밀번호 변경
![F614 비밀번호 변경](docs/screenshots/F614_change_password.png)

## 학습 내용

- Model과 ORM: AbstractUser를 상속한 커스텀 User, `ForeignKey`로 N:1, `ManyToManyField`로 M:N(팔로우는 `symmetrical=False`인 자기 참조), `related_name`으로 역참조 이름 정리
- Form: ModelForm으로 검증과 저장을 한 번에 처리하고, `UserCreationForm`·`UserChangeForm`·`PasswordChangeForm`을 상속해 필요한 필드만 노출
- Authentication: `login`, `logout`, `update_session_auth_hash`로 비밀번호 변경 후에도 세션 유지, `login_required`
- view 설계: 한 view에서 GET은 화면, POST는 처리. `require_http_methods`, `require_POST`로 허용 메서드 제한, URL은 `app_name`과 `name`으로만 참조
- 데이터 마이그레이션: 카테고리처럼 꼭 있어야 하는 기본 데이터는 fixture 대신 마이그레이션으로 넣으면 `migrate`만으로 준비된다
- 외부 API: 실패해도 핵심 기능(도서·쓰레드 저장)은 막지 않도록 감싸고, 키는 `.env`로 분리

## 느낀 점

### 김진영


팀장을 맡아 프로젝트 뼈대와 회원 기능을 먼저 만들었다. 다른 사람이 바로 작업을 시작할 수 있게 User 모델과 최초 마이그레이션을 가장 먼저 올렸는데, 처음에 모델을 같이 정해 두니 이후 accounts 쪽 충돌이 거의 없었다. 반대로 navbar 링크가 깨지지 않게 books에 임시 view를 넣었을 때는 현지 작업과 충돌이 났고, 공용 설정 이름(OPENAI_API_KEY → GMS_KEY)을 바꿨을 때도 다른 사람 코드가 그 이름을 쓰고 있었다. 내 파일만 보는 게 아니라 내가 바꾼 것이 누구에게 닿는지 먼저 확인해야 한다는 걸 배웠다. Django 인증 시스템은 직접 만들기보다 기본 폼과 함수(`AuthenticationForm`, `update_session_auth_hash`)를 잘 고르는 게 훨씬 안전하다는 것도 느꼈다.

### 장현지


도서 CRUD와 카테고리, AI 작가 정보를 맡았다. 위키피디아 API의 일반 텍스트에는 작품 목록이 빠져 있어서 원문(wikitext)에서 작품명을 직접 뽑고, 최종 선택은 GPT에게 맡기는 식으로 나눴더니 없는 작품을 지어내는 일이 줄었다. 가장 기억에 남는 건 브랜치를 F604 → F628 → F625로 이어서 만들었다가 앞 MR이 squash로 머지되면서 뒤 MR마다 충돌이 난 일이다. 원인을 찾아 README에 정리하면서, 앞 MR이 머지되면 최신 master에서 다음 브랜치를 새로 따야 한다는 걸 확실히 알게 됐다. 카테고리 기본 데이터를 fixture에서 데이터 마이그레이션으로 바꾼 것도 팀원들이 `migrate`만 하면 바로 쓸 수 있게 하려던 거였는데, 작은 차이가 함께 쓰는 사람에게는 크게 느껴진다는 걸 알았다.

### 류상준


쓰레드, 좋아요, 댓글, AI 커버 이미지와 전체 디자인을 맡았다. Thread는 현지의 Book 모델에 기대야 해서, Book이 없는 동안 임시 모델을 넣은 복사본으로 테스트를 먼저 돌려 두었다. 덕분에 Book이 머지된 뒤 충돌만 정리하면 바로 동작했다. 반대로 커버 이미지는 테스트를 mock으로만 해서, 실제로 서버를 띄워 보고 나서야 GMS가 dall-e-3을 지원하지 않는다는 걸 알았다. 외부 API는 한 번은 진짜로 끝까지 호출해 봐야 한다는 걸 배웠고, 크레딧 공지에 맞춰 gemini로 바꾸면서 같은 키라도 모델마다 호출 방식이 다르다는 것도 알게 됐다. 디자인은 무드서재에서 어린왕자 컨셉으로 몇 번을 갈아엎었는데, 글씨체 하나, 대기 화면 하나가 서비스 인상을 크게 바꾼다는 게 재밌었다. AI 응답을 기다리는 동안 버튼을 여러 번 눌러 도서가 일곱 권 생긴 일도, 기능보다 사용자가 기다리는 시간을 먼저 생각해야 한다는 걸 알려 줬다.
