"""Appends the Constitution of 30 March 2016 (the predecessor of the Constitution of 30 August 2023) to the
central-african-republic-law repository, under constitution/anterieures/2016-constitution/, beside the earlier
texts (append-only: one new commit on HEAD).

    python -X utf8 tools/constitution/cf2016.py --src DIR [--commit]

1. Fetches into DIR (unless already there) the Digithèque MJP copy of the official text (SOURCE, ISO-8859-1 HTML),
   the copy the repository uses for the other constitutions, and prints its sha256.
2. Parses the text from the Preamble (anchor "pr") to the signature ("Catherine SAMBA-PANZA"): the Preamble goes to
   preambule.md, each "Article N." (h4; "Article premier." is Article 1) to art-NNN.md ("# Article N", then one line
   per paragraph or line break), the titles (h3) to titres.md with the article each opens, and the signature to
   signatures.md.
3. Checks: articles 1..159 once each, in order; the words written are every word of the parsed text, the "Article N"
   labels and titles aside, in order.
4. --commit: one commit authored as the repository's other constitutions are ("République centrafricaine (texte
   officiel)"), dated noon Bangui time (UTC+1) on 2016-03-30, the date in the Constitution's title (Art. 159:
   promulgated on the day of the investiture of the elected President); committer Lexifina, dated now, never earlier
   than HEAD's committer date.
"""
import argparse
import datetime as dt
import hashlib
import html
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

SOURCE = 'https://mjp.univ-perp.fr/constit/cf2016.htm'
FOLDER = Path('constitution/anterieures/2016-constitution')
SIGN = 'Catherine SAMBA-PANZA'
WORD = re.compile(r'\w+')


def clean(s: str) -> str:
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', s)).replace('\xa0', ' ').split())


