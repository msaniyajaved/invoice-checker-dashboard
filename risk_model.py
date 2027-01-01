"""Risk score from 0 to 100: machine learning plus simple rules."""
from sklearn.ensemble import IsolationForest

def add_risk_score(data):
    data = data.copy()
    average = data.groupby("vendor")["amount"].transform("mean")
    features = data[["amount"]].assign(vs_vendor=data["amount"] / average)

    model = IsolationForest(random_state=42).fit(features)
    strange = -model.score_samples(features)          # higher = more unusual
    strange = (strange - strange.min()) / (strange.max() - strange.min() or 1)

    score = strange * 40                              # machine learning: max 40
    for issue, points in {"Duplicate": 30, "Missing PO": 20, "High amount": 10}.items():
        score += data["issues"].str.contains(issue) * points
    data["risk_score"] = score.round().astype(int)
    return data
