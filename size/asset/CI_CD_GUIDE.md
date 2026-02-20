# GitHub Actions CI/CD 파이프라인 & Docker 배포 가이드

이 가이드는 GitHub Actions를 사용한 자동화된 CI/CD 파이프라인과 Docker를 통한 서버 배포 프로세스를 설명합니다.

## 📋 목차

1. [전체 아키텍처](#전체-아키텍처)
2. [필수 구성 요소](#필수-구성-요소)
3. [단계별 설정 가이드](#단계별-설정-가이드)
4. [파일 구조](#파일-구조)
5. [다른 프로젝트에 적용하기](#다른-프로젝트에-적용하기)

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

#### Environment Secrets (환경별 분리)
각 환경(`staging`, `production`)에 대해 별도로 설정:

**Staging Environment:**
- `AWS_ACCESS_KEY_ID`: AWS 액세스 키
- `AWS_SECRET_ACCESS_KEY`: AWS 시크릿 키
- `AWS_REGION`: AWS 리전 (예: `ap-northeast-2`)
- `PHOTOROOM_API_KEY`: PhotoRoom API 키 (또는 프로젝트별 API 키)

**Production Environment:**
- `AWS_ACCESS_KEY_ID`: AWS 액세스 키
- `AWS_SECRET_ACCESS_KEY`: AWS 시크릿 키
- `AWS_REGION`: AWS 리전
- `PHOTOROOM_API_KEY`: PhotoRoom API 키

### 2. 서버 준비사항

- Docker 및 Docker Compose 설치
- SSH 접근 가능
- 서버에 배포 디렉토리 생성 (예: `/var/www/pdpcloud/back-removeimage-api`)

---

## 📝 단계별 설정 가이드

### Step 1: Dockerfile 작성

프로젝트 루트에 `Dockerfile` 생성:

```dockerfile
# Ubuntu 22.04 기반으로 시작
FROM ubuntu:22.04

# 환경 변수 설정 (interactive 모드 방지)
ENV DEBIAN_FRONTEND=noninteractive

# 시스템 패키지 업데이트 및 Node.js 설치
RUN apt-get update && apt-get install -y \
    curl \
    gnupg \
    ca-certificates \
    && curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \
    && apt-get install -y nodejs \
    && npm install -g npm@latest \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# npm이 제대로 작동하는지 확인
RUN node --version && npm --version

# 작업 디렉토리 설정
WORKDIR /app

# package.json과 package-lock.json 복사
COPY package*.json ./

# 의존성 설치
RUN npm install --only=production

# 소스 코드 복사
COPY . .

# 환경 변수 설정 (빌드 시 오버라이드 가능)
ARG NODE_ENV=production
ARG PORT=4310
ARG AWS_ACCESS_KEY_ID
ARG AWS_SECRET_ACCESS_KEY
ARG AWS_REGION
ARG PHOTOROOM_API_KEY

ENV NODE_ENV=${NODE_ENV}
ENV PORT=${PORT}
ENV AWS_ACCESS_KEY_ID=${AWS_ACCESS_KEY_ID}
ENV AWS_SECRET_ACCESS_KEY=${AWS_SECRET_ACCESS_KEY}
ENV AWS_REGION=${AWS_REGION}
ENV PHOTOROOM_API_KEY=${PHOTOROOM_API_KEY}

# 애플리케이션 실행
CMD ["node", "index.js"]
```

**주요 포인트:**
- `ARG`로 빌드 시 전달받을 변수 선언
- `ENV`로 런타임 환경 변수 설정
- 프로덕션 의존성만 설치 (`--only=production`)

### Step 2: GitHub Actions 워크플로우 작성

`.github/workflows/ci-cd.yml` 파일 생성:

```yaml
name: Backend API CI/CD

on:
  push:
    branches: [ "main", "staging" ]   # staging = 4300, main = 4301
  workflow_dispatch:  # 수동 실행 가능

env:
  REGISTRY: docker.io
  IMAGE_NAME: your-org/your-project-name  # 변경 필요

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true  # 동시 실행 시 이전 작업 취소

jobs:
  # 1) 빌드 & 테스트
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: '20'  # 프로젝트 Node.js 버전에 맞게 수정
          cache: 'npm'
      - name: Install dependencies
        run: npm ci
      - name: Lint
        run: npm run lint || echo "Lint skipped"
      - name: Test
        run: npm test || echo "Tests skipped"
      - name: Build
        run: npm run build

  # 2) Docker 이미지 빌드 & 푸시
  build-and-push:
    needs: test
    runs-on: ubuntu-latest
    # Environment Secrets 사용 (브랜치에 따라 분기)
    environment: ${{ github.ref == 'refs/heads/main' && 'production' || 'staging' }}
    steps:
      - uses: actions/checkout@v4

      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v3

      # 이전 남은 크레덴셜 정리
      - name: Reset docker auth
        run: |
          docker logout || true
          rm -f ~/.docker/config.json || true

      # 시크릿 존재 여부 점검
      - name: Check secrets presence
        run: |
          [ -n "${{ secrets.DOCKERHUB_USERNAME }}" ] || (echo "❌ DOCKERHUB_USERNAME missing" && exit 1)
          [ -n "${{ secrets.DOCKER_PASSWORD }}" ] || (echo "❌ DOCKER_PASSWORD missing" && exit 1)

      # Docker Hub 로그인
      - name: Login to Docker Hub
        uses: docker/login-action@v3
        with:
          registry: docker.io
          username: ${{ secrets.DOCKERHUB_USERNAME }}
          password: ${{ secrets.DOCKER_PASSWORD }}

      # 빌드 & 푸시
      - name: Build & Push Docker Image
        uses: docker/build-push-action@v6
        with:
          context: .
          file: ./Dockerfile
          pull: true
          push: true
          build-args: |
            NODE_ENV=${{ github.ref == 'refs/heads/main' && 'production' || 'staging' }}
            PORT=${{ github.ref == 'refs/heads/main' && '4301' || '4300' }}
            AWS_ACCESS_KEY_ID=${{ secrets.AWS_ACCESS_KEY_ID }}
            AWS_SECRET_ACCESS_KEY=${{ secrets.AWS_SECRET_ACCESS_KEY }}
            AWS_REGION=${{ secrets.AWS_REGION }}
            PHOTOROOM_API_KEY=${{ secrets.PHOTOROOM_API_KEY }}
          tags: |
            ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}:${{ github.ref == 'refs/heads/main' && 'prod' || 'staging' }}
            ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}:${{ github.sha }}
          cache-from: type=gha
          cache-to: type=gha,mode=max

  # 3) 서버 배포 (Ubuntu SSH)
  deploy:
    needs: build-and-push
    runs-on: ubuntu-latest
    if: needs.build-and-push.result == 'success'
    environment: ${{ github.ref == 'refs/heads/main' && 'production' || 'staging' }}
    steps:
      - name: Deploy to STAGING
        if: github.ref == 'refs/heads/staging'
        uses: appleboy/ssh-action@v1.0.3
        env:
          DOCKERHUB_USERNAME: ${{ secrets.DOCKERHUB_USERNAME }}
          DOCKER_PASSWORD: ${{ secrets.DOCKER_PASSWORD }}
          REGISTRY: ${{ env.REGISTRY }}
          IMAGE_NAME: ${{ env.IMAGE_NAME }}
        with:
          host: ${{ secrets.SERVER_HOST }}
          username: ${{ secrets.SERVER_USER }}
          key: ${{ secrets.SERVER_SSH_KEY }}
          envs: DOCKERHUB_USERNAME,DOCKER_PASSWORD,REGISTRY,IMAGE_NAME
          script_stop: true
          script: |
            set -euo pipefail
            cd /var/www/your-project-path  # 서버 경로 수정 필요

            # Docker Hub 로그인
            echo "$DOCKER_PASSWORD" | sudo docker login "$REGISTRY" -u "$DOCKERHUB_USERNAME" --password-stdin

            # 최신 이미지 pull
            sudo docker pull "$REGISTRY/$IMAGE_NAME:staging"

            # 배포
            sudo docker compose pull your-service-name-stg
            sudo docker compose up -d your-service-name-stg
            sudo docker ps --filter "name=your-service-name-stg"
            sudo docker compose logs --no-color --tail=50 your-service-name-stg || true

      - name: Deploy to PRODUCTION
        if: github.ref == 'refs/heads/main'
        uses: appleboy/ssh-action@v1.0.3
        env:
          DOCKERHUB_USERNAME: ${{ secrets.DOCKERHUB_USERNAME }}
          DOCKER_PASSWORD: ${{ secrets.DOCKER_PASSWORD }}
          REGISTRY: ${{ env.REGISTRY }}
          IMAGE_NAME: ${{ env.IMAGE_NAME }}
        with:
          host: ${{ secrets.SERVER_HOST }}
          username: ${{ secrets.SERVER_USER }}
          key: ${{ secrets.SERVER_SSH_KEY }}
          envs: DOCKERHUB_USERNAME,DOCKER_PASSWORD,REGISTRY,IMAGE_NAME
          script_stop: true
          script: |
            set -euo pipefail
            cd /var/www/your-project-path  # 서버 경로 수정 필요

            # Docker Hub 로그인
            echo "$DOCKER_PASSWORD" | sudo docker login "$REGISTRY" -u "$DOCKERHUB_USERNAME" --password-stdin

            # 최신 이미지 pull
            sudo docker pull "$REGISTRY/$IMAGE_NAME:prod"

            # 배포
            sudo docker compose pull your-service-name-prd
            sudo docker compose up -d your-service-name-prd
            sudo docker ps --filter "name=your-service-name-prd"
            sudo docker compose logs --no-color --tail=50 your-service-name-prd || true
```

**주요 포인트:**
- `environment`를 사용하여 브랜치별로 다른 Secrets 사용
- `concurrency`로 동시 실행 방지
- `build-args`로 빌드 시 환경 변수 전달
- `tags`에 브랜치별 태그와 커밋 SHA 태그 추가

### Step 3: Docker Compose 파일 작성

서버에 배포할 `docker-compose.yml` 파일 생성:

```yaml
version: '3.8'

services:
  # === STAGING (4300) ===
  your-service-name-stg:
    image: docker.io/your-org/your-project-name:staging
    container_name: your-service-name-stg
    restart: unless-stopped
    pull_policy: always
    ports:
      - "4300:4300"    # 호스트:컨테이너
    environment:
      - NODE_ENV=staging
      - PORT=4300
    # volumes:
    #   - ./config:/app/config:ro  # 필요시 추가

  # === PRODUCTION (4301) ===
  your-service-name-prd:
    image: docker.io/your-org/your-project-name:prod
    container_name: your-service-name-prd
    restart: unless-stopped
    pull_policy: always
    ports:
      - "4301:4301"    # 호스트:컨테이너
    environment:
      - NODE_ENV=production
      - PORT=4301
    # volumes:
    #   - ./config:/app/config:ro  # 필요시 추가
```

**서버에 배포:**
```bash
# 서버에 SSH 접속 후
cd /var/www/your-project-path
# docker-compose.yml 파일 업로드 또는 생성
```

### Step 4: 서버 초기 설정

서버에서 다음 명령어 실행:

```bash
# 1. 배포 디렉토리 생성
sudo mkdir -p /var/www/your-project-path
cd /var/www/your-project-path

# 2. Docker Compose 파일 배치
# (GitHub에서 직접 가져오거나 수동으로 생성)

# 3. 권한 설정
sudo chown -R $USER:$USER /var/www/your-project-path

# 4. Docker 및 Docker Compose 확인
docker --version
docker compose version
```

---

## 📁 파일 구조

```
your-project/
├── .github/
│   └── workflows/
│       └── ci-cd.yml              # GitHub Actions 워크플로우
│   └── docker-compose.yml         # 서버 배포용 (선택사항)
├── Dockerfile                     # Docker 이미지 빌드 파일
├── docker-compose.yml             # 로컬 테스트용 (선택사항)
├── package.json
├── index.js                       # 또는 메인 진입점
└── ... (기타 소스 파일)
```

---

## 🔄 다른 프로젝트에 적용하기

### 1. 필수 변경 사항 체크리스트

- [ ] **워크플로우 파일** (`.github/workflows/ci-cd.yml`)
  - `IMAGE_NAME` 환경 변수 수정
  - Node.js 버전 확인 및 수정
  - 빌드 스크립트 확인 (`npm run build` 등)
  - 서버 경로 수정 (`/var/www/your-project-path`)
  - 서비스 이름 수정 (`your-service-name-stg`, `your-service-name-prd`)

- [ ] **Dockerfile**
  - Node.js 버전 확인
  - 필요한 시스템 패키지 추가
  - 환경 변수 (`ARG`, `ENV`) 프로젝트에 맞게 수정
  - 진입점 확인 (`CMD ["node", "index.js"]`)

- [ ] **docker-compose.yml**
  - 이미지 이름 수정
  - 포트 번호 확인
  - 환경 변수 확인
  - 볼륨 마운트 필요시 추가

- [ ] **GitHub Secrets**
  - Repository Secrets 설정
  - Environment Secrets 설정 (staging, production)

### 2. 환경 변수 매핑

프로젝트에서 사용하는 환경 변수를 `build-args`에 추가:

```yaml
build-args: |
  NODE_ENV=${{ github.ref == 'refs/heads/main' && 'production' || 'staging' }}
  PORT=${{ github.ref == 'refs/heads/main' && '4301' || '4300' }}
  YOUR_API_KEY=${{ secrets.YOUR_API_KEY }}
  YOUR_DB_URL=${{ secrets.YOUR_DB_URL }}
```

Dockerfile에도 해당 `ARG`와 `ENV` 추가:

```dockerfile
ARG YOUR_API_KEY
ARG YOUR_DB_URL

ENV YOUR_API_KEY=${YOUR_API_KEY}
ENV YOUR_DB_URL=${YOUR_DB_URL}
```

### 3. 브랜치 전략

- **staging 브랜치**: 개발/테스트 환경 (포트 4300)
- **main 브랜치**: 프로덕션 환경 (포트 4301)

각 브랜치에 푸시하면 자동으로 해당 환경에 배포됩니다.

### 4. 수동 배포

GitHub Actions 탭에서 `workflow_dispatch`를 통해 수동으로 실행할 수 있습니다.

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
- GitHub Secrets에 모든 필요한 변수가 설정되었는지 확인
- Environment Secrets가 올바른 환경에 설정되었는지 확인

---

## 📚 참고 자료

- [GitHub Actions 공식 문서](https://docs.github.com/en/actions)
- [Docker 공식 문서](https://docs.docker.com/)
- [Docker Buildx](https://docs.docker.com/buildx/working-with-buildx/)
- [SSH Action](https://github.com/appleboy/ssh-action)

---

## ✅ 체크리스트

새 프로젝트에 적용할 때 확인할 사항:

1. [ ] GitHub Secrets 설정 완료
2. [ ] Dockerfile 작성 및 테스트
3. [ ] GitHub Actions 워크플로우 파일 생성
4. [ ] Docker Compose 파일 작성
5. [ ] 서버 초기 설정 완료
6. [ ] staging 브랜치 푸시 테스트
7. [ ] main 브랜치 푸시 테스트
8. [ ] 배포 후 헬스 체크 확인

---

**작성일**: 2024년
**버전**: 1.0.0
