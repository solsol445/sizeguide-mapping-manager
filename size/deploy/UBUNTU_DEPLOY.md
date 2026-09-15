# Ubuntu + Docker 배포 (SFTP)

프론트 `2020`, 백엔드 `2520`.

서버 경로:

```text
/home/virun/apps/ck_sizegroup
```

로컬에서 올릴 폴더는 `C:\Users\PC\code\ck\2026\01\size` 입니다.

## 1. 서버에 폴더 만들기

```bash
mkdir -p /home/virun/apps/ck_sizegroup
cd /home/virun/apps/ck_sizegroup
```

## 2. MobaXterm SFTP로 업로드

원격 경로:

```text
/home/virun/apps/ck_sizegroup
```

로컬 `size` 폴더에서 아래만 올립니다.

```text
docker-compose.yml
.env.example
code/
04_ck/
deploy/
xlsx/
```

`.env` 는 서버에서 만듭니다.

## 3. 환경 변수

```bash
cd /home/virun/apps/ck_sizegroup
cp .env.example .env
nano .env
```

`MONGODB_URI` 를 실제 값으로 수정합니다.

## 4. 포트 오픈

```bash
sudo ufw allow 2020/tcp
sudo ufw allow 2520/tcp
```

## 5. 빌드 및 실행

```bash
cd /home/virun/apps/ck_sizegroup
docker compose up -d --build
docker compose ps
docker compose logs --tail=50
```

## 6. 확인

- 프론트: `http://서버IP:2020/`
- 백엔드 헬스: `http://서버IP:2520/health`

## 7. sizeguide-mapping-manager 삭제

컨테이너가 떠 있으면 먼저 중지합니다.

```bash
cd /home/virun/apps/sizeguide-mapping-manager
docker compose down
```

폴더 삭제:

```bash
rm -rf /home/virun/apps/sizeguide-mapping-manager
ls /home/virun/apps
```
