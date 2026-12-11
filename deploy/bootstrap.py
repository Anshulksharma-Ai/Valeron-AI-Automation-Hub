"""Prepare persistent, private-by-default Docker Compose configuration.
Run on a dedicated Docker host, not on GitHub Actions.
No network changes, paid provisioning, publication or imported workflow activation.
"""
import os
import secrets
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEPLOY = ROOT / 'deploy'
STATE = DEPLOY / '.runtime'

def run(*args):
    subprocess.run(args, cwd=ROOT, check=True)

def write_private(path, contents):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'w') as f:
        f.write(contents)

def main():
    os.umask(0o077)
    run('docker', 'compose', 'version')
    run('git', 'submodule', 'update', '--init', 'integrations/n8n-templates', 'integrations/postiz')
    STATE.mkdir(mode=0o700, exist_ok=True)
    env = STATE / 'n8n.env'
    if not env.exists():
        write_private(env, 'N8N_ENCRYPTION_KEY=' + secrets.token_hex(32) + '\n')
    override = STATE / 'postiz.yaml'
    if not override.exists():
        pg, temporal, jwt = [secrets.token_hex(32) for _ in range(3)]
        write_private(override, f"""services:
  postiz:
    restart: unless-stopped
    ports: !override
      - '127.0.0.1:4007:5000'
    environment:
      JWT_SECRET: '{jwt}'
      DATABASE_URL: 'postgresql://postiz-user:{pg}@postiz-postgres:5432/postiz-db-local'
      DISABLE_REGISTRATION: 'false'
  postiz-postgres:
    restart: unless-stopped
    environment:
      POSTGRES_PASSWORD: '{pg}'
  postiz-redis:
    restart: unless-stopped
  temporal-postgresql:
    restart: unless-stopped
    environment:
      POSTGRES_PASSWORD: '{temporal}'
    volumes: !override
      - temporal-db:/var/lib/postgresql/data
  temporal-elasticsearch:
    restart: unless-stopped
    volumes: !override
      - temporal-search:/var/lib/elasticsearch/data
  temporal:
    restart: unless-stopped
    environment:
      POSTGRES_PWD: '{temporal}'
volumes:
  temporal-db:
  temporal-search:
""")
    n8n = ('docker','compose','-p','valeron-n8n','--env-file',str(env),'-f',str(DEPLOY/'compose.n8n.yaml'))
    postiz = ('docker','compose','-p','valeron-postiz','-f',str(ROOT/'integrations/postiz/docker-compose.yaml'),'-f',str(override))
    for compose in (n8n, postiz):
        run(*compose,'config','--quiet')
    print('Configuration prepared. Starting local-only services.')
    run(*n8n,'up','-d')
    run(*postiz,'up','-d','postiz','temporal')
    run(*n8n,'ps')
    run(*postiz,'ps')
    print('Check n8n at localhost:5678/healthz and Postiz at localhost:4007. Create owner accounts privately.')

if __name__ == '__main__':
    main()
