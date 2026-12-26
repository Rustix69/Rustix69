"""Builds dark.svg and light.svg. With GITHUB_TOKEN set, it also fetches live stats."""
import datetime, json, os, urllib.request
from xml.sax.saxutils import escape

USER = "Rustix69"
stats = {"repos": "...", "contributed": "...", "stars": "...", "followers": 47, "commits": "...", "prs": "..."}

def gql(query, **variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": variables}).encode(),
        {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
    res = json.load(urllib.request.urlopen(req, timeout=30))
    if "errors" in res:
        raise SystemExit(res["errors"])
    return res["data"]

def fetch():
    u = gql("""query($u:String!){user(login:$u){createdAt followers{totalCount}
      repositoriesContributedTo(contributionTypes:[COMMIT,PULL_REQUEST]){totalCount}
      repositories(ownerAffiliations:OWNER,privacy:PUBLIC){totalCount}}}""", u=USER)["user"]
    prs = gql("""query($q:String!){search(query:$q,type:ISSUE){issueCount}}""",
              q=f"author:{USER} is:pr is:merged")["search"]["issueCount"]
    stars, cursor = 0, None
    while True:
        page = gql("""query($u:String!,$c:String){user(login:$u){
          repositories(first:100,after:$c,ownerAffiliations:OWNER,privacy:PUBLIC){
          nodes{stargazerCount} pageInfo{hasNextPage endCursor}}}}""", u=USER, c=cursor)["user"]["repositories"]
        stars += sum(n["stargazerCount"] for n in page["nodes"])
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]
    commits = 0
    for year in range(int(u["createdAt"][:4]), datetime.date.today().year + 1):
        commits += gql("""query($u:String!,$f:DateTime!,$t:DateTime!){user(login:$u){
          contributionsCollection(from:$f,to:$t){totalCommitContributions}}}""",
          u=USER, f=f"{year}-01-01T00:00:00Z", t=f"{year}-12-31T23:59:59Z"
          )["user"]["contributionsCollection"]["totalCommitContributions"]
    stats.update(repos=u["repositories"]["totalCount"], stars=stars, commits=commits,
                 contributed=u["repositoriesContributedTo"]["totalCount"],
                 followers=u["followers"]["totalCount"], prs=prs)

WIDTH = 62  # characters in the right-hand column

def info():
    rows = []
    def head(t):
        rows.append([("f", t + " "), ("d", "-" + "\u2014" * (WIDTH - len(t) - 4) + "-\u2014-")])
    def kv(k, v):
        dots = "." * max(2, WIDTH - len(k) - len(v) - 5)
        rows.append([("d", ". "), ("k", k), ("f", ": "), ("d", dots + " "), ("v", v)])
    def gap():
        rows.append([("d", ".")])
    head("anirban@rustix")
    kv("OS", "Linux")
    kv("Host", "Jadavpur University, Kolkata")
    kv("Kernel", "AI products, quant platforms, legal tech")
    kv("Shell", "Bash")
    gap()
    kv("Languages.Programming", "Rust, TypeScript, Python, C++")
    kv("Languages.Web", "React, Next.js, Node.js")
    kv("Languages.Chain", "Solana, Anchor, Bitcoin")
    gap()
    kv("Work", "Quant Insider, Juris IQ, Modus AI")
    kv("Hobbies", "Competitive programming (Codeforces)")
    rows.append([])
    head("- Contact")
    kv("Website", "rustix.in")
    kv("Email.Personal", "anirban.dev04@gmail.com")
    kv("LinkedIn", "rustix069")
    kv("X", "Rustix69")
    rows.append([])
    head("- GitHub Stats")
    def pair(k1, v1, k2, v2):
        def half(k, v, n):
            return [("k", k), ("f", ": "), ("d", "." * max(1, n - len(k) - len(v) - 3) + " "), ("v", v)]
        rows.append([("d", ". ")] + half(k1, v1, 35) + [("f", " | ")] + half(k2, v2, 22))
    pair("Repos", f"{stats['repos']}", "Stars", f"{stats['stars']}")
    pair("Contributed", f"{stats['contributed']}", "Followers", f"{stats['followers']}")
    pair("Commits", f"{stats['commits']}", "Merged PRs", f"{stats['prs']}")
    kv("Contributed.To", "CCExtractor, OHC Network, Formstr")
    kv("Contributed.Also", "CoW Protocol, OpenStreetMap")
    return rows

THEMES = {
    "dark":  {"bg": "#161b22", "f": "#e6edf3", "k": "#ffffff", "v": "#b1bac4", "d": "#565e68"},
    "light": {"bg": "#f6f8fa", "f": "#1f2328", "k": "#000000", "v": "#4b535d", "d": "#a8b0b9"},
}

def build(theme, art):
    c = THEMES[theme]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="985" height="540" viewBox="0 0 985 540" '
           f'font-family="Consolas,\'DejaVu Sans Mono\',Menlo,monospace">',
           f'<rect width="985" height="540" rx="14" fill="{c["bg"]}"/>']
    top = (540 - len(art) * 11) // 2 + 9
    for i, line in enumerate(art):
        out.append(f'<text x="14" y="{top + i * 11}" font-size="10" fill="{c["f"]}" xml:space="preserve" '
                   f'textLength="{len(line) * 6}" lengthAdjust="spacingAndGlyphs">{escape(line)}</text>')
    for i, row in enumerate(info()):
        if not row:
            continue
        n = sum(len(t) for _, t in row)
        spans = "".join(f'<tspan fill="{c[s]}"' + (' font-weight="bold"' if s == "k" else "") +
                        f'>{escape(t)}</tspan>' for s, t in row)
        out.append(f'<text x="454" y="{42 + i * 19}" font-size="14" xml:space="preserve" '
                   f'textLength="{n * 8.3 if n > 1 else 8.3:.0f}" lengthAdjust="spacingAndGlyphs">{spans}</text>')
    return "".join(out) + "</svg>"

here = os.path.dirname(os.path.abspath(__file__))
if os.environ.get("GITHUB_TOKEN"):
    fetch()
arts = json.load(open(os.path.join(here, "art.json")))
for theme in THEMES:
    open(os.path.join(here, f"{theme}.svg"), "w", encoding="utf-8").write(build(theme, arts[theme]))
