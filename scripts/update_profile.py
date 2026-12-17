import json
import subprocess
from datetime import datetime, timezone
from html import escape
from pathlib import Path


def api(endpoint):
    result = subprocess.run(['gh', 'api', endpoint], capture_output=True, text=True, encoding='utf-8', check=True)
    return json.loads(result.stdout)


def main():
    user = api('users/Fairizzz')
    repos = []
    page = 1
    while True:
        batch = api(f'users/Fairizzz/repos?type=owner&per_page=100&page={page}')
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    values = [('Repositories', len(repos)), ('Tools', sum(r['name'] in ('hash-manifest', 'json-diff', 'pe-info', 'folder-sizes') for r in repos)), ('Stars', sum(r['stargazers_count'] for r in repos if not r['fork'])), ('Followers', user['followers'])]
    stamp = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="760" height="84" viewBox="0 0 760 84" role="img" aria-label="Public GitHub statistics">', f'<title>Fairizzz: public GitHub statistics, updated {stamp}</title>']
    for index, (label, value) in enumerate(values):
        x = 5 + index * 190
        if index:
            svg.append(f'<path d="M{x - 18} 14v48" stroke="#8b949e" stroke-opacity=".3"/>')
        svg.append(f'<text x="{x}" y="36" fill="#58a6ff" font-family="Segoe UI,Arial,sans-serif" font-size="27" font-weight="600">{value}</text>')
        svg.append(f'<text x="{x}" y="61" fill="#8b949e" font-family="Segoe UI,Arial,sans-serif" font-size="13">{escape(label)}</text>')
    svg.append('</svg>')
    assets = Path('assets')
    assets.mkdir(exist_ok=True)
    (assets / 'stats.svg').write_text('\n'.join(svg) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
