# CK 사이즈표 API 배포 가이드

이 가이드는 GitHub Actions를 사용한 자동화된 CI/CD 파이프라인과 Docker를 통한 서버 배포 프로세스를 설명합니다.

## 📋 목차

1. [전체 아키텍처](#전체-아키텍처)
2. [필수 구성 요소](#필수-구성-요소)
3. [단계별 설정 가이드](#단계별-설정-가이드)
4. [파일 구조](#파일-구조)

---

## 🏗️ 전체 아키텍처

```
┌─────────────────┐
│  GitHub Push    │
│  (main/staging) │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  GitHub Actions │
│  1. Test        │
│  2. Build       │
│  3. Push Image  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Docker Hub     │
│  (Registry)     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Server (SSH)   │
│  - Pull Image   │
│  - Deploy       │
└─────────────────┘
```

### 파이프라인 흐름

1. **코드 푸시** → `main` 또는 `staging` 브랜치에 푸시
2. **자동 트리거** → GitHub Actions 워크플로우 실행
3. **테스트** → 코드 검증 및 테스트 실행
4. **Docker 빌드** → Docker 이미지 빌드 및 Docker Hub에 푸시
5. **서버 배포** → SSH를 통해 서버에 접속하여 최신 이미지로 배포

---

## 🔧 필수 구성 요소

### 1. GitHub Secrets 설정

GitHub 저장소의 **Settings > Secrets and variables > Actions**에서 다음 Secrets를 설정해야 합니다:

#### Repository Secrets (모든 환경 공통)
- `DOCKERHUB_USERNAME`: Docker Hub 사용자명
- `DOCKER_PASSWORD`: Docker Hub 액세스 토큰 또는 비밀번호
- `SERVER_HOST`: 서버 IP 주소 또는 도메인
- `SERVER_USER`: 서버 SSH 사용자명
- `SERVER_SSH_KEY`: 서버 SSH 개인 키 (전체 내용)
- `MONGODB_URI`: MongoDB 연결 URI

#### Environment Secrets (환경별 분리)
각 환경(`staging`, `production`)에 대해 별도로 설정:

**Staging Environment:**
- `MONGODB_URI`: Staging MongoDB URI (선택사항, Repository Secret과 동일하면 생략 가능)

**Production Environment:**
- `MONGODB_URI`: Production MongoDB URI (선택사항, Repository Secret과 동일하면 생략 가능)

### 2. 서버 준비사항

- Docker 및 Docker Compose 설치
- SSH 접근 가능
- 서버에 배포 디렉토리 생성 (예: `/var/www/ck-size-chart-api`)

---

## 📝 단계별 설정 가이드

### Step 1: GitHub Secrets 설정

1. GitHub 저장소 → **Settings** → **Secrets and variables** → **Actions**
2. **New repository secret** 클릭하여 다음 Secrets 추가:

```
DOCKERHUB_USERNAME: your-dockerhub-username
DOCKER_PASSWORD: your-dockerhub-token
SERVER_HOST: your-server-ip-or-domain
SERVER_USER: your-ssh-username
SERVER_SSH_KEY: -----BEGIN OPENSSH PRIVATE KEY-----... (전체 내용)
MONGODB_URI: mongodb://admin:password@host:27017/admin
```

3. **Environments** 섹션에서 `staging`과 `production` 환경 생성
4. 각 환경에 필요한 Secrets 추가 (필요시)

### Step 2: 워크플로우 파일 수정

`.github/workflows/ci-cd.yml` 파일에서 다음 항목을 수정:

```yaml
env:
  IMAGE_NAME: your-org/ck-size-chart-api  # Docker Hub 이미지 이름으로 변경
```

서버 배포 경로도 수정:

```yaml
cd /var/www/ck-size-chart-api  # 실제 서버 경로로 변경
```

### Step 3: Docker Compose 파일 작성

서버에 배포할 `docker-compose.yml` 파일 생성:

```yaml
version: '3.8'

services:
  ck-size-chart-api-stg:
    image: docker.io/your-org/ck-size-chart-api:staging
    container_name: ck-size-chart-api-stg
    restart: unless-stopped
    pull_policy: always
    ports:
      - "4010:4010"
    environment:
      - FLASK_ENV=staging
      - PORT=4010
      - MONGODB_URI=${MONGODB_URI}
    volumes:
      - ./xlsx:/app/xlsx
      - ./log:/app/log

  ck-size-chart-api-prd:
    image: docker.io/your-org/ck-size-chart-api:prod
    container_name: ck-size-chart-api-prd
    restart: unless-stopped
    pull_policy: always
    ports:
      - "4011:4011"
    environment:
      - FLASK_ENV=production
      - PORT=4011
      - MONGODB_URI=${MONGODB_URI}
    volumes:
      - ./xlsx:/app/xlsx
      - ./log:/app/log
```

**서버에 배포:**
```bash
# 서버에 SSH 접속 후
cd /var/www/ck-size-chart-api
# docker-compose.yml 파일 업로드 또는 생성
```

### Step 4: 서버 초기 설정

서버에서 다음 명령어 실행:

```bash
# 1. 배포 디렉토리 생성
sudo mkdir -p /var/www/ck-size-chart-api
cd /var/www/ck-size-chart-api

# 2. Docker Compose 파일 배치
# (GitHub에서 직접 가져오거나 수동으로 생성)

# 3. .env 파일 생성 (MongoDB URI 설정)
echo "MONGODB_URI=mongodb://admin:password@host:27017/admin" > .env

# 4. 권한 설정
sudo chown -R $USER:$USER /var/www/ck-size-chart-api

# 5. Docker 및 Docker Compose 확인
docker --version
docker compose version
```

---

## 📁 파일 구조

```
ck-size-chart-api/
├── .github/
│   └── workflows/
│       └── ci-cd.yml              # GitHub Actions 워크플로우
├── code/
│   ├── app.py                     # Flask 애플리케이션
│   ├── requirements.txt
│   └── ...
├── Dockerfile                     # Docker 이미지 빌드 파일
├── docker-compose.yml             # 서버 배포용
├── .dockerignore                  # Docker 빌드 제외 파일
└── DEPLOYMENT.md                   # 이 문서
```

---

## 🔄 브랜치 전략

- **staging 브랜치**: 개발/테스트 환경 (포트 4010)
- **main 브랜치**: 프로덕션 환경 (포트 4011)

각 브랜치에 푸시하면 자동으로 해당 환경에 배포됩니다.

---

## 🐛 문제 해결

### Docker 빌드 실패
- Dockerfile의 `ARG`와 워크플로우의 `build-args`가 일치하는지 확인
- Secrets가 올바르게 설정되었는지 확인

### 배포 실패
- SSH 키가 올바른지 확인
- 서버 경로가 존재하는지 확인
- Docker Compose 파일이 서버에 있는지 확인
- 서버에서 Docker Hub 로그인이 가능한지 확인

### 환경 변수 누락
- GitHub Secrets에 `MONGODB_URI`가 설정되었는지 확인
- 서버의 `.env` 파일에 `MONGODB_URI`가 설정되었는지 확인

### MongoDB 연결 실패
- MongoDB URI 형식이 올바른지 확인
- 서버에서 MongoDB에 접근 가능한지 확인
- 방화벽 설정 확인

---

## ✅ 체크리스트

새 프로젝트에 적용할 때 확인할 사항:

1. [ ] GitHub Secrets 설정 완료
2. [ ] Dockerfile 작성 및 테스트
3. [ ] GitHub Actions 워크플로우 파일 생성 및 수정
4. [ ] Docker Compose 파일 작성
5. [ ] 서버 초기 설정 완료
6. [ ] staging 브랜치 푸시 테스트
7. [ ] main 브랜치 푸시 테스트
8. [ ] 배포 후 헬스 체크 확인 (`http://서버IP:4010/health`)

---

**작성일**: 2026년 1월
**버전**: 1.0.0
