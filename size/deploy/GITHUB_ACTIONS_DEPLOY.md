# GitHub Actions를 이용한 Ubuntu 서버 자동 배포 가이드

## 📋 전체 과정 개요

1. 서버 IP 확인
2. SSH 키 생성 및 설정
3. GitHub Secrets 설정
4. 워크플로우 파일 설정
5. 자동 배포 테스트

---

## 1단계: 서버 IP 확인

### Ubuntu 서버에서 IP 확인

```bash
# 서버에 SSH 접속
ssh user@your-server-ip

# IP 주소 확인
ip addr show
# 또는
hostname -I
# 또는
ifconfig
```

**출력 예시:**
```
inet 192.168.1.100/24  # 이것이 서버 IP
```

### 외부 IP 확인 (공인 IP가 필요한 경우)

```bash
# 서버에서
curl ifconfig.me
# 또는
curl ipinfo.io/ip
```

---

## 2단계: SSH 키 생성 및 설정

### 로컬 컴퓨터에서 SSH 키 생성

```bash
# SSH 키 생성 (이미 있으면 생략 가능)
ssh-keygen -t ed25519 -C "github-actions" -f ~/.ssh/github_actions_deploy

# 생성된 키 확인
ls -la ~/.ssh/github_actions_deploy*
```

### 서버에 공개 키 추가

**방법 1: ssh-copy-id 사용**
```bash
# 로컬에서
ssh-copy-id -i ~/.ssh/github_actions_deploy.pub user@your-server-ip
```

**방법 2: 수동으로 추가**
```bash
# 로컬에서 공개 키 내용 복사
cat ~/.ssh/github_actions_deploy.pub

# 서버에 SSH 접속
ssh user@your-server-ip

# authorized_keys에 추가
mkdir -p ~/.ssh
chmod 700 ~/.ssh
echo "복사한_공개키_내용" >> ~/.ssh/authorized_keys
chmod 600 ~/.ssh/authorized_keys
```

### SSH 접속 테스트

```bash
# 로컬에서
ssh -i ~/.ssh/github_actions_deploy user@your-server-ip
```

접속이 되면 성공입니다!

---

## 3단계: GitHub Secrets 설정

### GitHub 저장소에서 Secrets 추가

1. GitHub 저장소로 이동
2. **Settings** → **Secrets and variables** → **Actions** 클릭
3. **New repository secret** 클릭하여 다음 Secrets 추가:

#### 필수 Secrets

```
SERVER_HOST: 192.168.1.100          # 서버 IP 주소
SERVER_USER: ubuntu                 # SSH 사용자명
SERVER_SSH_KEY: -----BEGIN OPENSSH PRIVATE KEY-----
... (전체 개인 키 내용)
-----END OPENSSH PRIVATE KEY-----
```

#### 개인 키 복사 방법

```bash
# 로컬에서
cat ~/.ssh/github_actions_deploy
# 전체 내용을 복사 (-----BEGIN 부터 -----END 까지)
```

#### 선택적 Secrets (필요시)

```
MONGODB_URI: mongodb://admin:password@host:27017/admin
DOCKERHUB_USERNAME: your-dockerhub-username
DOCKER_PASSWORD: your-dockerhub-token
```

---

## 4단계: 워크플로우 파일 설정

### 프로젝트 루트에 워크플로우 파일 생성

```bash
# 프로젝트 루트에서
mkdir -p .github/workflows
cp deploy/.github/workflows/ci-cd.yml .github/workflows/ci-cd.yml
```

### 워크플로우 파일 수정

`.github/workflows/ci-cd.yml` 파일을 열어서 수정:

```yaml
env:
  REGISTRY: docker.io
  IMAGE_NAME: your-org/ck-size-chart-api  # Docker Hub 사용 시
  # 또는 로컬 이미지 사용 시: ck-size-chart-api
  SERVER_PATH: /var/www/ck-size-chart-api  # 서버 배포 경로
```

### 자동 배포를 위한 워크플로우 수정

현재 워크플로우는 빌드만 하므로, SSH를 통한 자동 배포를 추가해야 합니다.

---

## 5단계: 자동 배포 워크플로우 작성

프로젝트 루트의 `.github/workflows/ci-cd.yml` 파일을 다음과 같이 수정:

