# Strategi GitFlow & Proteksi Repository


## Branch Utama
- `main`: kode rilis production. Hanya menerima merge dari `develop` atau `hotfix/*`.
- `develop`: branch integrasi. Menerima PR dari `feature/*` dan back-merge dari `hotfix/*`.
- `feature/<nama-fitur>`: branch kerja harian tiap anggota, dibuat dari `develop`.
- `hotfix/<ringkas>`: perbaikan mendesak production, dibuat dari `main`, di-merge ke `main` **dan** `develop`.


## Ruleset `protect-main-develop`
- Wajib melalui Pull Request (tidak ada direct push).
- Minimal **1 reviewer** dari anggota lain.
- Status check wajib hijau: `CI (Checkout -> Build -> Test -> SonarQube -> Artifact)`.
- Force push diblokir.


## Daftar GitHub Secrets (Tanpa Nilai Asli)
| Secret Name | Kegunaan |
|---|---|
| `SONAR_HOST_URL` | URL SonarQube lokal (`http://localhost:9000`) |
| `SONAR_TOKEN` | Token autentikasi scanner ke SonarQube |
| `SLACK_WEBHOOK_URL` | Notifikasi CI, CD Staging/Prod, dan Auto-Rollback |
| `ANSIBLE_VAULT_PASSWORD` | Password dekripsi `ansible/group_vars/vault.yml` saat CD |


> **Aturan Keamanan:** Dilarang commit `.env`, `.vault_pass`, `monitoring/alertmanager/alertmanager.yml`, atau URL webhook asli.