def paras(s: str) -> list:
    s = re.sub(r'\s+', ' ', s)  # the page breaks lines inside paragraphs; only its tags mark paragraphs
    s = re.sub(r'<\s*(br|p|/p|blockquote|/blockquote|center|/center)\b[^>]*>', '\n', s, flags=re.I)
    return [clean(x) for x in s.split('\n') if clean(x)]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True, type=Path)
    ap.add_argument('--commit', action='store_true')
    a = ap.parse_args()
    f = a.src / 'cf2016.htm'
    if not f.exists():
        a.src.mkdir(parents=True, exist_ok=True)
        f.write_bytes(urllib.request.urlopen(urllib.request.Request(SOURCE, headers={'User-Agent': 'Mozilla/5.0'}),
                                             timeout=120).read())
    raw = f.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    page = raw.decode('latin-1')
    i = page.index('</h3>', page.index('<a name="pr">')) + 5  # after the heading "Préambule."
    j = page.index(SIGN, i) + len(SIGN)
    part = page[i:j]
    toks = re.split(r'(<h[34]\b[^>]*>.*?</h[34]>)', part, flags=re.S | re.I)
    pre, arts, titles, cur = [], {}, [], None
    for tok in toks:
        m = re.match(r'<h([34])\b[^>]*>(.*?)</h[34]>', tok, re.S | re.I)
        if m and m.group(1) == '4':
            lab = clean(m.group(2))
            n = 1 if lab == 'Article premier.' else int(re.match(r'Article (\d+)\.$', lab).group(1))
            cur = n
            arts[n] = []
            continue
        if m:
            titles.append(clean(m.group(2)))
            continue
        lines = paras(tok)
        if cur is None:
            pre += lines
        else:
            arts[cur] += lines
    if list(arts) != list(range(1, 160)):
        sys.exit(f'articles {list(arts)[:5]}... not 1..159')
    if arts[159][-1] != SIGN:
        sys.exit('the signature does not close Article 159')
    arts[159].pop()
    # the titles: each opens the article after it in the page
    order, t_lines = [], []
    for tok in toks:
        m = re.match(r'<h([34])\b[^>]*>(.*?)</h[34]>', tok, re.S | re.I)
        if m:
            order.append(('a' if m.group(1) == '4' else 't', clean(m.group(2))))
    for k, (kind, text) in enumerate(order):
        if kind == 't':
            nxt = next((x for y, x in order[k + 1:] if y == 'a'), '')
            t_lines.append(f'{text} ({nxt.rstrip(".")})')
    files = {'preambule.md': '# Préambule\n' + '\n'.join(pre) + '\n'}
    for n, lines in arts.items():
        files[f'art-{n:03d}.md'] = f'# Article {n}\n' + '\n'.join(lines) + '\n'
    files['titres.md'] = '# Titres\n' + '\n'.join(t_lines) + '\n'
    files['signatures.md'] = f'# Signatures\n{SIGN}\n'
    want = WORD.findall(clean(re.sub(r'<h[34]\b.*?</h[34]>', ' ', part, flags=re.S | re.I)))
    got = [w for k in ['preambule.md'] + [f'art-{n:03d}.md' for n in arts] + ['signatures.md']
           for w in WORD.findall(files[k].split('\n', 1)[1])]
    if got != want:
        k = next((i for i, (x, y) in enumerate(zip(got, want)) if x != y), min(len(got), len(want)))
        sys.exit(f'words differ at {k}: {got[k - 3:k + 3]} vs {want[k - 3:k + 3]}')
    files['README.md'] = (
        '# Constitution du 30 mars 2016\n\n'
        '- Source: République centrafricaine (texte officiel) (copy: Digithèque de matériaux juridiques et politiques '
        f'(J.-P. Maury, Université de Perpignan)), <{SOURCE}>; sha256 of the page: `{sha}`\n'
        '- Date: 2016-03-30 (date de la constitution dans son intitulé ; art. 159 : promulguée le jour de '
        "l'investiture du Président de la République élu)\n"
        '- Replaced by the Constitution of 30 August 2023 ([`constitution/`](../../)).\n'
        f'- Units: {len(arts)} articles, preamble, titles, signature\n'
        '- Reproduce: `python -X utf8 tools/constitution/cf2016.py --src DIR --commit`\n')
    FOLDER.mkdir(parents=True, exist_ok=True)
    for name, t in files.items():
        (FOLDER / name).write_text(t, encoding='utf-8', newline='\n')
    print(f'sha256 {sha}; {len(arts)} articles, {len(t_lines)} titles; {len(got)}/{len(want)} words match')
    if a.commit:
        git = lambda *x, env=None: subprocess.run(['git', *x], check=True, capture_output=True,
                                                  env=env).stdout.decode('utf-8').strip()
        now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
        when = max(now, dt.datetime.fromisoformat(git('log', '-1', '--format=%cI')) + dt.timedelta(seconds=1))
        env = dict(os.environ, GIT_AUTHOR_NAME='République centrafricaine (texte officiel)',
                   GIT_AUTHOR_EMAIL='constitution-2016-03-30@mjp-univ-perp.invalid',
                   GIT_AUTHOR_DATE='2016-03-30T12:00:00+01:00', GIT_COMMITTER_DATE=when.isoformat())
        git('add', '--sparse', str(FOLDER), 'tools/constitution/cf2016.py')
        msg = ('Constitution du 30 mars 2016\n\n'
               'The Constitution of 30 March 2016, predecessor of the Constitution of 30 August 2023, under\n'
               f'{FOLDER}/: preamble, 159 articles, titles and signature, from the Digithèque MJP copy of\n'
               f'the official text. {len(got)}/{len(want)} words match the page.\n\n'
               'tools/constitution/cf2016.py recreates this commit.\n\n'
               'Kind: constitution\nIn-force: 2016-03-30\n'
               'In-force-evidence: date de la constitution dans son intitulé (« 30 mars 2016 »); art. 159\n'
               'Act: Constitution du 30 mars 2016\n'
               f'Source: {SOURCE}\nSource-sha256: {sha}\n'
               'Source-copy: Digithèque de matériaux juridiques et politiques (J.-P. Maury, Université de Perpignan)\n'
               'Source-status: secondary copy\n')
        git('-c', 'user.name=Lexifina', '-c', 'user.email=central-african-republic-law@lexifina.com', 'commit', '-q',
            '-m', msg, env=env)
        print(git('log', '-1', '--format=%H'))


if __name__ == '__main__':
    main()