```yaml
name: CK Size Chart API CI/CD

on:
  push:
    branches: [ "main", "staging" ]
  workflow_dispatch:

env:
  REGISTRY: docker.io
  IMAGE_NAME: ck-size-chart-api  # 로컬 이미지 사용
  SERVER_PATH: /var/www/ck-size-chart-api

jobs:
  # 1) 빌드 & 테스트
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'
          cache: 'pip'
      
      - name: Install dependencies
        run: |
          cd code
          pip install -r requirements.txt

  # 2) Docker 이미지 빌드
  build:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v3

      - name: Build Docker Image
        uses: docker/build-push-action@v6
        with:
          context: .
          file: ./deploy/Dockerfile
          pull: true
          push: false
          build-args: |
            PORT=${{ github.ref == 'refs/heads/main' && '4011' || '4010' }}
            FLASK_ENV=${{ github.ref == 'refs/heads/main' && 'production' || 'staging' }}
          tags: |
            ${{ env.IMAGE_NAME }}:${{ github.ref == 'refs/heads/main' && 'prod' || 'staging' }}
          cache-from: type=gha
          cache-to: type=gha,mode=max

      # 이미지를 tar 파일로 저장
      - name: Save Docker Image
        run: |
          docker save ${{ env.IMAGE_NAME }}:${{ github.ref == 'refs/heads/main' && 'prod' || 'staging' }} | gzip > image.tar.gz

      # 이미지 파일을 아티팩트로 저장
      - name: Upload Docker Image
        uses: actions/upload-artifact@v4
        with:
          name: docker-image
          path: image.tar.gz
          retention-days: 1

  # 3) 서버 배포
  deploy:
    needs: build
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      # Docker 이미지 다운로드
      - name: Download Docker Image
        uses: actions/download-artifact@v4
        with:
          name: docker-image
          path: ./

      # SSH 키 설정
      - name: Setup SSH
        run: |
          mkdir -p ~/.ssh
          echo "${{ secrets.SERVER_SSH_KEY }}" > ~/.ssh/deploy_key
          chmod 600 ~/.ssh/deploy_key
          ssh-keyscan -H ${{ secrets.SERVER_HOST }} >> ~/.ssh/known_hosts

      # 서버에 이미지 전송 및 배포
      - name: Deploy to Server
        env:
          SERVER_HOST: ${{ secrets.SERVER_HOST }}
          SERVER_USER: ${{ secrets.SERVER_USER }}
          SERVER_PATH: ${{ env.SERVER_PATH }}
          IMAGE_NAME: ${{ env.IMAGE_NAME }}
          TAG: ${{ github.ref == 'refs/heads/main' && 'prod' || 'staging' }}
          SERVICE: ${{ github.ref == 'refs/heads/main' && 'ck-size-chart-api-prd' || 'ck-size-chart-api-stg' }}
        run: |
          # 이미지를 서버로 전송
          scp -i ~/.ssh/deploy_key -o StrictHostKeyChecking=no \
            image.tar.gz $SERVER_USER@$SERVER_HOST:/tmp/

          # 서버에서 이미지 로드 및 배포
          ssh -i ~/.ssh/deploy_key -o StrictHostKeyChecking=no \
            $SERVER_USER@$SERVER_HOST << 'EOF'
            set -e
            
            # 이미지 로드
            docker load < /tmp/image.tar.gz
            rm /tmp/image.tar.gz
            
            # 프로젝트 디렉토리로 이동
            cd ${{ env.SERVER_PATH }}
            
            # Docker Compose로 배포
            docker compose -f deploy/docker-compose.yml pull ${{ github.ref == 'refs/heads/main' && 'ck-size-chart-api-prd' || 'ck-size-chart-api-stg' }} || true
            docker compose -f deploy/docker-compose.yml up -d ${{ github.ref == 'refs/heads/main' && 'ck-size-chart-api-prd' || 'ck-size-chart-api-stg' }}
            
            # 상태 확인
            docker compose -f deploy/docker-compose.yml ps
            docker compose -f deploy/docker-compose.yml logs --tail=50 ${{ github.ref == 'refs/heads/main' && 'ck-size-chart-api-prd' || 'ck-size-chart-api-stg' }}
          EOF
```

---

## 6단계: 서버 초기 설정

### 서버에서 프로젝트 디렉토리 준비

```bash
# 서버에 SSH 접속
ssh user@your-server-ip

# 디렉토리 생성
sudo mkdir -p /var/www/ck-size-chart-api
sudo chown $USER:$USER /var/www/ck-size-chart-api
cd /var/www/ck-size-chart-api

# Git 저장소 클론
git clone your-repo-url .

# 또는 수동으로 파일 업로드
```

### docker-compose.yml 수정

```bash
cd /var/www/ck-size-chart-api/deploy
nano docker-compose.yml
```

이미지 이름을 로컬 이미지로 변경:
```yaml
image: ck-size-chart-api:staging  # docker.io/... 제거
```

---

## 7단계: 자동 배포 테스트

### GitHub에 푸시

```bash
# 로컬에서
git add .github/workflows/ci-cd.yml
git commit -m "Add CI/CD workflow for auto deployment"
git push origin staging  # 또는 main
```

### GitHub Actions에서 확인

1. GitHub 저장소 → **Actions** 탭
2. 워크플로우 실행 상태 확인
3. 각 단계별 로그 확인

### 배포 확인

```bash
# 서버에서
cd /var/www/ck-size-chart-api/deploy
docker compose ps
docker compose logs -f ck-size-chart-api-stg
```

---

## 문제 해결

### SSH 연결 실패

```bash
# 서버에서 SSH 설정 확인
sudo nano /etc/ssh/sshd_config
# 다음 항목 확인:
# PubkeyAuthentication yes
# AuthorizedKeysFile .ssh/authorized_keys

# SSH 서비스 재시작
sudo systemctl restart sshd
```

### 권한 문제

```bash
# 서버에서
sudo chown -R $USER:$USER /var/www/ck-size-chart-api
sudo chmod +x /var/www/ck-size-chart-api/deploy/deploy.sh
```

### Docker 이미지 로드 실패

```bash
# 서버에서 디스크 공간 확인
df -h
# Docker 이미지 정리
docker image prune -a
```

---

## 체크리스트

배포 전 확인:

- [ ] 서버 IP 확인 완료
- [ ] SSH 키 생성 및 서버에 추가 완료
- [ ] GitHub Secrets 설정 완료
- [ ] 워크플로우 파일 생성 및 수정 완료
- [ ] 서버에 프로젝트 디렉토리 준비 완료
- [ ] docker-compose.yml 이미지 이름 수정 완료
- [ ] 첫 번째 배포 테스트 완료

---

이제 `staging` 또는 `main` 브랜치에 푸시하면 자동으로 빌드되고 서버에 배포됩니다!
