# 06-pjt 역할 분담

> 컨셉: **어린왕자의 서재(B612)** — 읽은 감정이 작은 별이 되는 독서 커뮤니티
> 원칙: 각자 맡은 모델/앱만 수정한다. 모델 변경은 미리 공유하고 바로 push한다.

## 공통 일정
- [ ] 킥오프 (3명): 컨셉 확정, 브랜치/커밋 규칙 합의 → README에 기록
- [ ] 모델 확정 (3명): User / Category / Book / Thread / Comment 필드 한 번에 결정
- [x] 진영이 최초 마이그레이션까지 master에 push → 현지, 상준은 pull 후 feature 브랜치에서 시작
- [ ] 필수 기능 개발 → 서로 교차 테스트 → 심화 기능
- [ ] 마감 1시간 전 코드 프리즈, 캡처 + README 마무리

---

## 진영 (팀장) — 공통 세팅 + accounts
### 공통 세팅 (가장 먼저)
- [ ] GitLab `06-pjt` 생성, 강사님 Maintainer 등록, 팀원 초대  ← 생성 완료, Maintainer 등록은 GitLab Members에서 직접 확인
- [x] `mypjt` 프로젝트, `accounts`·`books` 앱 생성 (F601)
- [x] settings: `AUTH_USER_MODEL`, MEDIA 설정, `.env`(OpenAI 키), `.gitignore`
- [x] `base.html`: Bootstrap 5.3, navbar(로그인 전/후 링크 변경), 공통 색/폰트

### 필수
- [x] User 모델: AbstractUser 상속 + 이메일·성·이름·성별·나이·주간 독서시간·연간 독서량·프로필 사진, `followings` M:N(self) (F602)
- [x] `CustomUserCreationForm`, `CustomUserChangeForm` (F603)
- [x] login (F607) / logout (F608, POST만)
- [x] signup — 가입 후 자동 로그인 (F609)
- [x] profile — 회원정보, 작성 쓰레드, 팔로워/팔로잉 수, 본인이면 수정/탈퇴 링크, 타인이면 팔로우 버튼 (F610)
- [x] follow — 토글, POST만 (F611)
- [x] update (F612) / delete (F613, POST만)
- [x] change_password — `update_session_auth_hash`로 로그아웃 방지 (F614)

### 심화
- [x] 회원가입·수정 시 선호 장르 다중 선택, 프로필에 출력 (F628 회원 쪽)
- [x] 프로필 "나의 별" UI: 내 쓰레드 커버를 작은 행성처럼 표시

### 마감
- [ ] README: 브랜치 규칙, 브랜치 용도, 커밋 그래프 캡처, 기능 설명, 각자 느낀 점 취합  ← 커밋 그래프 캡처, 느낀 점만 남음

---

## 현지 — books (Book) + 작가 AI
### 필수
- [x] Book 모델: 제목·설명·회원 리뷰 평점·저자 + 작성자 FK(User) (F604)
- [x] `BookForm` (ModelForm) (F606)
- [x] index — 전체 도서 카드 + detail 링크 (F615)
- [x] create — 로그인 필수, 저장 후 detail로 이동 (F616)
- [x] detail — 도서 정보, 작성자만 수정/삭제 노출, 쓰레드 목록 + 쓰레드 작성 링크, 뒤로가기 (F617)
  - 쓰레드 목록 들어갈 자리는 상준과 먼저 맞추기
- [x] update — 작성자만, 기존 값 채워짐 (F618)
- [x] delete — 작성자만, POST만, 메인으로 이동 (F619)

### 심화
- [x] 작가 정보 AI: 저자명으로 위키피디아 검색 → gpt-5-nano로 JSON 응답 → `author_info`, `author_works` 저장, detail에 출력 + "AI가 생성한 정보로, 정확하지 않을 수 있습니다." 안내 문구 (F625)
- [x] Category 모델 (소설/시/희곡, 경제/경영, 자기계발, 인문/교양, 취미/실용, 어린이/청소년, 과학), Book과 N:1, 등록 시 선택, 메인 필터 (F628 도서 쪽)
- [x] OpenAI 호출 함수를 `books/utils.py`에 정리 (상준과 같이 사용)

---

## 상준 — books (Thread) + 커버/댓글
### 필수
- [x] Thread 모델: 제목·본문·독서일·생성 시각·수정 시각 + Book FK + 작성자 FK + `like_users` M:N (F605)
- [x] `ThreadForm` (ModelForm, 독서일은 date 위젯) (F606)
- [x] thread_create — 로그인 필수, 저장 후 thread_detail로 이동 (F620)
- [x] thread_detail — 제목·본문·독서일, 작성자만 수정/삭제, 좋아요 버튼, 뒤로가기 (F621)
- [x] thread_update — 작성자만 (F622)
- [x] thread_delete — 작성자만, POST만, 도서 detail로 이동 (F623)
- [x] like — 토글, POST만 (F624)

### 심화
- [x] AI 커버: 도서 제목·저자·본문 감정으로 키워드 5개 추출(gpt-5-nano) → 프롬프트 작성 → 이미지 생성(GMS가 dall-e-3을 지원하지 않아 gemini-3.1-flash-lite-image 사용) → `cover_image` 저장 (F626)
- [x] Comment 모델 + 댓글 작성/삭제, 작성자 프로필 링크, 본인만 삭제 버튼 (F627)

---

## 모두 지킬 것
- 브랜치: `master` ← `feature/<요구사항번호>` (예: `feature/F601`), MR은 다른 1명이 확인 후 머지
- 커밋: `feat:` `fix:` `style:` `refactor:` `docs:` + 한글 설명, view 1개 단위로 커밋
- URL은 `{% url 'app:name' %}`로만 참조 (NF602)
- view마다 `@require_http_methods` / `@require_POST`, 쓰기 기능엔 `@login_required` (NF603)
- `.env`, `db.sqlite3`, `media/`, `venv/`는 커밋 금지
- 충돌이 나면 원인과 해결 과정을 README에 기록
