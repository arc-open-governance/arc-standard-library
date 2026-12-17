# Moltbook wave telemetry ledger spec
One row per post: post_id, url, submolt, series, value_id?, title, published_at, author_account.
Daily capture: comments, commenters (unique handles), upvotes if API exposes, check-door arrivals with src tag, examinations started, register candidates opened, installs attributed (best-effort, labeled).
Derived weekly: comments/post, checks/post, check→examination %, candidate→case %, cost per named relationship. Unknowns null, never zero-filled. Source: Moltbook API read + door logs + register-walk. Owner Seat 2; publish into census-gen2 as moltbook_wave account.
