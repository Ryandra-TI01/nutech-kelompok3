# SonarQube Lokal (Kelompok 3)

## MengRun
Pastikan `.env` di root repo sudah berisi `SONAR_DB_PASSWORD=<password_kuat>`:

```bash
docker network create nutech-net || true
docker compose -p sonar --env-file .env -f sonar/docker-compose.sonarqube.yml up -d
```

Akses UI: `http://localhost:9000` (Quality Gate default: `NuTech-UAS-QG`).
