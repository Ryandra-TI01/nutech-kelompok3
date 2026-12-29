# Ansible & Ansible Vault (Kelompok 3)


- State deployment (`.env`, `current_version`, `previous_version`) disimpan di `~/.nutech-deploy/<env>/` (di luar checkout repo).
- Secret database dienkripsi di `ansible/group_vars/vault.yml` (`$ANSIBLE_VAULT;1.1;AES256`).
- Verifikasi idempotency (run ke-2 wajib `changed=0 failed=0`):


```bash
ansible-playbook ansible/provision.yml -i ansible/inventory/staging --vault-password-file .vault_pass
ansible-playbook ansible/provision.yml -i ansible/inventory/staging --vault-password-file .vault_pass
ansible-playbook ansible/deploy.yml -i ansible/inventory/staging --vault-password-file .vault_pass
ansible-playbook ansible/deploy.yml -i ansible/inventory/staging --vault-password-file .vault_pass


